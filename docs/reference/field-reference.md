---
title: "Field Reference"
description: "Every field in a colophon block and a front-matter grant: type, requirement level, and which document type it belongs to."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [reference, fields, schema]
related: ["conformance.md", "../spec/05-block-schemas.md"]
---

# Field Reference

Requirement levels follow RFC 2119. **A** = skill colophon, **B** = run
colophon, **S** = sidecar.

## Block 0 — origin

| Field | Type | Level | Types | Notes |
|---|---|---|---|---|
| `colophon` | string | MUST | A B S | Spec version, currently `0.2` |
| `canon` | enum | SHOULD | A B S | Only `lf` is defined |
| `type` | enum | SHOULD | A B S | `run`, `skill`, `sidecar` |
| `run` | string | MUST (B) | B S | `RUN-YYYYMMDD-NNNN` |
| `skill.name` | string | MUST (A) | A B S | Producing skill |
| `skill.version` | string | SHOULD | A | Semantic version |
| `skill.sha256` | digest | SHOULD | B S | Lineage link to the skill colophon |
| `skill.ladder` | enum | SHOULD | A B | CORTEX level |
| `engagement.client` | string | MAY | B S | Omit in `public` disclosure profile |
| `engagement.code` | string | SHOULD | B S | Engagement identifier |
| `engagement.framework` | string | SHOULD | B S | BHIL framework applied |
| `origin.model` | string | SHOULD | B | Model that produced the artifact |
| `origin.at` | datetime | SHOULD | B | ISO 8601, UTC |
| `origin.duration_s` | number | MAY | B | Wall-clock seconds |
| `content.bytes` | integer | SHOULD | A B S | Body length; detects truncation |
| `content.sha256` | digest | MUST | A B S | Seal over `[0, R)` |
| `subject.path` | string | MUST (S) | S | The binary described |
| `subject.media_type` | string | SHOULD | S | MIME type |
| `subject.sha256` | digest | MUST (S) | S | Digest of the binary |

## Appended blocks

| Field | Type | Level | Notes |
|---|---|---|---|
| `prior` | digest | SHOULD | Seal over `[0, S_n)` |
| `event` | enum | MAY | `dispatched`, `quarantined`, `compact`, `deprecated` |
| `approved_by` | string | MUST if `event: dispatched` | Who authorized |
| `dispatched_to` | csv string | SHOULD | Destinations actually reached |

## `deliverables[]`

| Field | Type | Level | Notes |
|---|---|---|---|
| `path` | string | MUST | C-017 |
| `route` | string | MUST | Member of `routes-deliverable`, C-004/C-005 |
| `sha256` | digest | MUST | C-018 |
| `kind` | string | SHOULD | `brief`, `dataset`, `deck`, `memo` |
| `pages` | integer | MAY | |
| `disclosure` | enum | SHOULD | C-019 |
| `requires_approval` | boolean | MAY | Forced true under `hitl-score` >= 4 |

## `kpi`

| Field | Type | Level | Notes |
|---|---|---|---|
| `route` | string | MUST | Member of `routes-kpi` |
| `observed` | mapping | MUST | Observed values only; targets live in front matter |

Baseline metrics under `observed` — the mapping is open, these are the BHIL set:

| Metric | Type | Meaning |
|---|---|---|
| `sources_reviewed` | integer | Distinct sources consulted |
| `citation_accuracy` | 0–1 | Citations verified correct ÷ citations made |
| `inference_ratio` | 0–1 | `[INFERENCE]` claims ÷ total claims |
| `framework_reuse` | integer | Existing BHIL frameworks applied |
| `promotion_candidates` | integer | **The compounding metric** |
| `hitl_touches` | integer | Distinct human interventions |
| `hitl_minutes` | number | Human minutes consumed |
| `token_cost` | integer | Total tokens |
| `time_to_delivery_h` | number | Wall-clock hours from kickoff |

## `tasks[]`

| Field | Type | Level | Notes |
|---|---|---|---|
| `route` | string | MUST | Member of `routes-task` |
| `action` | string | MUST | C-006, plain language |
| `idempotency_key` | string | MUST | C-007, content-derived |
| `assignee` | string | SHOULD | |
| `due` | date | SHOULD | ISO 8601 |
| `blocking` | boolean | SHOULD | Blocks delivery finalization |

## `promote`

| Field | Type | Level | Notes |
|---|---|---|---|
| `route` | string | MUST | Member of `routes-promotion` |
| `requires_approval` | boolean | MUST be `true` | C-008 |
| `candidates[]` | list | MUST | |

Per candidate:

| Field | Type | Level | Notes |
|---|---|---|---|
| `working_name` | string | MUST | C-013, dedupe join key |
| `to_ladder` | enum | MUST | C-014 |
| `from_ladder` | enum | SHOULD | C-014 |
| `cluster` | string | SHOULD | BHIL cluster |
| `abstract` | string | SHOULD | 2–4 sentences, what the pattern claims |
| `evidence[]` | list | SHOULD | Engagement codes, C-015 |
| `reuse_count` | integer | SHOULD | Promotion fires at >= 3 |
| `confidence` | 0–1 | SHOULD | C-016, self-assessed |
| `proposed_owner` | string | MAY | |

## `signal`

| Field | Type | Level | Notes |
|---|---|---|---|
| `route` | string | MUST | Member of `routes-signal` |
| `emit[]` | list | MUST | |
| `emit[].subject` | string | MUST | Entity observed |
| `emit[].observation` | string | MUST | What was seen |
| `emit[].kind` | string | SHOULD | `expansion`, `contraction`, `hiring`, `filing` |
| `emit[].confidence` | 0–1 | SHOULD | |
| `emit[].monitor_until` | date | SHOULD | Expiry; prevents watchlist rot |

## Front matter — the grant

| Field | Type | Level | Notes |
|---|---|---|---|
| `name` | string | MUST | Top-level, `[a-z0-9-]+` |
| `description` | string | MUST | Top-level; **this is the trigger surface** |
| `allowed-tools` | list | SHOULD | Top-level |
| `license` | string | MAY | Top-level |
| `compatibility` | any | MAY | Top-level |
| `metadata` | mapping | SHOULD | Top-level; scalar values only, C-022 |

Under `metadata` — all values are quoted strings:

| Key | Level | Notes |
|---|---|---|
| `umr` | SHOULD | Registry join key |
| `framework` | SHOULD | BHIL framework |
| `cluster` | SHOULD | Domain cluster |
| `ladder` | SHOULD | Mirrored from the last Type A colophon |
| `hitl-score` | SHOULD | `1`–`5`; 4 and 5 force approval, C-009 |
| `disclosure-tier` | SHOULD | Default profile for outputs |
| `regulatory` | MAY | Regulatory sensitivity |
| `routes-deliverable` | SHOULD | csv, C-023 |
| `routes-kpi` | SHOULD | csv |
| `routes-task` | SHOULD | csv |
| `routes-promotion` | SHOULD | csv |
| `routes-signal` | SHOULD | csv |
| `chains-to` | MAY | csv of skills this one hands off to |

## Related reading

- [Conformance](conformance.md) — the rules these fields must satisfy
- [Routed Block Schemas](../spec/05-block-schemas.md) — worked examples
- [Glossary](glossary.md) — terms used above
