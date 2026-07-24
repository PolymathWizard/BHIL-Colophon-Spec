---
title: "Failure Modes"
description: "Seven ways this breaks, what each costs, and which ones have no syntactic fix."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [failure-modes, limitations, mitigation]
related: ["07-chain.md", "../support/troubleshooting.md"]
---

# Failure Modes

Every one of these is real. Two have no clean fix, and saying so is more useful
than pretending otherwise.

| Failure | Detected by | Fix available |
|---|---|---|
| Concatenation | Nothing automatic | **No syntactic fix** |
| Editor mangling | Chain verification | `.gitattributes` + `.editorconfig` |
| Dataview blindness | Silent — Master Table stops updating | Extraction step |
| Unbounded growth | File size | Periodic compaction |
| Renderer passthrough | Visual inspection | HTML-comment profile |
| Truncation ambiguity | `content.bytes`, terminal marker | Partial |
| Spec drift | Runtime upgrade | Structural — less exposed than the alternative |

## Concatenation

Joining two artifacts strands the first colophon mid-file, where a reverse scan
will not find it.

```
[artifact A body]
...
colophon: 0.2          ← now invisible: the scan starts from EOF
run: RUN-A
[artifact B body]
...
colophon: 0.2          ← only this one is found
run: RUN-B
```

**No syntactic fix.** The reverse scan is what makes appends O(1); a forward
scan that found both would give up that property and still not know which
colophon described which half.

Merge tooling must be colophon-aware: on concatenation, extract each region
first, then re-emit them as a single chained sequence with an
`event: merged` block recording the join. Until such tooling exists, treat
concatenation of colophoned artifacts as a manual operation.

## Editor mangling

Trailing-whitespace stripping and CRLF conversion break seals. The failure is
worse than it sounds because it is indistinguishable from tampering, and a
tamper signal that fires on routine editing trains everyone to ignore tamper
signals.

Mitigate with `canon: lf` plus the two config files this repository ships:

```gitattributes
*.md text eol=lf
```

```ini
[*.md]
trim_trailing_whitespace = false
```

If seals break immediately after a clone on Windows and nobody edited anything,
this is why.

## Dataview blindness

**Dataview reads front matter only.** End matter is invisible to it. This is a
real limitation, not a footnote — and it fails *silently*, which makes it the
most dangerous item on this page. Nothing errors. The Master Table simply stops
gaining rows, and by the time anyone notices, months of promotion candidates are
sitting unread at the bottom of artifacts.

Fix with an extraction step: on commit, lift the latest colophon into the
companion `UMR.md` sidecar's front matter as flat quoted strings. The colophon
stays the append-only source of truth; the sidecar is a regenerable projection
for querying.

```bash
colophon extract outputs/brief.md > vault/UMR/RUN-20260724-0917.md
```

```dataview
TABLE ladder, reuse-count, confidence, proposed-owner
FROM "framework-master-table"
WHERE reuse-count >= 3 AND ladder = "L1-pattern"
SORT confidence DESC
```

That query is the productization backlog, generated without anyone remembering
to maintain it. **Do not skip the extraction step** — see
[Obsidian and Dataview](../guides/obsidian-dataview.md).

## Unbounded growth

A long-lived `SKILL.md` accumulates eval blocks indefinitely. Compact
periodically: replace blocks `1..k` with one `event: compact` block carrying the
hash of what it replaced. History stays attested even where detail is discarded.

Compaction is correct for Type A skill colophons. It is **wrong** for Type B run
colophons on client deliverables, where the discarded detail is exactly what an
audit exists to inspect.

## Renderer passthrough

Markdown renderers unaware of `...` will display the block as body text. A
client opening a brief and finding a YAML dump under the conclusion is a bad
look regardless of how principled the YAML is.

For client-facing deliverables use the HTML-comment profile, which renders as
nothing everywhere today:

```markdown
<!--colophon
...
colophon: 0.2
run: RUN-20260724-0917
-->
```

For internal `SKILL.md` files the visible form is better — you want to see it.

Both profiles parse identically; the reference parser detects which is in use.
Select by `disclosure-tier`.

## Truncation ambiguity

EOF closes the region, so a truncated file looks valid. A colophon cut off
mid-region is not distinguishable from one that simply ended.

Two partial defenses:

- `content.bytes` in block 0 detects **body** truncation. Cheap, no cost.
- A terminal `...#N` line detects **colophon** truncation, at the cost of some
  elegance — the region no longer ends cleanly at EOF, and every append must
  rewrite the terminal marker, which gives up part of the O(1) property.

The reference validator enforces both when present (C-012 and the parser's
count check). Use `content.bytes` always; use the terminal marker only where
truncation is a live risk, such as artifacts moving through systems that impose
size limits.

## Spec drift

The six-key front-matter cap is a moving target across runtimes and versions.

This architecture is **less** exposed than the alternative, since it pushes
fields out of the contested surface rather than into it. A practice that crammed
its UMR into `metadata:` loses its metadata layer when a runtime tightens the
cap. A colophon-based practice loses nothing it was relying on.

This is not immunity. `description`, `name`, and `allowed-tools` remain load
bearing, and a runtime that changed *those* would still hurt. It is a reduction
in surface area, which is the most that can be claimed honestly.

## Related reading

- [Troubleshooting](../support/troubleshooting.md) — symptom-first diagnosis
- [The Chain](07-chain.md) — what the seals actually cover
- [FAQ](../support/faq.md) — common questions about these limits
