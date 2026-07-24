---
title: "The CORTEX Ladder"
description: "Five maturity levels from raw observation to sellable SKU, and what each transition requires."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [ladder, cortex, productization, maturity]
related: ["../guides/promotion-ladder.md", "../spec/01-rationale.md"]
---

# The CORTEX Ladder

```
L0-raw → L1-pattern → L2-named-framework → L3-skill → L4-sku
```

Five levels. Each transition is a gate with an evidence requirement, and each is
human-approved.

## The levels

| Level | What it is | Exists as | Sellable |
|---|---|---|---|
| `L0-raw` | An observation from one engagement | A note, a finding in a brief | No |
| `L1-pattern` | The same observation across unrelated engagements | A Master Table row with evidence | No |
| `L2-named-framework` | A pattern with a name, a method, and boundaries | A documented methodology | Indirectly |
| `L3-skill` | A framework executable by an agent | A `SKILL.md` with evals | Yes, as delivery capacity |
| `L4-sku` | A skill packaged as a commercial offer | A priced, scoped engagement type | Yes, directly |

## Transitions

### L0 → L1: the reuse threshold

**Requires:** `reuse_count >= 3` across **unrelated** engagements, with evidence
codes attached.

A pattern seen once is noise. Seen three times across unrelated engagements, it
is a framework trying to be born. "Unrelated" is load-bearing: three sightings
within one client's three workstreams is one sighting with extra steps.

This is the only transition that can be automatically surfaced. Every later one
requires judgment that does not reduce to a counter.

### L1 → L2: naming and bounding

**Requires:** a name, a stated method, and — most importantly — stated
boundaries. What does this framework *not* apply to?

A framework without stated boundaries is a slogan. The boundary statement is
also what makes the framework falsifiable, which is what separates methodology
from branding.

### L2 → L3: executability

**Requires:** a `SKILL.md` with a trigger description precise enough to fire
correctly, plus eval results. Trigger precision and recall are recorded in the
skill's Type A colophon and accrue over months.

The gate here is empirical: a skill that fires on the wrong requests is worse
than no skill, because it displaces the correct manual approach with a confident
wrong one.

### L3 → L4: commercial packaging

**Requires:** a scope, a price, a delivery timeline, and at least one engagement
delivered at that scope and price.

Not "could be sold" — **has been sold**. The distinction is the entire
difference between a portfolio and a catalog.

## Where the ladder is recorded

| Level of | Recorded in | Field |
|---|---|---|
| A skill's current position | Front matter, mirrored from Type A colophon | `metadata.ladder` |
| A proposed transition | Run colophon `promote` block | `from_ladder`, `to_ladder` |
| An approved transition | Framework Master Table row | `ladder` |

The mirroring in row one is a known wart: a skill's maturity is arguably an
observed fact rather than a declaration, which would make it end matter. It sits
in front matter because routers may need it before execution to gate behavior.
See [ADR-0005](../decisions/adr-0005-open-questions-deferred.md).

## Querying the backlog

```dataview
TABLE ladder, reuse-count, confidence, proposed-owner
FROM "framework-master-table"
WHERE reuse-count >= 3 AND ladder = "L1-pattern"
SORT confidence DESC
```

Everything at L1 with three or more sightings is a candidate for naming. That
list is the productization backlog, and nobody has to maintain it.

## Related reading

- [The Promotion Ladder](../guides/promotion-ladder.md) — running a promotion review
- [Rationale](../spec/01-rationale.md) — why the ladder feed pays for the architecture
