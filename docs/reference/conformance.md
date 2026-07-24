---
title: "Conformance Requirements"
description: "Numbered, testable requirements C-001 through C-023. Stable IDs; retired rules are withdrawn, never reused."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [conformance, requirements, validation]
related: ["field-reference.md", "../spec/04-capability-model.md"]
---

# Conformance Requirements

Every requirement here is enforced by `bhil_colophon.validator` and covered by a
test. IDs are stable across versions: a retired requirement keeps its number and
is marked **withdrawn** rather than being reused.

Requirement levels follow RFC 2119: **MUST**, **MUST NOT**, **SHOULD**,
**SHOULD NOT**, **MAY**.

## Summary

| ID | Level | Requirement | Severity |
|---|---|---|---|
| C-001 | MUST | A colophon region is present at EOF | error |
| C-002 | MUST | Block 0 declares `colophon:` version | error |
| C-003 | MUST | Block 0 carries `run:` or `skill:` | error |
| C-004 | MUST | Every routed item declares `route:` | error |
| C-005 | MUST | Every `route:` is a member of its grant | error |
| C-006 | MUST | Every task declares `action:` | error |
| C-007 | MUST | Every task carries a unique `idempotency_key` | error |
| C-008 | MUST | `promote` blocks set `requires_approval: true` | error |
| C-009 | MUST | `hitl-score` >= 4 forces approval on every block | error |
| C-010 | SHOULD | Appended blocks carry `prior:` | warning |
| C-011 | MUST | Recorded digests match computed digests | error |
| C-012 | MUST | `content.bytes` matches the measured body | error |
| C-013 | MUST | Every promotion candidate has `working_name` | error |
| C-014 | MUST | Ladder values are CORTEX levels | error |
| C-015 | SHOULD | `evidence` entries >= `reuse_count` | warning |
| C-016 | MUST | `confidence` lies in [0.0, 1.0] | error |
| C-017 | MUST | Every deliverable declares `path:` | error |
| C-018 | MUST | Every deliverable declares `sha256:` | error |
| C-019 | SHOULD | `disclosure` is a known tier | warning |
| C-020 | SHOULD | `hitl-score` parses as an integer | warning |
| C-021 | MUST | Front matter uses only spec-allowed top-level keys | error |
| C-022 | MUST | `metadata:` values are scalars | error |
| C-023 | SHOULD | Front matter declares at least one `routes-*` grant | warning |

## Structure

### C-001 — Region present

A conforming artifact **MUST** carry a colophon region at EOF, opened by a line
containing exactly `...`.

An artifact with no region is not malformed; it is uninstrumented. The validator
reports C-001 only when a colophon was expected.

### C-002 — Version declared

Block 0 **MUST** declare `colophon:` with the spec version it was written
against. A version the validator does not implement produces a warning, not an
error — forward compatibility matters more than strictness here.

### C-003 — Identity present

Block 0 **MUST** carry `run:` (Type B) or `skill:` (Type A). A colophon that
identifies neither an execution nor a capability describes nothing.

## Routing

### C-004 — Route declared

Every item under `deliverables`, `kpi`, `tasks`, `promote`, or `signal`
**MUST** declare a `route:`. An item with no destination cannot be dispatched
and cannot be meaningfully quarantined either.

### C-005 — Route granted

Every `route:` **MUST** be a member of the corresponding `routes-*` grant in the
producing skill's front matter:

| Payload | Grant key |
|---|---|
| `deliverables` | `routes-deliverable` |
| `kpi` | `routes-kpi` |
| `tasks` | `routes-task` |
| `promote` | `routes-promotion` |
| `signal` | `routes-signal` |

A router encountering an ungranted route **MUST** refuse the dispatch and
quarantine the item. **End matter can never invent a destination.**

When grants are unavailable, the validator downgrades C-005 to a warning: an
unknown grant and a violated grant are different conditions and should not
report identically.

## Payload rules

### C-006 — Task action

Every task **MUST** declare `action:` in plain language. A queue entry a human
cannot act on without opening another system is not a queue entry.

### C-007 — Idempotency key

Every task **MUST** carry an `idempotency_key`, unique within the colophon,
derived from `sha256(engagement + action_kind + subject)`.

**Not optional.** Agent runs get repeated; without a stable dedupe key a re-run
floods the HITL queue and the queue stops being trusted. Keys derived from run
IDs or timestamps do not satisfy this requirement, since they vary per run and
therefore deduplicate nothing.

### C-008 — Promotion approval

`promote` blocks **MUST** set `requires_approval: true`. The ladder is
human-gated regardless of `hitl-score`.

### C-013 — Candidate name

Every promotion candidate **MUST** carry `working_name`. It is the join key for
cross-engagement dedupe; see
[Open Question 2](../decisions/adr-0005-open-questions-deferred.md).

### C-014 — Ladder levels

`ladder`, `from_ladder`, and `to_ladder` **MUST** be one of:

```
L0-raw · L1-pattern · L2-named-framework · L3-skill · L4-sku
```

### C-015 — Evidence supports reuse

A candidate **SHOULD** list at least `reuse_count` entries under `evidence`. An
unevidenced reuse count is an unfalsifiable claim about a pattern's generality.

### C-016 — Confidence range

`confidence` **MUST** lie in `[0.0, 1.0]`.

### C-017, C-018 — Deliverable identity

Every deliverable **MUST** declare `path:` and `sha256:`. A deliverable without
a digest is a filename, and a filename proves nothing about delivered bytes.

### C-019 — Disclosure tier

`disclosure` **SHOULD** be one of `public`, `client-shareable`,
`client-confidential`, `internal-only`.

## Chain

### C-010 — Prior seal present

Every block after the first **SHOULD** carry `prior:`. Warning rather than
error, because an unchained colophon is still useful — it just is not
tamper-evident.

### C-011 — Digests match

Recorded digests **MUST** match digests computed over the bytes they claim to
cover:

- Block 0's `content.sha256` covers `[0, R)`, the artifact body.
- Block *n*'s `prior` covers `[0, S_n)`, where `S_n` is that block's own
  delimiter offset.

The blank separator line preceding a delimiter falls **inside** the sealed
region. Digests may be elided as `abc123…def0`; head and tail must both align.

### C-012 — Body length matches

Where `content.bytes` is present it **MUST** equal the measured body length. EOF
closes the region, so a truncated file otherwise looks valid.

## Supervision

### C-009 — Supervision floor

Where front matter declares `hitl-score` of 4 or 5, every routed item **MUST**
carry `requires_approval: true`. A skill cannot lower its own supervision level.

### C-020 — Score parses

`hitl-score` **SHOULD** parse as an integer in `[1, 5]`. A malformed score fails
**closed** in the reference router: an unreadable supervision control is treated
as the strictest one.

## Front matter

### C-021 — Allowed top-level keys

Front matter **MUST** use only the six spec-allowed top-level keys: `name`,
`description`, `license`, `compatibility`, `allowed-tools`, `metadata`.
Everything else nests under `metadata`.

### C-022 — Scalar metadata

Every value under `metadata:` **MUST** be a scalar. Nested mappings and lists
are rejected because Obsidian cannot round-trip them. Use quoted,
comma-delimited strings.

### C-023 — Grants declared

Front matter **SHOULD** declare at least one `routes-*` grant. A skill with no
grants will have every routed block quarantined — which is correct behavior, and
almost certainly not what the author intended.

## Running the checks

```bash
colophon validate examples/run-colophon-locus-brief.md \
  --grants examples/frontmatter-grant.yml
```

```
PASS  examples/run-colophon-locus-brief.md  (0 error(s), 0 warning(s))
```

Exit code is `0` when no errors are present, `1` otherwise. Warnings do not fail
the build; wire them into review rather than CI gates.

## Withdrawn requirements

None. This section exists so that the first withdrawal has somewhere to go.
