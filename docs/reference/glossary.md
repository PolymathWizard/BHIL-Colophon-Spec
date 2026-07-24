---
title: "Glossary"
description: "Terms used across the specification, defined once."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [glossary, terminology]
related: ["conformance.md", "field-reference.md"]
---

# Glossary

| Term | Definition | First appears |
|---|---|---|
| **Block** | One appended YAML document within a colophon region, opened by `...` | [The Chain](../spec/07-chain.md) |
| **Canon** | Byte canonicalization rule. Only `lf` is defined; CRLF breaks seals | [The Chain](../spec/07-chain.md) |
| **Colophon** | An append-only trailing metadata block on a `SKILL.md` or an artifact | [Rationale](../spec/01-rationale.md) |
| **Colophon region** | The sequence of blocks at the tail of a file, discovered by reverse scan | [The Chain](../spec/07-chain.md) |
| **Compaction** | Replacing blocks `1..k` with one `event: compact` block carrying their hash | [Failure Modes](../spec/09-failure-modes.md) |
| **CORTEX** | The BHIL diagnostic that named the productization failure and defined the ladder | [Rationale](../spec/01-rationale.md) |
| **Dispatch** | The router sending a routed item to its granted destination | [Capability Model](../spec/04-capability-model.md) |
| **End matter** | Metadata written *after* a run, at the tail of a file. A receipt | [Tokenomics](../spec/02-tokenomics.md) |
| **Extraction step** | Projecting a colophon into front matter so Dataview can query it | [Obsidian and Dataview](../guides/obsidian-dataview.md) |
| **Front matter** | Metadata written *before* a run, at the head of a file. A promise | [Tokenomics](../spec/02-tokenomics.md) |
| **Grant** | A `routes-*` front-matter key authorizing a set of destinations | [Capability Model](../spec/04-capability-model.md) |
| **HITL** | Human in the loop. Here, the approval queue routed items land in | [HITL](../spec/08-hitl.md) |
| **HITL floor** | A `hitl-score` of 4 or 5, forcing approval regardless of the run's proposal | [HITL](../spec/08-hitl.md) |
| **Idempotency key** | Content-derived dedupe key preventing re-runs from flooding the queue | [Block Schemas](../spec/05-block-schemas.md) |
| **Inertness rule** | End matter must never direct processing; it proposes, the router disposes | [Capability Model](../spec/04-capability-model.md) |
| **Ladder** | The five CORTEX maturity levels from `L0-raw` to `L4-sku` | [Ladder Levels](ladder-levels.md) |
| **Master Table** | The Framework Master Table, BHIL's registry of named IP | [Rationale](../spec/01-rationale.md) |
| **Origin block** | Block 0, carrying version, identity, and the content seal | [Field Reference](field-reference.md) |
| **Profile** | Serialization style: `visible` (bare `...`) or `comment` (HTML-wrapped) | [Failure Modes](../spec/09-failure-modes.md) |
| **Promotion candidate** | A pattern proposed for a ladder transition, with evidence | [Block Schemas](../spec/05-block-schemas.md) |
| **Quarantine** | Where the router puts items proposing ungranted destinations | [Capability Model](../spec/04-capability-model.md) |
| **Reuse threshold** | Three sightings across unrelated engagements; the L0→L1 gate | [Ladder Levels](ladder-levels.md) |
| **Router** | The component that reads a colophon, enforces the grant, and dispatches | [Capability Model](../spec/04-capability-model.md) |
| **Run colophon** | Type B. Facts about one execution, written once at delivery | [Document Types](../spec/03-document-types.md) |
| **Seal** | A recorded digest covering a byte range, `content.sha256` or `prior` | [The Chain](../spec/07-chain.md) |
| **Sidecar** | A `.colophon.md` file beside a binary that cannot carry end matter inline | [Binary Sidecars](../spec/06-binary-sidecars.md) |
| **Skill colophon** | Type A. Facts about a skill definition, accruing over months | [Document Types](../spec/03-document-types.md) |
| **UMR** | Universal Metadata Record, the ten-section taxonomy this allocates | [Tokenomics](../spec/02-tokenomics.md) |

## Evidence classification

Shared vocabulary across all BHIL frameworks, referenced by `inference_ratio`:

| Tag | Meaning |
|---|---|
| `VERIFIED` | Confirmed directly against a primary source |
| `CORROBORATED` | Two or more independent sources agree |
| `UNCORROBORATED` | One source, not independently confirmed |
| `INFERENCE` | Derived by reasoning, not observed |
| `STATED` | Asserted by an interested party, recorded as their claim |
