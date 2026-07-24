---
title: "Running a Promotion Review"
description: "Turning a queue of candidates into named IP without filling the Master Table with noise."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [promotion, review, ladder, governance]
related: ["../reference/ladder-levels.md", "obsidian-dataview.md"]
---

# Running a Promotion Review

The mechanism surfaces candidates. Judgment decides which are real. This guide
is about the judgment.

## Cadence

Weekly, thirty minutes. Longer intervals let the context go cold, which is the
original failure this architecture exists to prevent.

Pull the queue:

```dataview
TABLE ladder, reuse-count, confidence, proposed-owner
FROM "framework-master-table"
WHERE reuse-count >= 3 AND ladder = "L1-pattern"
SORT confidence DESC
```

## The four questions

For each candidate, in order. A "no" at any step stops the review for that
candidate.

### 1. Are the engagements actually unrelated?

`reuse_count: 3` with three engagement codes from the same client is **one**
sighting with extra steps. The same holds for three workstreams of one program,
or three briefs written by the same analyst in the same month.

Independence is what makes a repeated observation evidence of generality rather
than evidence of habit.

### 2. Is it a pattern or a restatement?

"Competitors expand before announcing" is a restatement of what competition is.
"A competitor's public hiring signal loses predictive value for launch timing at
roughly 90 days" is a pattern: it has a mechanism, a magnitude, and a way to be
wrong.

The test: **could this be false?** If not, it is not a finding.

### 3. Does it have boundaries?

Where does it *not* apply? A candidate that claims to apply everywhere applies
nowhere in particular, and will embarrass you the first time a client tests it
against their edge case.

Boundaries are required for the L1 → L2 transition anyway. Establishing them at
review time is cheaper than discovering them in delivery.

### 4. Would you defend it to a client?

The final filter. Not "is it interesting" — would you put it in a brief with
your name on it.

## Recording the decision

Approving a candidate means appending a dispatch receipt, not editing the
original block:

```yaml
...
event: dispatched
run: RUN-20260724-0917
prior: 7e4073…c22a
approved_by: barry
dispatched_to: "framework-master-table"
```

Rejecting means recording the rejection, which matters more than it sounds:

```yaml
...
event: quarantined
run: RUN-20260724-0917
prior: 9a2b41…f03e
reviewed_by: barry
reason: "Three engagement codes, one client. Not independent."
```

A rejected candidate that is never recorded gets re-proposed by the next run
that notices the same thing, and you review it again from scratch. The rejection
record is what makes the queue converge.

## When candidates are consistently noise

If a two-week sample yields fewer than roughly one promotable candidate in four,
the problem is the emitting prompt, not the review.

Tighten it. The instruction that produces good candidates asks for patterns
observed **across** engagements, with a stated mechanism, that the run would
defend. The instruction that produces noise asks the model to "identify
promotion candidates," which any model will do enthusiastically and
indiscriminately.

## Cross-engagement dedupe

If three engagements independently emit the same pattern under three different
working names, `reuse_count` stays at 1 for each and the threshold never fires.

There is no automated fix in v0.2. The options are fuzzy matching at the router
or a controlled vocabulary at emission time — the latter is more accurate and
less likely to get used. See
[Open Question 2](../decisions/adr-0005-open-questions-deferred.md).

Until then, the weekly review is the dedupe: scan the L0 candidates alongside
the L1 ones and merge by hand. Thirty minutes weekly is enough to catch it while
the volume is small.

## Ladder transitions beyond L1

| Transition | Gate |
|---|---|
| L0 → L1 | `reuse_count >= 3`, unrelated engagements |
| L1 → L2 | A name, a stated method, stated boundaries |
| L2 → L3 | A `SKILL.md` with trigger evals |
| L3 → L4 | A scope, a price, and one engagement delivered at both |

Only the first is queue-driven. The rest are project work, and they belong on a
roadmap rather than in a weekly review.

## Related reading

- [The CORTEX Ladder](../reference/ladder-levels.md) — the levels in full
- [Obsidian and Dataview](obsidian-dataview.md) — generating the queue
- [Rationale](../spec/01-rationale.md) — why the queue exists at all
