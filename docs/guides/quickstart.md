---
title: "Quickstart"
description: "Instrument one skill, emit one colophon, validate it. Fifteen minutes."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [quickstart, tutorial]
related: ["migration-path.md", "authoring-front-matter.md"]
---

# Quickstart

Fifteen minutes from clone to a validated colophon. No router required.

## 1. Install

```bash
git clone https://github.com/PolymathWizard/BHIL-Colophon-Spec.git
cd BHIL-Colophon-Spec
make install
```

Verify:

```bash
colophon validate examples/run-colophon-locus-brief.md \
  --grants examples/frontmatter-grant.yml
```

```
PASS  examples/run-colophon-locus-brief.md  (0 error(s), 0 warning(s))
```

## 2. Add grants to one skill

Pick a skill that already produces something. Add `routes-*` keys to its front
matter. Start with two:

```yaml
metadata:
  hitl-score: "4"
  routes-kpi: "bhil-metrics"
  routes-promotion: "framework-master-table"
```

`hitl-score: "4"` means everything requires approval. That is the right setting
for week one — see [Migration Path](migration-path.md).

## 3. Emit a colophon

At the end of the skill's output, append:

```markdown

...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
skill:
  name: your-skill-name
  ladder: L3-skill
engagement:
  code: ACME-2026-Q3
origin:
  model: claude-opus-5
  at: 2026-07-24T09:17:00Z
content:
  bytes: 1458
  sha256: 031c38ceda20f9e88303beb13968ace46e1f09b2673c34813ccc574ea9a7b5c2
```

Compute the last two fields over the body — everything before the blank line
that precedes `...`, that blank line included:

```bash
python3 - <<'PY'
import hashlib, pathlib
body = pathlib.Path("outputs/brief.md").read_bytes()
print("bytes:", len(body))
print("sha256:", hashlib.sha256(body).hexdigest())
PY
```

## 4. Append a KPI block

```markdown

...
prior: <output of `colophon seal outputs/brief.md`>
kpi:
  route: bhil-metrics
  requires_approval: true
  observed:
    sources_reviewed: 47
    inference_ratio: 0.31
    promotion_candidates: 1
    hitl_minutes: 22
```

```bash
colophon seal outputs/brief.md
```

## 5. Append a promotion candidate

This is the block that pays for the whole thing.

```markdown

...
prior: <output of `colophon seal outputs/brief.md`>
promote:
  route: framework-master-table
  requires_approval: true
  candidates:
    - working_name: "Signal Decay Curve"
      from_ladder: L0-raw
      to_ladder: L1-pattern
      abstract: "What you noticed, in two or three sentences."
      evidence:
        - ACME-2026-Q3
      reuse_count: 1
      confidence: 0.6
```

`reuse_count: 1` is correct on first sighting. It becomes interesting at three.

## 6. Validate

```bash
colophon validate outputs/brief.md --grants skills/your-skill/SKILL.md
```

Fix whatever it reports. Every message names a requirement ID you can look up in
[Conformance](../reference/conformance.md).

## 7. Look at what the router would do

```bash
colophon route outputs/brief.md --grants skills/your-skill/SKILL.md --dry-run
```

```
run: RUN-20260724-0917   profile: visible
hitl floor active: True
----------------------------------------------------------------
  held         kpi          -> bhil-metrics — hitl-score floor
  held         promote      -> framework-master-table — hitl-score floor
----------------------------------------------------------------
0 dispatched, 2 held for approval, 0 quarantined
```

Everything held, nothing dispatched. That is the correct week-one state.

## What next

**Do not build the router yet.** Accumulate colophons for two weeks and read
them by hand. Confirm the promotion candidates are real IP and not noise before
automating anything on top of them — [Migration Path](migration-path.md) explains
why this step is not optional.

## Related reading

- [Migration Path](migration-path.md) — the six-step rollout
- [Authoring Front Matter](authoring-front-matter.md) — what belongs in the grant
- [Instrument Your First Skill](../support/articles/instrument-your-first-skill.md) — a longer walkthrough
