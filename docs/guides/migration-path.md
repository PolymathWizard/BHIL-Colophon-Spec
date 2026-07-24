---
title: "Migration Path"
description: "Six steps from one instrumented skill to a chained, routed library. Do them in order."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [migration, rollout, adoption]
related: ["quickstart.md", "promotion-ladder.md"]
---

# Migration Path

Six steps. The ordering is the advice — each step exists to de-risk the one
after it.

## 1. Instrument one skill

Add `routes-kpi` and `routes-promotion` to `bhil-docx`. Emit `kpi` and `promote`
blocks only. **No router yet — just accumulate.**

Why `bhil-docx`: it runs often, its output is already reviewed, and it is
internal. A skill that runs weekly gives you a sample in two weeks. A skill that
runs quarterly gives you nothing to learn from before you have already committed.

## 2. Read them by hand for two weeks

Confirm the promotion candidates are real IP and not noise **before** automating
anything on top of them.

This is the step everyone wants to skip, and skipping it is how you end up with
a Master Table full of restated obvious observations. What you are testing is
not whether the mechanism works — it will — but whether the candidates it
surfaces are worth a human's attention. If two weeks of candidates produce
nothing you would defend in front of a client, the problem is upstream of the
routing and no amount of automation fixes it.

Keep a tally: candidates emitted, candidates you would actually promote. A ratio
below roughly one in four means the emitting prompt is too eager.

## 3. Build the router for two destinations only

`framework-master-table` and `hitl-queue`. Nothing else. **Everything
`requires_approval: true`.**

Two destinations is enough to exercise grant validation, quarantine, and the
approval receipt. Adding `client-portal` at this stage means the first bug in a
new component lands on a client deliverable.

## 4. Add the extraction step

Project the latest colophon into the UMR sidecar's front matter so Dataview sees
the ladder. Without this, the Master Table silently stops updating — see
[Obsidian and Dataview](obsidian-dataview.md).

Silently is the operative word. There is no error. Do this before you start
relying on the queries.

## 5. Backfill Type A colophons

Across the skill library, with current ladder positions from the 196-row Master
Table.

Backfill is bulk and boring, which is why it comes after the parts that need
judgment. One `SKILL.md` at a time, one block each, recording the ladder
position and most recent eval as of today. Do not fabricate historical eval
blocks — a chain whose early entries are invented is worse than a chain that
starts today.

## 6. Enable chaining last

Once the field set has stopped moving. **Sealing a schema you are still editing
just means re-sealing.**

Chaining costs nothing to add later and costs real friction to maintain while
fields are churning. Every schema change during steps 1–5 would otherwise
invalidate every seal written so far, and the resulting habit of "just
regenerate the hashes" is exactly the habit that makes tamper-evidence
worthless.

## The dependency graph

```mermaid
graph TD
    S1[1. Instrument one skill] --> S2[2. Read by hand, 2 weeks]
    S2 --> S3[3. Router, 2 destinations]
    S3 --> S4[4. Extraction step]
    S4 --> S5[5. Backfill Type A]
    S3 --> S6[6. Enable chaining]
    S5 --> S6
    S2 -. "if candidates are noise" .-> X[Fix the emitting prompt<br/>before automating]
```

## Rollback

Every step is independently reversible, which is the point of the ordering.

| Step | To roll back |
|---|---|
| 1 | Remove the `routes-*` keys. Existing colophons become inert text. |
| 2 | Nothing to roll back. |
| 3 | Stop running the router. Colophons accumulate unrouted, as in step 1. |
| 4 | Delete the sidecars. The colophon remains the source of truth. |
| 5 | Blocks are append-only; leave them. They describe a real state. |
| 6 | Stop writing `prior`. Existing seals stay valid over their own ranges. |

Nothing here creates a state you cannot walk away from, which is deliberate. An
architecture that requires commitment before evidence does not deserve the
commitment.

## Related reading

- [Quickstart](quickstart.md) — step 1 in detail
- [The Promotion Ladder](promotion-ladder.md) — what to do with candidates in step 2
- [Obsidian and Dataview](obsidian-dataview.md) — step 4
