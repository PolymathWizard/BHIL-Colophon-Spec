---
title: "BHIL Colophon Specification"
description: "An append-only trailing metadata block for SKILL.md files and the artifacts they produce."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [overview, home]
---

# BHIL Colophon Specification

**An append-only trailing metadata block for `SKILL.md` files and the artifacts they produce.**

*Front matter is a promise. End matter is a receipt.*

---

## The problem

Frameworks and ideas die before productization. The abstraction step — turning a
one-off client engagement into a named, reusable, sellable asset — is manual,
unscheduled, and loses every fight against billable work.

Front matter cannot fix this, because front matter is written *before* the
engagement runs. At that moment you do not yet know what pattern you found, what
it cost, or whether it is worth promoting.

## The approach

The colophon is written *after*. Every skill run deposits, at the bottom of its
own output, the structured residue of what it just learned: KPIs, follow-up
tasks, and promotion candidates routed straight into the Framework Master Table.

**Productization stops being a separate task. It becomes a byproduct of
delivery.**

## Five ideas

| | |
|---|---|
| **Extraction on delivery** | Every run deposits promotion candidates with evidence attached → [Rationale](spec/01-rationale.md) |
| **The allocation rule** | Front matter is charged on every conversation; end matter is free until read → [Tokenomics](spec/02-tokenomics.md) |
| **The capability split** | Front matter declares the routing table; end matter selects from it → [Capability Model](spec/04-capability-model.md) |
| **The reuse threshold** | Three sightings across unrelated engagements is a framework trying to be born → [CORTEX Ladder](reference/ladder-levels.md) |
| **Append-only chaining** | Editing the body invalidates everything; appending invalidates nothing → [The Chain](spec/07-chain.md) |

## Start here

| If you want to... | Go to |
|---|---|
| Understand why this exists | [Rationale](spec/01-rationale.md) |
| Try it on one skill today | [Quickstart](guides/quickstart.md) |
| Roll it out across a practice | [Migration Path](guides/migration-path.md) |
| Know exactly what is required | [Conformance](reference/conformance.md) |
| Look up a field | [Field Reference](reference/field-reference.md) |
| Understand a design decision | [Decision Records](decisions/adr-0001-end-matter-over-front-matter.md) |
| Fix something broken | [Troubleshooting](support/troubleshooting.md) |
| Ask a question | [FAQ](support/faq.md) |

## Status

**v0.2 — Draft. Nothing frozen.**

Conformance requirement IDs are stable: a retired requirement is marked
*withdrawn*, never reused. Fields may still change, which is why
[the migration path](guides/migration-path.md) puts chaining last.

Four design questions remain open and are recorded rather than papered over in
[ADR-0005](decisions/adr-0005-open-questions-deferred.md), each with the criteria
that would settle it.

---

*Barry Hurd Intelligence Lab*
**Human-Directed. AI-Enabled. Commercially Tested.**
