---
title: "Tokenomics — The Allocation Rule"
description: "Front matter is charged on every conversation. End matter is free until read. That asymmetry decides what goes where."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [tokenomics, front-matter, umr, allocation]
related: ["01-rationale.md", "04-capability-model.md"]
---

# Tokenomics — The Allocation Rule

Where a field lives is not a filing preference. It is a recurring cost decision,
and the two locations have opposite cost curves.

## The core asymmetry

|  | Front Matter | End Matter (Colophon) |
|---|---|---|
| Written | Before the run | After the run |
| Speech act | Declaration / capability grant | Observation / dispatch request |
| Read at | Skill discovery — **every session** | Post-run, by the router only |
| Token cost | Charged on every conversation | **Zero until read** |
| Key limit | **6 spec-allowed keys** | Unbounded |
| Mutation | Rewrite whole file | O(1) append |
| Authority | **Grants** routes | **Selects** from granted routes |
| Analogy | A promise | A receipt |

Two rows carry most of the weight.

**Token cost.** Front matter is loaded into context for every skill, in every
session, whether or not the skill fires. A field crammed into `metadata:` is a
tax paid on every conversation that never invokes the skill. With a library of
dozens of skills, that tax is charged dozens of times over, continuously, for
data that is read approximately never.

**Key limit.** The Agent Skills spec allows six top-level keys in `SKILL.md`:
`name`, `description`, `license`, `compatibility`, `allowed-tools`, `metadata`.
Everything else nests under `metadata` as quoted strings. That surface is
contested and moves between runtime versions. End matter has no such cap.

## The allocation rule

> **Front matter carries only what is needed to decide whether to trigger.
> Everything else goes to end matter, `references/`, or the UMR sidecar.**

The rule is a single question applied per field: *does the model need this to
decide whether to fire the skill?* If yes, it is front matter and it earns its
recurring cost. If no, it is somewhere else.

The rule also explains why `description` deserves the space it takes. The
description **is** the trigger surface — it is the one field whose entire job is
the decision the rule is about. Spending tokens there is not a tax; it is the
purchase.

## Applied to the UMR v3.0 taxonomy

Running the rule across the ten-section Universal Metadata Record:

| UMR Section | Location | Why |
|---|---|---|
| Core Identification | Front matter (`metadata`) | Needed for discovery and registry join |
| Usage & Context | Front matter (`description`) | This *is* the trigger surface |
| Safety & Regulatory | Front matter (`metadata`) | Must gate **before** execution, not after |
| Security & Access | Front matter (`metadata`) | Capability grant — see [§4](04-capability-model.md) |
| Workflow & Logic | `references/` | Progressive disclosure, loaded on fire |
| Customization | `references/` | Loaded on fire |
| **Data & Metrics** | **End matter** | Observed values, unknowable beforehand |
| **Evaluation & Constraints** | **End matter** | Eval results accrue over time |
| **Scoring** | **End matter** | Computed post-run |
| **Connections** | **End matter** | Discovered through use |

**Four of ten UMR sections are structurally post-hoc.** They have been living in
the wrong place — not because someone filed them carelessly, but because until
end matter existed there was nowhere else to put them.

Note the pattern in the four: every one of them describes something that
*happened*. Metrics are measured. Evals are run. Scores are computed. Connections
are discovered. None can be honestly written in advance, and writing them in
advance is how they become fiction.

## Why safety stays in front matter

Safety & Regulatory and Security & Access look post-hoc — surely you learn about
risk by running the thing? — but they belong in front matter for a reason that
overrides the cost argument entirely.

**A gate that fires after execution is not a gate.**

`hitl-score`, `disclosure-tier`, and `regulatory` must be readable before the
skill runs, because their entire function is to constrain the run. Likewise, the
`routes-*` grants must precede the run: they define the boundary that end matter
is permitted to select within. A grant discovered after the fact grants nothing.

This is the exception that proves the allocation rule works. The rule asks what
is needed to decide whether to trigger. Safety fields are needed to decide
whether to trigger *at all*, and under what supervision. They pass.

## Three destinations, not two

The rule names three landing spots. They are not interchangeable:

| Destination | Loaded | Best for |
|---|---|---|
| Front matter | Every session | Trigger decision, safety gates, route grants |
| `references/` | On fire, progressively | Workflow logic, customization, long procedures |
| End matter | Post-run, by router | Observations, metrics, evals, promotion candidates |
| UMR sidecar | On demand, by query | Regenerable projection for Dataview and reporting |

The sidecar deserves a note: it is a **projection**, not a source. The colophon
stays the append-only source of truth, and the sidecar is regenerated from it so
Dataview has something to query. See
[Obsidian and Dataview](../guides/obsidian-dataview.md).

## Spec drift as a design constraint

The six-key front-matter cap is a moving target across runtimes and versions.
Anyone building on it is building on sand.

This architecture is *less* exposed than the alternative, not more: it pushes
fields **out of** the contested surface rather than **into** it. If a future
runtime tightens `metadata` further, a colophon-based practice loses nothing
that it was relying on. A practice that crammed its UMR into `metadata:` loses
its entire metadata layer.

Designing for spec drift usually means adding abstraction. Here it means
declining to depend on the volatile surface in the first place.

## Related reading

- [Rationale](01-rationale.md) — what the freed capacity is used for
- [The Capability Model](04-capability-model.md) — why grants must precede selection
- [Authoring Front Matter](../guides/authoring-front-matter.md) — practical field-by-field guidance
- [ADR-0001](../decisions/adr-0001-end-matter-over-front-matter.md) — the decision record
