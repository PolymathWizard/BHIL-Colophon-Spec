---
title: "Routed Block Schemas"
description: "The five payloads a colophon can carry: deliverables, KPIs, tasks, promotion candidates, and signals."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [schema, deliverables, kpi, tasks, promote, signal]
related: ["04-capability-model.md", "01-rationale.md"]
---

# Routed Block Schemas

Five payload kinds. Each has a matching `routes-*` grant in front matter, and
each must declare a `route:` that is a member of it.

| Payload | Grant | Cardinality | Typical destination |
|---|---|---|---|
| `deliverables` | `routes-deliverable` | List | `client-portal`, `engagement-archive` |
| `kpi` | `routes-kpi` | Single mapping | `bhil-metrics` |
| `tasks` | `routes-task` | List | `hitl-queue` |
| `promote` | `routes-promotion` | Single mapping with `candidates` list | `framework-master-table` |
| `signal` | `routes-signal` | Single mapping with `emit` list | `sentinel-index` |

## Deliverables

What the run produced, where it goes, and how to prove it arrived intact.

```yaml
...
deliverables:
  - path: outputs/ACME-2026-Q3-LOCUS-brief.docx
    route: client-portal
    kind: brief
    pages: 14
    sha256: 71ba2f…04c8
    disclosure: client-confidential
  - path: outputs/ACME-2026-Q3-LOCUS-data.xlsx
    route: engagement-archive
    kind: dataset
    sha256: e07c44…1f9a
```

`sha256` is required (C-018). A deliverable without a digest is a filename, and
a filename proves nothing about the bytes that were actually delivered.

`disclosure` selects the profile used when rendering the artifact's own colophon
— see [Client Visibility](../decisions/adr-0005-open-questions-deferred.md).

## KPIs

Definitions and targets live in front matter; **observed values live here.**
Declaration versus observation, again. The router joins the two and computes
pass/fail without either side needing to know the other's business.

```yaml
...
kpi:
  route: bhil-metrics
  observed:
    sources_reviewed: 47
    citation_accuracy: 1.00
    inference_ratio: 0.31        # [INFERENCE] claims ÷ total claims
    framework_reuse: 3           # existing BHIL frameworks applied
    promotion_candidates: 2      # ← the compounding metric
    hitl_touches: 4
    hitl_minutes: 22
    token_cost: 184300
    time_to_delivery_h: 6.4
```

Two fields deserve attention beyond the rest.

**`inference_ratio`** quantifies how much of a deliverable rests on inference
versus corroboration — the quality axis BHIL's `[INFERENCE]` / `[CORROBORATED]`
tagging already exposes. A brief at 0.31 is doing real analytical work; the same
brief at 0.85 is speculation wearing a citation format. Tracking the ratio makes
that difference visible before a client discovers it.

**`promotion_candidates`** is the metric that tells you whether the practice is
compounding or just spinning. Every other KPI here measures how the run went.
This one measures whether the run left the practice better equipped than it
found it.

The `observed` mapping is open — additional metrics are permitted. The nine
above are the BHIL baseline, not a closed set.

## Tasks

Follow-up work the run surfaced but could not complete.

```yaml
...
tasks:
  - route: hitl-queue
    action: "Verify parcel-level zoning for 3 sites flagged ambiguous"
    assignee: barry
    due: 2026-07-28
    blocking: true
    idempotency_key: 3f8c91…22ba
  - route: hitl-queue
    action: "Confirm ACME NDA covers publication of the density methodology"
    assignee: barry
    due: 2026-07-26
    blocking: false
    idempotency_key: a04e77…9dc1
```

**`idempotency_key` is not optional** (C-007). Agent runs get repeated. Without
a stable dedupe key derived from `sha256(engagement + action_kind + subject)`, a
re-run floods the HITL queue — and a queue that cries wolf stops being read,
which costs more than the automation saved.

Derive the key from the *content* of the task, never from the run ID or a
timestamp. A key that changes per run is not a dedupe key; it is a UUID with
extra steps.

`blocking: true` marks work that must clear before the deliverable is considered
final. It is a claim about the engagement, not about the queue.

## Promotion candidates — the ladder feed

This is the block that pays for the whole architecture.

```yaml
...
promote:
  route: framework-master-table
  requires_approval: true
  candidates:
    - working_name: "Signal Decay Curve"
      cluster: competitive-intelligence
      from_ladder: L0-raw
      to_ladder: L1-pattern
      abstract: "Observed rate at which a competitor's public hiring signal loses
        predictive value for product launch timing; appears stable at ~90 days
        across three unrelated engagements."
      evidence:
        - ACME-2026-Q3
        - RUBICON-2026-Q1
        - GEEKWIRE-2025-Q4
      reuse_count: 3
      confidence: 0.72
      proposed_owner: barry
```

**The reuse threshold is the automation.** A pattern seen once is noise. Seen
three times across unrelated engagements, it is a framework trying to be born.
The Master Table can auto-surface any candidate crossing `reuse_count >= 3`,
which converts "remember to abstract this someday" into a queue item with
evidence already attached.

`requires_approval: true` is **mandatory** on promotion blocks (C-008). The
ladder is human-gated by design: an automated promotion pipeline that names its
own IP will fill the Master Table with plausible nonsense faster than anyone can
prune it.

`evidence` should list at least `reuse_count` engagement codes (C-015 warns
otherwise). An unevidenced reuse count is a claim about a pattern's generality
that nobody can check.

Ladder levels, per CORTEX:

```
L0-raw → L1-pattern → L2-named-framework → L3-skill → L4-sku
```

See [The Promotion Ladder](../guides/promotion-ladder.md) for what each
transition requires.

## Signals (SENTINEL)

Observations worth monitoring beyond the engagement that produced them.

```yaml
...
signal:
  route: sentinel-index
  emit:
    - subject: "acme-holdings"
      kind: expansion
      observation: "Three new distribution-center leases filed in TX since April"
      confidence: 0.81
      monitor_until: 2026-10-01
```

`monitor_until` gives the signal an expiry. Without one, a signal index becomes
an archive of things that were once interesting — which is the failure mode of
every watchlist ever built.

`confidence` is a self-assessment and should be read as such. It is useful for
sorting, not for arithmetic.

## Ordering and grouping

Payloads may share a block or occupy separate blocks. Separate blocks are
preferred when they are written at different moments, because each block seals
independently and a later correction then invalidates less.

Block 0 carries identity and the content seal, and by convention carries no
routed payload. Nothing forbids combining them; keeping them apart just makes
the origin block stable, which is convenient when it is the thing everything
else chains to.

## Related reading

- [The Capability Model](04-capability-model.md) — how each route is authorized
- [Field Reference](../reference/field-reference.md) — every field, type, and requirement level
- [`schema/colophon.schema.json`](https://github.com/PolymathWizard/BHIL-Colophon-Spec/blob/main/schema/colophon.schema.json) — machine-readable definitions
