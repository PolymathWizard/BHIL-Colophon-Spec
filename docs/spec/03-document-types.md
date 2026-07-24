---
title: "Two Document Types"
description: "Skill colophons and run colophons have different lifecycles. Conflating them is the most common implementation error."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [document-types, lineage, skill-colophon, run-colophon]
related: ["01-rationale.md", "06-binary-sidecars.md"]
---

# Two Document Types

There are exactly two kinds of colophon. Do not conflate them. They attach to
different files, record different facts, and accrue on different clocks.

## Type A — Skill Colophon

**Attaches to:** `SKILL.md` itself
**Records:** facts about the skill *definition*
**Accrues:** slowly, over months — roughly one block per eval cycle

A skill colophon is the maturity record of a capability. Its blocks carry
version, ladder position, eval scores, trigger precision and recall, and
eventually deprecation.

```yaml
...
colophon: 0.2
canon: lf
type: skill
skill:
  name: bhil-docx
  version: 2.1.0
  ladder: L3-skill
eval:
  at: 2026-06-02
  trigger_precision: 0.94
  trigger_recall: 0.90
  n_cases: 112
  note: "Precision gain traced to the explicit BHIL-style trigger phrase."
```

The value is the sequence, not any single block. Three eval blocks appended over
six months are a *trend* in trigger precision — evidence that the skill is
getting better or worse at knowing when to fire. One eval block is a snapshot
that anyone could have written optimistically.

## Type B — Run Colophon

**Attaches to:** each artifact a skill produces (inline or as a sidecar)
**Records:** facts about *one execution*
**Accrues:** written once, at delivery

A run colophon is the receipt for a single delivery. Its blocks carry inputs,
deliverables, KPIs, tasks, promotion candidates, and signals.

```yaml
...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
skill:
  name: bhil-locus-brief
  sha256: 4f2a1c88…c19d
  ladder: L3-skill
engagement:
  client: acme-holdings
  code: ACME-2026-Q3
  framework: LOCUS
origin:
  model: claude-opus-5
  at: 2026-07-24T09:17:00Z
  duration_s: 412
```

Where a skill colophon is longitudinal, a run colophon is a point observation.
Its blocks are appended within minutes of one another and then the document is
done.

## The comparison

| | Type A — Skill | Type B — Run |
|---|---|---|
| Host file | `SKILL.md` | The delivered artifact, or its sidecar |
| Subject | The capability | One execution |
| Cadence | Months | Minutes |
| Typical block count | 3–20 over a skill's life | 2–8, all at delivery |
| Growth risk | **Unbounded** — needs compaction | Bounded by delivery |
| Primary consumer | Skill library maintainer, eval tooling | Router, client, audit |
| Marker | `type: skill` | `run:` present |

That "growth risk" row has a practical consequence: a long-lived `SKILL.md`
accumulates eval blocks indefinitely. Compact periodically, replacing blocks
`1..k` with a single `event: compact` block carrying the hash of what it
replaced. History stays attested even where detail is discarded. See
[Failure Modes](09-failure-modes.md).

## They link

A run colophon references its skill colophon by hash. That gives full lineage in
one hop:

> *This brief was produced by `bhil-locus-brief` at commit `4f2a…`, which was at
> ladder level L3 with trigger precision 0.94 as of its last eval.*

The link is the `skill.sha256` field in the run colophon's origin block. It
resolves to a specific state of the skill definition, not merely to a name — so
"which version of the skill produced this?" has an answer that survives the skill
being edited afterward.

```mermaid
graph LR
    A["SKILL.md<br/>Type A colophon<br/>ladder: L3, precision: 0.94"]
    B["ACME brief<br/>Type B colophon<br/>run: RUN-20260724-0917"]
    C["ACME dataset<br/>Type B colophon<br/>run: RUN-20260724-0917"]
    B -- "skill.sha256 = 4f2a…" --> A
    C -- "skill.sha256 = 4f2a…" --> A
```

This is the property that makes an audit tractable. A client asking "how was
this produced, and was the process any good?" gets a chain of custody rather
than an assurance.

## Why the distinction is load-bearing

Three concrete failures follow from conflating the types.

**Eval scores in the wrong document.** Putting a trigger-precision score in a
run colophon implies it was measured on that run. It was not; it was measured on
an eval set. The number is real but the attribution is fiction, and fiction in a
provenance record is worse than a gap.

**KPIs averaged across the wrong axis.** Run KPIs aggregate per engagement.
Skill KPIs aggregate per capability over time. A dashboard that mixes them
produces a number that answers no question anyone asked.

**Compaction applied to deliveries.** Compaction is correct for a skill file
that will accrue blocks for years. Applying it to a client deliverable destroys
exactly the detail an audit exists to inspect.

## Choosing a type

If you are unsure which you are writing, ask what changes when the skill is
edited tomorrow:

- If the fact would need updating → **Type A**. It describes the capability.
- If the fact stays true forever → **Type B**. It describes something that
  happened, and what happened does not change.

That test also explains why `ladder` is contested. A skill's maturity is
arguably an observed fact, not a declaration — which would make it Type A end
matter. But routers may need it *before* execution to gate behavior, which
argues for front matter. It currently sits in front matter, mirrored from the
last Type A colophon. See
[ADR-0005](../decisions/adr-0005-open-questions-deferred.md).

## Related reading

- [Binary Sidecars](06-binary-sidecars.md) — Type B for `.docx`, `.pptx`, `.xlsx`
- [The Chain](07-chain.md) — how blocks in either type seal against each other
- [Field Reference](../reference/field-reference.md) — which fields are legal in which type
