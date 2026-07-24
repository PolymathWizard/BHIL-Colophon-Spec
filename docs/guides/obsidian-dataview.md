---
title: "Obsidian and Dataview"
description: "Dataview reads front matter only. The extraction step is how the Master Table keeps updating."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [obsidian, dataview, extraction, sidecar]
related: ["../spec/09-failure-modes.md", "promotion-ladder.md"]
---

# Obsidian and Dataview

## The limitation

**Dataview reads front matter only. End matter is invisible to it.**

This is a real limitation, not a footnote — and it fails silently. No error, no
warning. The Master Table simply stops gaining rows, and by the time anyone
notices, months of promotion candidates are sitting unread at the bottom of
artifacts nobody re-opens.

## The fix: an extraction step

On commit, lift the latest colophon into the companion `UMR.md` sidecar's front
matter as flat quoted strings.

The colophon stays the **append-only source of truth**. The sidecar is a
**regenerable projection** for querying. If they ever disagree, the colophon
wins and the sidecar gets rebuilt.

```bash
colophon extract outputs/brief.md
```

```yaml
---
colophon: "0.2"
run: "RUN-20260724-0917"
engagement-code: "ACME-2026-Q3"
engagement-framework: "LOCUS"
skill-name: "bhil-locus-brief"
skill-ladder: "L3-skill"
working-name: "Signal Decay Curve"
ladder: "L1-pattern"
reuse-count: "3"
confidence: "0.72"
proposed-owner: "barry"
---
```

Note the key transformation: nested colophon paths flatten to hyphenated keys
(`engagement.code` → `engagement-code`), and promotion candidate fields surface
at the top level because those are what the backlog query filters on.

## Wiring it to a commit hook

```bash
#!/usr/bin/env bash
# .git/hooks/pre-commit
set -euo pipefail

for artifact in $(git diff --cached --name-only --diff-filter=ACM | grep '\.md$'); do
  if grep -q '^\.\.\.$' "$artifact" 2>/dev/null; then
    run_id=$(colophon extract "$artifact" --json | python3 -c 'import json,sys; print(json.load(sys.stdin).get("run","unknown"))')
    colophon extract "$artifact" > "vault/UMR/${run_id}.md"
    git add "vault/UMR/${run_id}.md"
  fi
done
```

Regenerating rather than editing is deliberate. A projection that anyone hand-edits
stops being a projection.

## The productization backlog query

```dataview
TABLE ladder, reuse-count, confidence, proposed-owner
FROM "framework-master-table"
WHERE reuse-count >= 3 AND ladder = "L1-pattern"
SORT confidence DESC
```

**That query is the productization backlog, generated without anyone remembering
to maintain it.** Everything at L1 with three or more independent sightings, most
confident first.

## Other useful queries

Runs by inference ratio — quality drift across a quarter:

```dataview
TABLE engagement-code, kpi-observed-inference_ratio AS "Inference", kpi-observed-sources_reviewed AS "Sources"
FROM "runs"
WHERE kpi-observed-inference_ratio > 0.4
SORT kpi-observed-inference_ratio DESC
```

Skills by trigger precision — which capabilities are getting sharper:

```dataview
TABLE skill-ladder AS "Ladder", eval-trigger_precision AS "Precision", eval-at AS "Measured"
FROM "skills"
SORT eval-trigger_precision ASC
```

Open HITL items by assignee:

```dataview
TABLE WITHOUT ID action, assignee, due, blocking
FROM "runs"
WHERE tasks AND !completed
SORT due ASC
```

## Verifying the pipeline is alive

The failure mode is silence, so check for it deliberately. A weekly assertion is
enough:

```bash
# Sidecars written in the last 7 days should roughly match colophons emitted
find vault/UMR -name '*.md' -mtime -7 | wc -l
find outputs -name '*.md' -mtime -7 -exec grep -l '^\.\.\.$' {} + | wc -l
```

A gap between those two numbers means the extraction step stopped running. It
will not announce itself any other way.

## Related reading

- [Failure Modes](../spec/09-failure-modes.md) — Dataview blindness in context
- [The Promotion Ladder](promotion-ladder.md) — what to do with the backlog
- [Read the Promotion Backlog](../support/articles/read-the-promotion-backlog.md)
