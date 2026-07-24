---
title: "ADR-0005 — Open questions deferred to v0.3"
description: "Four unresolved design questions, recorded rather than papered over."
date: 2026-07-24
status: Open
tags: [adr, open-questions, roadmap]
---

# ADR-0005 — Open questions deferred to v0.3

**Status:** Open · **Date:** 2026-07-24

Four questions the v0.2 draft does not resolve. Each is recorded with the
tradeoff as understood today, so that a later decision has something to argue
against.

## 1. Does `promote` belong in the run colophon or a separate stream?

Embedding it means promotion candidates are only discoverable by walking every
artifact. A dedicated append-only ledger would be queryable directly — but then
it is a sidecar registry, which is what this design was trying to avoid.

**Current position:** embedded, with the extraction step
([Obsidian and Dataview](../guides/obsidian-dataview.md)) providing
discoverability as a regenerable projection. That is a compromise, not a
resolution: the projection is a registry that happens to be rebuildable, and the
distinction may matter less in practice than it does in principle.

**What would settle it:** operating experience. If the extraction step proves
reliable over a quarter, embedded wins. If it drifts or gets skipped, the ledger
argument strengthens considerably.

## 2. Cross-engagement dedupe

If three engagements independently emit "Signal Decay Curve" under three
different working names, `reuse_count` stays at 1 for each and the threshold
never fires. The mechanism silently fails at exactly the case it exists to catch.

Two options:

| Approach | Accuracy | Likelihood of adoption |
|---|---|---|
| Fuzzy matching at the router | Lower | Higher — no author burden |
| Controlled vocabulary at emission | Higher | Lower — requires discipline |

The latter is more accurate and less likely to get used, which is the whole
problem in one sentence.

**Current position:** neither. The weekly promotion review catches it by hand
while volume is small. This does not scale, and it is the most likely source of
a silent failure in the first year.

## 3. Client visibility

Should a client-portal deliverable carry the full colophon, or a redacted one?

Full disclosure is a differentiator for an AI-enabled practice — it is auditable
provenance, which is a selling point. But it also exposes token costs, HITL
minutes, and internal KPIs, none of which a client needs and some of which
invite the wrong conversation.

**Current position:** probably two profiles, with `disclosure-tier` selecting.
A `client-shareable` profile would carry run identity, content hash, deliverable
list, and evidence classification, while omitting cost and effort metrics.

**Unresolved:** whether the redacted profile should be a *filter* applied at
delivery, or a separate colophon written alongside. A filter is simpler; a
separate document is honest about the fact that the client is holding a
different artifact.

## 4. Does `ladder` in front matter contradict the capability model?

It is arguably observed state, not declaration — a skill's maturity is a fact
about it, not a choice. By the allocation rule it should be Type A end matter.

But routers may need it before execution to gate behavior, and a field the
router cannot read before it runs is a field the router cannot gate on.

**Current position:** leaving it in front matter, mirrored from the last Type A
colophon. The mirroring makes the end matter authoritative and the front matter
a cache, which is defensible but does mean the two can drift.

**What would settle it:** whether any router actually gates on `ladder` in
practice. If none does, it moves to end matter and the contradiction dissolves.

## References

- [Rationale](../spec/01-rationale.md)
- [The Capability Model](../spec/04-capability-model.md)
- [Running a Promotion Review](../guides/promotion-ladder.md)
