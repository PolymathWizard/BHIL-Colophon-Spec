---
title: "Rationale — Extraction on Delivery"
description: "Why frameworks die before productization, and why end matter is the only place the fix can live."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [rationale, productization, cortex]
related: ["02-tokenomics.md", "03-document-types.md"]
---

# Rationale — Extraction on Delivery

This page explains the problem the colophon exists to solve. If you only read
one spec page before deciding whether this architecture is worth adopting, read
this one. Everything downstream is mechanism.

## The failure the CORTEX diagnostic named

**Frameworks and ideas die before productization.**

The abstraction step — turning a one-off client engagement into a named,
reusable, sellable asset — is manual, unscheduled, and loses every fight against
billable work. It is not that practitioners disagree that abstraction is
valuable. It is that abstraction is the only task on the list with no deadline,
no client waiting, and no invoice attached. It gets deferred until the details
are cold, and then it is not worth doing at all.

The failure is structural, not motivational. Any fix that depends on someone
remembering to do the abstraction will fail the same way, for the same reason.

## Why front matter cannot fix it

The obvious place to put productization metadata is front matter. It is
structured, it is already there, and tooling reads it.

It does not work, for a reason that has nothing to do with tooling:

> Front matter is written **before** the engagement runs. At that moment you do
> not yet know what pattern you found, what it cost, or whether it is worth
> promoting.

You cannot declare an observation you have not made. Front matter can hold
targets, definitions, and capability grants — all of which are knowable in
advance. It cannot hold the thing that actually matters for productization,
which is what happened.

## Why end matter can

End matter is written **after**. That makes it the natural home for
extraction-on-delivery: every skill run deposits, at the bottom of its own
output, the structured residue of what it just learned.

Three payloads matter, in ascending order of value:

| Payload | What it captures | Why it belongs here |
|---|---|---|
| KPIs | Observed cost, quality, and effort for this run | Values are unknowable beforehand |
| Tasks | Follow-up work the run surfaced | Discovered during execution, not planned |
| **Promotion candidates** | Patterns worth abstracting into named IP | The thing that was always getting skipped |

The third row is the point. A promotion candidate is a pattern the run noticed —
routed straight into the Framework Master Table, with evidence already attached.

**Productization stops being a separate task. It becomes a byproduct of
delivery.**

## The reuse threshold is the automation

A pattern observed once is noise. Observed three times across unrelated
engagements, it is a framework trying to be born.

That distinction is mechanizable. Each promotion candidate carries a
`reuse_count` and an `evidence` list of engagement codes. The Master Table
auto-surfaces any candidate crossing `reuse_count >= 3`. What was previously
"remember to abstract this someday" becomes a queue item with its own supporting
evidence pre-attached.

```yaml
promote:
  route: framework-master-table
  requires_approval: true
  candidates:
    - working_name: "Signal Decay Curve"
      from_ladder: L0-raw
      to_ladder: L1-pattern
      evidence: [ACME-2026-Q3, RUBICON-2026-Q1, GEEKWIRE-2025-Q4]
      reuse_count: 3
      confidence: 0.72
```

Nobody had to remember anything. The queue built itself out of delivery.

## The compounding metric

Among the KPIs, one deserves singling out: `promotion_candidates`.

Most practice metrics measure throughput — hours billed, documents delivered,
sources reviewed. Throughput tells you whether the practice is busy. It does not
tell you whether it is compounding. A practice can run at full utilization for
three years and end with exactly the same sellable assets it started with.

`promotion_candidates` is the metric that distinguishes compounding from
spinning. Tracked over quarters, it answers the only question that matters for a
practice built on named IP: *is delivery making us richer in assets, or just
busier?*

A second metric, `inference_ratio`, quantifies how much of a deliverable rests
on inference versus corroboration. It maps directly onto BHIL's existing
five-tier evidence classification — VERIFIED, CORROBORATED, UNCORROBORATED,
INFERENCE, STATED — and turns a qualitative quality posture into a number that
can trend.

## What this costs

Close to nothing, which is the argument's strongest form.

- **Token cost at rest:** zero. End matter is read post-run by the router, not
  loaded into context on every session. See [Tokenomics](02-tokenomics.md).
- **Write cost:** one append at EOF. No file rewrite, no re-seal of history.
- **Git cost:** a pure-addition diff at EOF. No context churn, no merge
  conflicts against concurrent front-matter edits.
- **Cognitive cost:** the skill already knows what it did. It is writing down
  what it would otherwise discard.

## What this is not

It is not a workflow engine. The colophon **proposes**; a router under human
authorization **disposes**. See [The Capability Model](04-capability-model.md).

It is not a registry. There is no central index to keep in sync — provenance
travels with the artifact. The tradeoff is discoverability, which is
[Open Question 1](../decisions/adr-0005-open-questions-deferred.md).

It is not a replacement for front matter. The two halves do different jobs, and
the split between them is the subject of the next page.

## Related reading

- [Tokenomics](02-tokenomics.md) — the allocation rule that decides what goes where
- [Two Document Types](03-document-types.md) — skill colophons versus run colophons
- [The Promotion Ladder](../guides/promotion-ladder.md) — how candidates become SKUs
- [Migration Path](../guides/migration-path.md) — instrument one skill, read by hand, then automate
