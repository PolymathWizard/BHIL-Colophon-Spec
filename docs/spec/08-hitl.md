---
title: "HITL and Supervised Automation"
description: "The inertness rule enforces the trust posture mechanically rather than by policy."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [hitl, supervision, approval, governance]
related: ["04-capability-model.md", "05-block-schemas.md"]
---

# HITL and Supervised Automation

The colophon is inert. That inertness is not a limitation worked around; it is
the mechanism by which the trust posture is enforced without depending on
anyone's discipline.

## The four steps

1. A skill run appends its colophon. **Nothing has happened yet.**
2. The router reads it, validates every `route:` against the front-matter grant,
   and rejects ungranted destinations.
3. Blocks with `requires_approval: true` land in the HITL queue rather than
   their destination.
4. On approval, the router dispatches and appends an `event: dispatched` block —
   which is itself chained.

The colophon is therefore both the request and, once approved, the receipt.
**There is no separate approval log to reconcile.**

That last property is worth more than it first appears. Every governance system
that maintains an approval log alongside the thing approved eventually has the
two drift apart, and the reconciliation is nobody's job. Here they are the same
bytes.

## The supervision floor

`hitl-score` in front matter sets the default:

| Score | Posture | Effect |
|---|---|---|
| 1 | Autonomous | Dispatch unless the block requests approval |
| 2 | Light | Dispatch unless the block requests approval |
| 3 | Standard | Dispatch unless the block requests approval |
| **4** | **Supervised** | **Force `requires_approval: true` on every block** |
| **5** | **Gated** | **Force `requires_approval: true` on every block** |

Scores 4 and 5 force approval on every block **regardless of what the run
proposes**.

> **A skill cannot lower its own supervision level.**

This is the same capability logic as routing, applied to supervision instead of
destinations. The grant is issued out of band, ahead of time. The run may
request *more* supervision than the floor requires; it may never request less.

An unreadable `hitl-score` fails **closed** — the reference router treats a
malformed score as a floor. A supervision control that fails open is not a
control.

## Mandatory approval regardless of score

Two cases require approval no matter what `hitl-score` says.

**Promotion candidates** (C-008). `promote` blocks MUST carry
`requires_approval: true`. The ladder is human-gated by design. An automated
promotion pipeline that names its own IP fills the Master Table with plausible
nonsense faster than anyone can prune it, and a Master Table nobody trusts is
worse than no Master Table.

**Anything the disclosure tier escalates.** A `client-confidential` deliverable
routed anywhere outside the granted client destinations should be treated as
requiring approval even where the route is technically granted. This is a
policy recommendation rather than a hard requirement, since the right behavior
depends on how the destinations are scoped.

## The approval receipt

On approval, the router appends:

```yaml
...
event: dispatched
run: RUN-20260724-0917
prior: 7e4073…c22a
approved_by: barry
dispatched_to: "framework-master-table"
```

Because this block is chained like any other, the approval record inherits the
same tamper-evidence as the request. Backdating an approval means editing a
block, which invalidates everything after it.

Generate one with:

```python
from bhil_colophon import parse_file, seal_next
from bhil_colophon.router import dispatch_event_block

colophon = parse_file("outputs/brief.md")
block = dispatch_event_block(
    run_id=colophon.run_id,
    prior_digest=seal_next(colophon),
    routes=["framework-master-table"],
    approver="barry",
)
open("outputs/brief.md", "a").write(block)
```

## Idempotency and queue trust

A HITL queue is only useful if it is read. It stops being read when it fills
with duplicates.

Every task carries an `idempotency_key` derived from
`sha256(engagement + action_kind + subject)`. The router suppresses any item
whose key it has already seen. A re-run of the same engagement produces the same
keys and therefore adds nothing.

Derive the key from task content, never from the run ID or timestamp. A key that
varies per run is a UUID, and a UUID deduplicates nothing.

## What a reviewer sees

The HITL queue entry is the routed item itself — not a summary of it. For a
promotion candidate, that means the reviewer sees the working name, the ladder
transition proposed, the abstract, every engagement code offered as evidence,
the reuse count, and the confidence.

That is roughly the minimum needed to answer the only question that matters at
that gate: *is this a real pattern, or did a model notice a coincidence three
times?*

Reviewing it takes a minute or two. The alternative — reconstructing the same
context months later from an engagement archive — takes an afternoon, which is
precisely why it never happened.

## Related reading

- [The Capability Model](04-capability-model.md) — the routing half of the same rule
- [Routed Block Schemas](05-block-schemas.md) — `requires_approval` per payload
- [Migration Path](../guides/migration-path.md) — start with everything requiring approval
