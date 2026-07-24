---
title: "ADR-0002 — Front matter grants, end matter selects"
description: "Resolving the inertness objection with a capability split rather than a policy."
date: 2026-07-24
status: Accepted
tags: [adr, security, routing, capability]
---

# ADR-0002 — Front matter grants, end matter selects

**Status:** Accepted · **Date:** 2026-07-24

## Context

Moving routed payloads into end matter appears to violate the inertness rule
from v0.1: **end matter must never direct processing.**

The objection is serious. A block at the bottom of a generated document that
names a destination is a document directing a system. If the artifact is
model-generated and the model is influenced by its inputs, anything the artifact
can command is something an upstream attacker can command.

Making the block inert by fiat — "routers should be careful" — is a policy, and
policies are not enforcement.

## Decision

Split the capability:

> **Front matter declares the routing table. End matter selects from it.
> End matter can never invent a destination.**

Concretely:

- Front matter carries `routes-deliverable`, `routes-kpi`, `routes-task`,
  `routes-promotion`, `routes-signal` as comma-delimited grants.
- Every `route:` in end matter MUST be a member of the corresponding grant
  (C-005).
- A router encountering an ungranted route MUST quarantine, not drop silently.
- An absent grant authorizes nothing.
- `hitl-score` of 4 or 5 forces `requires_approval: true` regardless of what the
  run proposes (C-009). A skill cannot lower its own supervision level.

The colophon proposes; a router under human authorization disposes.

## Consequences

**Positive.** The grant is issued out of band by an authority the untrusted
party cannot reach — standard capability logic. Failure is closed by default.
The rule coincides exactly with the stated BHIL trust posture, *supervised
automation, I approve*, which means the control matches how the practitioner
already wants to work and is therefore unlikely to be worked around.

**Negative.** The model constrains *where*, not *what*. A run that routes
sensitive content to a legitimately granted destination will be dispatched.
Grants are a security surface requiring review as they grow. Every new
destination requires a front-matter edit, which produces top-of-file diffs.

**Neutral.** Quarantine volume is a useful signal — persistent quarantines mean
either a grant is too narrow or something is proposing what it should not.

## Alternatives considered

**Free-form routing.** Rejected: end matter directing processing is exactly the
inertness violation, with no mitigation.

**Router-side allowlist only, no front-matter grants.** Rejected: separates the
grant from the skill it constrains, so the authorization is invisible at the
point where someone reads what the skill does.

**Signed colophons.** Considered, deferred. Signing proves who wrote a block but
not that the block should be honored — an attacker who compromises the producing
run gets a validly signed malicious block. Capability constraint is the load
bearing control; signatures would be additive.

## References

- [The Capability Model](../spec/04-capability-model.md)
- [HITL and Supervised Automation](../spec/08-hitl.md)
- [Conformance](../reference/conformance.md) — C-004, C-005, C-008, C-009
