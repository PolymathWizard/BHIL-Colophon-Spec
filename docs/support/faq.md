---
title: "FAQ"
description: "Common questions about the colophon specification, answered directly."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [faq, support]
---

# Frequently Asked Questions

## Concepts

### What is a colophon?

An append-only trailing metadata block for `SKILL.md` files and the artifacts
they produce. It handles routing of deliverables, KPIs, tasks, and promotion
candidates. Front matter is a promise; the colophon is a receipt.

→ *See also: [Rationale](../spec/01-rationale.md)*

### Why not just put this in front matter?

Two reasons. Front matter is written *before* the run, so it cannot record what
the run observed. And it is loaded into context in every session whether or not
the skill fires, so every field is a tax paid on conversations that never invoke
the skill.

→ *See also: [Tokenomics](../spec/02-tokenomics.md)*

### What problem does this actually solve?

Frameworks and ideas dying before productization. The abstraction step — turning
a one-off engagement into a named, reusable asset — is manual, unscheduled, and
loses every fight against billable work. Extraction-on-delivery makes it a
byproduct of delivery instead of a separate task nobody schedules.

→ *See also: [Rationale](../spec/01-rationale.md)*

### What is the difference between a skill colophon and a run colophon?

A skill colophon (Type A) attaches to `SKILL.md` and records facts about the
capability — version, ladder position, eval scores. It accrues over months. A
run colophon (Type B) attaches to an artifact and records one execution —
deliverables, KPIs, tasks, promotion candidates. It is written once, at delivery.

→ *See also: [Two Document Types](../spec/03-document-types.md)*

### Is this a workflow engine?

No. The colophon proposes; a router under human authorization disposes. It
contains no logic, triggers nothing on its own, and cannot name a destination
its skill was not granted.

→ *See also: [The Capability Model](../spec/04-capability-model.md)*

## Security

### Doesn't routed end matter violate the inertness rule?

It would, without the capability split. Front matter declares the routing table;
end matter selects from it. **End matter can never invent a destination.** A
router encountering an ungranted route must refuse and quarantine.

→ *See also: [The Capability Model](../spec/04-capability-model.md)*

### What if a skill emits a route it wasn't granted?

The router quarantines it. Quarantine rather than silent drop, because a refused
dispatch is worth investigating: either the grant is too narrow for the skill's
real job, or something is proposing destinations it should not.

### Can a compromised run exfiltrate data?

Only to destinations the skill was already granted. The capability model
constrains *where*, not *what* — so grants should be as narrow as the skill's
actual job requires, and a growing grant list deserves review.

→ *See also: [Authoring Front Matter](../guides/authoring-front-matter.md)*

### Can a skill lower its own supervision level?

No. A front-matter `hitl-score` of 4 or 5 forces `requires_approval: true` on
every routed block regardless of what the run proposes. An unreadable score
fails closed.

→ *See also: [HITL](../spec/08-hitl.md)*

### Does the chain prove who wrote a block?

No. It proves self-consistency — that the bytes have not changed since sealing.
Anyone holding the file can recompute every digest over altered content and
produce a valid chain. Detecting that needs an external anchor, which is out of
scope for v0.2.

→ *See also: [ADR-0004](../decisions/adr-0004-hash-chain-append-only.md)*

## Using it

### Where do I start?

Instrument one skill with `routes-kpi` and `routes-promotion`. Emit blocks. Do
not build a router. Read the output by hand for two weeks first.

→ *See also: [Quickstart](../guides/quickstart.md)*

### Why can't I build the router immediately?

Because you do not yet know whether the promotion candidates are real IP or
noise. Automating on top of a noisy signal produces a Master Table nobody trusts,
which is worse than no Master Table.

→ *See also: [Migration Path](../guides/migration-path.md)*

### How do I compute the content hash?

Over the artifact body — everything before the `...` delimiter, including the
blank separator line that precedes it. `colophon seal <file> -v` prints it.

→ *See also: [The Chain](../spec/07-chain.md)*

### My hashes are off by one byte. Why?

The blank separator line before `...` belongs to the sealed region. This is the
single most common implementation bug.

→ *See also: [Troubleshooting](troubleshooting.md)*

### Do I have to use the hash chain?

No. `prior` is SHOULD, not MUST (C-010). An unchained colophon still routes,
still carries KPIs, and still feeds the ladder — it just is not tamper-evident.
Enable chaining last, once your field set has stopped moving.

### How do I handle Word and Excel deliverables?

Sidecar pattern: `<full-filename>.colophon.md` beside the artifact, plus a
six-character hash in the branded footer, plus OOXML custom properties.

→ *See also: [Binary Sidecars](../spec/06-binary-sidecars.md)*

### Will clients see the YAML at the bottom of their brief?

Only if you use the visible profile. For client-facing deliverables use the
HTML-comment profile (`<!--colophon … -->`), which renders as nothing everywhere
today. Select by `disclosure-tier`.

→ *See also: [Failure Modes](../spec/09-failure-modes.md)*

## Productization

### Why three sightings before promotion?

A pattern seen once is noise. Seen three times across unrelated engagements, it
is a framework trying to be born. "Unrelated" matters — three sightings within
one client is one sighting with extra steps.

→ *See also: [The CORTEX Ladder](../reference/ladder-levels.md)*

### What if the same pattern gets three different names?

Then `reuse_count` stays at 1 for each and the threshold never fires. This is a
known unresolved gap. Until it is fixed, the weekly promotion review catches it
by hand.

→ *See also: [ADR-0005, Question 2](../decisions/adr-0005-open-questions-deferred.md)*

### Which KPI actually matters?

`promotion_candidates`. Every other metric tells you how the run went. That one
tells you whether the practice is compounding or just spinning.

→ *See also: [Routed Block Schemas](../spec/05-block-schemas.md)*

### Why is `idempotency_key` mandatory?

Agent runs get repeated. Without a stable, content-derived dedupe key, a re-run
floods the HITL queue — and a queue that cries wolf stops being read, which
costs more than the automation saved.

## Tooling

### Why doesn't Dataview see my colophons?

Dataview reads front matter only. You need the extraction step, projecting the
colophon into a sidecar's front matter. It fails **silently** if skipped.

→ *See also: [Obsidian and Dataview](../guides/obsidian-dataview.md)*

### Is there a JSON Schema?

Yes, two: `schema/colophon.schema.json` and
`schema/frontmatter-grants.schema.json`. They cover shape. Context-dependent
rules — grant membership, digest correctness, key uniqueness — live in
[Conformance](../reference/conformance.md) and are enforced by the
validator. Run both.

### What happens if I concatenate two artifacts?

The first colophon is stranded mid-file where a reverse scan will not find it.
There is no syntactic fix; merge tooling must be colophon-aware. Treat
concatenation of colophoned artifacts as a manual operation.

→ *See also: [Failure Modes](../spec/09-failure-modes.md)*

### Is v0.2 stable?

No. It is a draft for discussion — nothing is frozen. The conformance IDs are
stable, but fields may change. That is precisely why the migration path puts
chaining last.
