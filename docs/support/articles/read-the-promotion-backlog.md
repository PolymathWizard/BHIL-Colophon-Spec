---
title: "Read the Promotion Backlog"
description: "Turn accumulated colophons into a ranked queue of candidate IP, and work it without drowning."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [how-to, promotion, backlog, dataview]
---

# Read the Promotion Backlog

**Goal:** a ranked, evidenced queue of patterns worth naming — reviewed in thirty
minutes a week.

**Prerequisites:** at least two weeks of colophons emitting `promote` blocks, and
the extraction step running. Without extraction, Dataview sees nothing and this
article does not apply yet.

## Generate the queue

```dataview
TABLE ladder, reuse-count, confidence, proposed-owner
FROM "framework-master-table"
WHERE reuse-count >= 3 AND ladder = "L1-pattern"
SORT confidence DESC
```

Everything at L1 with three or more independent sightings, most confident first.
**That query is the productization backlog, generated without anyone remembering
to maintain it.**

Without Obsidian, the same list from the shell:

```bash
for f in outputs/*.md; do
  colophon extract "$f" --json
done | python3 -c '
import json, sys
rows = [json.loads(line) for line in sys.stdin if line.strip().startswith("{")]
'
```

In practice the Dataview route is less work. The shell fallback matters when the
vault is not where the artifacts live.

## The two-list problem

The query above shows candidates already at three sightings. It does **not** show
the ones at one or two, which is where cross-engagement dedupe fails silently.

Pull both:

```dataview
TABLE working-name, reuse-count, confidence, engagement-code
FROM "framework-master-table"
WHERE reuse-count < 3
SORT working-name ASC
```

Scan this second list for **the same pattern under different names**. If three
engagements independently emitted "Signal Decay Curve", "hiring signal half-life",
and "recruiting lead-time indicator", each sits at `reuse_count: 1` and the
threshold never fires.

Merging them by hand is the current answer. It works while volume is small and it
is the most likely source of a silent miss in the first year — see
[ADR-0005, Question 2](../../decisions/adr-0005-open-questions-deferred.md).

## Working the queue

Thirty minutes, weekly. For each candidate at three or more sightings, apply the
four questions from
[Running a Promotion Review](../../guides/promotion-ladder.md):

1. Are the engagements actually unrelated?
2. Is it a pattern or a restatement?
3. Does it have boundaries?
4. Would you defend it to a client?

A "no" at any step stops the review for that candidate.

## Record every decision, including the rejections

Approve by appending a receipt:

```yaml
...
event: dispatched
run: RUN-20260724-0917
prior: 7e4073…c22a
approved_by: barry
dispatched_to: "framework-master-table"
```

Reject by appending a rejection:

```yaml
...
event: quarantined
run: RUN-20260724-0917
prior: 9a2b41…f03e
reviewed_by: barry
reason: "Three engagement codes, one client. Not independent."
```

The rejection record is what makes the queue converge. Without it, the next run
that notices the same thing re-proposes it and you review it again from scratch.

## Reading the trend, not just the queue

The queue tells you what to work on this week. The KPI series tells you whether
the practice is compounding at all:

```dataview
TABLE engagement-code, kpi-observed-promotion_candidates AS "Candidates"
FROM "runs"
SORT file.ctime DESC
LIMIT 20
```

Three things to watch over a quarter:

| Signal | Reading |
|---|---|
| Candidates per run trending to zero | Either the work stopped being novel, or the emitting instruction went stale |
| Candidates high, promotions near zero | The instruction is too eager — tighten it |
| Promotions steady, ladder positions static | Candidates are being approved but never advanced past L1 |

The third is the quiet failure. Approving a candidate moves it into the Master
Table; it does not name it, bound it, or build it. Those are project work and
belong on a roadmap, not in a weekly queue.

## Expected outcome

A queue that empties each week, a rejection log that stops the same candidates
recurring, and a `promotion_candidates` series you can point at when someone asks
whether the practice is getting richer in assets or just busier.

## Related

- [Running a Promotion Review](../../guides/promotion-ladder.md)
- [The CORTEX Ladder](../../reference/ladder-levels.md)
- [Obsidian and Dataview](../../guides/obsidian-dataview.md)
