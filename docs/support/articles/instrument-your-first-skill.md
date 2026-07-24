---
title: "Instrument Your First Skill"
description: "Add colophon emission to an existing skill and confirm it works, without building a router."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [how-to, instrumentation, adoption]
---

# Instrument Your First Skill

**Goal:** one existing skill emits a valid, routable colophon on every run —
with no router, no automation, and no risk to client deliverables.

**Time:** about an hour, plus two weeks of reading output.

## Prerequisites

- A skill that runs at least weekly
- `make install` completed
- Ten minutes a week for the next two weeks

## Choosing the skill

Pick for **frequency and safety**, not importance.

| Criterion | Why |
|---|---|
| Runs weekly or more | You need a sample within two weeks |
| Output already reviewed | Mistakes get caught by an existing process |
| Internal, not client-facing | The first bug in new instrumentation should not reach a client |

`bhil-docx` fits all three. A quarterly client-facing framework does not.

## Step 1 — Add two grants

```yaml
metadata:
  hitl-score: "4"
  routes-kpi: "bhil-metrics"
  routes-promotion: "framework-master-table"
```

Two grants, not five. `routes-deliverable` can wait until the router exists;
until then there is nothing to dispatch to.

`hitl-score: "4"` forces approval on everything. That is deliberate for week one.

## Step 2 — Add the emission instruction

At the end of the skill's instructions, add roughly this:

> After delivering the artifact, append a colophon block at EOF. Record the run
> identity, the observed KPIs for this run, and any promotion candidates.
>
> A promotion candidate is a pattern you observed that appears to generalize
> beyond this engagement — one you would defend in a client brief. State the
> mechanism and the magnitude. If nothing meets that bar, emit no `promote`
> block. Most runs will not have one.

The last two sentences matter more than the rest. An instruction that asks a
model to "identify promotion candidates" gets candidates on every run,
enthusiastically and indiscriminately. An instruction that sets a bar and grants
permission to emit nothing gets a usable signal.

## Step 3 — Run it and validate

```bash
colophon validate outputs/latest.md --grants skills/bhil-docx/SKILL.md
```

Expect failures on the first run. Common ones:

| Message | Fix |
|---|---|
| C-011 digest mismatch | Off by the separator newline — `colophon seal <file> -v` |
| C-008 promote without approval | Add `requires_approval: true` |
| C-007 missing idempotency_key | Derive from task content |
| C-005 ungranted route | The model invented a destination — tighten the instruction |

That last one is worth noting rather than just fixing: it is the capability
model doing exactly its job on your first day.

## Step 4 — See what a router would do

```bash
colophon route outputs/latest.md --grants skills/bhil-docx/SKILL.md --dry-run
```

```
hitl floor active: True
  held         kpi          -> bhil-metrics — hitl-score floor
  held         promote      -> framework-master-table — hitl-score floor
0 dispatched, 2 held for approval, 0 quarantined
```

Zero dispatched is the correct week-one result.

## Step 5 — Read by hand for two weeks

**Do not skip this.** Keep a tally:

| Week | Runs | Candidates emitted | Would promote |
|---|---|---|---|
| 1 | | | |
| 2 | | | |

A ratio below roughly one in four means the emitting instruction is too eager.
Tighten it and run another two weeks. The problem is upstream of any automation
you might build, and no router fixes it.

## Expected outcome

After two weeks you should have:

- Every run emitting a valid colophon
- A KPI series showing `inference_ratio` and `promotion_candidates` over time
- A hand-reviewed judgment on whether the candidates are real

Only then does [step 3 of the migration path](../../guides/migration-path.md)
— building the router — make sense.

## Troubleshooting

→ [Troubleshooting](../troubleshooting.md) for symptom-first diagnosis.

## Related

- [Quickstart](../../guides/quickstart.md)
- [Migration Path](../../guides/migration-path.md)
- [Authoring Front Matter](../../guides/authoring-front-matter.md)
