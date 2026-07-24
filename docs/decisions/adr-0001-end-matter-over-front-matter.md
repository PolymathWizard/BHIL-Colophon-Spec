---
title: "ADR-0001 — Post-hoc metadata belongs in end matter"
description: "Four of ten UMR sections are structurally post-hoc and cannot live in front matter."
date: 2026-07-24
status: Accepted
tags: [adr, tokenomics, umr]
---

# ADR-0001 — Post-hoc metadata belongs in end matter

**Status:** Accepted · **Date:** 2026-07-24 · **Supersedes:** none

## Context

The CORTEX diagnostic identified that frameworks and ideas die before
productization: the abstraction step is manual, unscheduled, and loses every
fight against billable work.

The obvious remedy is structured metadata capturing what each engagement
learned. The obvious location is front matter, which is already structured and
already read by tooling.

Two facts make that location wrong.

**Front matter is written before the run.** At authoring time you do not know
what pattern you found, what it cost, or whether it is worth promoting. You
cannot declare an observation you have not made.

**Front matter is charged on every conversation.** It is loaded into context for
every skill, in every session, whether or not the skill fires. Fields crammed
into `metadata:` are a tax paid on conversations that never invoke the skill.
The Agent Skills spec compounds this with a six-key top-level cap that varies
across runtimes.

## Decision

Adopt the allocation rule:

> **Front matter carries only what is needed to decide whether to trigger.
> Everything else goes to end matter, `references/`, or the UMR sidecar.**

Applied to UMR v3.0, four of ten sections move to end matter: Data & Metrics,
Evaluation & Constraints, Scoring, and Connections. Safety & Regulatory and
Security & Access stay in front matter despite being partly observational,
because a gate that fires after execution is not a gate.

## Consequences

**Positive.** Zero token cost at rest for post-hoc fields. No six-key pressure.
O(1) appends instead of whole-file rewrites. Pure-addition Git diffs at EOF.
Reduced exposure to front-matter spec drift, since fields move *out of* the
contested surface.

**Negative.** Dataview cannot read end matter, requiring an extraction step that
fails silently if skipped (ADR-0003 addresses the projection; the failure mode
is documented). Two locations to check instead of one. Tooling that assumes
front matter is complete will see less than it did.

**Neutral.** `ladder` remains in front matter despite being arguably
observational, because routers may need it pre-execution. Revisit if routers
stop needing it.

## Alternatives considered

**Everything in front matter.** Rejected: cannot express observations, pays the
token tax continuously, and collides with the six-key cap.

**A sidecar registry as source of truth.** Rejected: provenance stops traveling
with the artifact, and the registry becomes a synchronization burden that is
nobody's job. Reintroduced in reduced form as a regenerable *projection*.

**External metrics database only.** Rejected: solves reporting but not
extraction. The whole point is that the residue is deposited at delivery, by the
run, without anyone remembering.

## References

- [Tokenomics](../spec/02-tokenomics.md)
- [Rationale](../spec/01-rationale.md)
