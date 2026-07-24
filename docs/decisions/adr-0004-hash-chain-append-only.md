---
title: "ADR-0004 — Append-only hash chain with LF canonicalization"
description: "Tamper-evidence without a registry, at the cost of CRLF fragility."
date: 2026-07-24
status: Accepted
tags: [adr, chain, sha256, canonicalization]
---

# ADR-0004 — Append-only hash chain with LF canonicalization

**Status:** Accepted · **Date:** 2026-07-24

## Context

Two BHIL needs push toward tamper-evidence.

**Client deliverables** benefit from a record of who reviewed what and when that
a client can verify independently.

**Skill files** need an audit trail showing eval scores were not retroactively
improved. That is the difference between a maturity ladder and a wish list — and
the temptation to quietly refresh a stale number is not resisted by good
intentions, only by the edit being detectable.

Maintaining a separate signature registry was rejected in ADR-0001 for the same
reason a metadata registry was: it stops traveling with the artifact.

## Decision

Chain the blocks. Block 0's `content.sha256` covers bytes `[0, R)`, the artifact
body. Block *n* carries `prior:` = SHA-256 of `[0, S_n)`, where `S_n` is that
block's own delimiter offset. The blank separator line preceding a delimiter
falls inside the sealed region.

Canonicalize on LF (`canon: lf`), pinned by `.gitattributes` and
`.editorconfig`.

Compact long-lived Type A colophons by replacing blocks `1..k` with an
`event: compact` block carrying the hash of what it replaced.

## Consequences

**Positive.** Editing the body invalidates everything; editing block *k*
invalidates *k+1..n*, giving localized blame; appending invalidates nothing,
which preserves O(1) writes at delivery. No registry to maintain. Verification
requires only the file and a SHA-256 implementation.

**Negative.** CRLF conversion and trailing-whitespace stripping break every
seal, producing false tamper signals that — if they occur routinely — teach
everyone to ignore tamper signals. Concurrent appends by two agents merge
cleanly in Git but produce a broken chain, since each sealed against a state
that no longer exists. Concatenating two colophoned artifacts strands the first
region mid-file with no syntactic fix.

**Neutral.** The chain proves *self-consistency*, not authorship. Anyone holding
the file can recompute every digest and produce a valid chain over altered
content. Detecting that requires an external anchor — a signature or a witnessed
commit — which is deliberately out of scope for v0.2.

## Alternatives considered

**Per-block signatures.** Deferred. Stronger, but requires key management, and
the practical threat here is careless or convenient editing rather than forgery.

**Hash only the body, not the chain.** Rejected: leaves appended blocks mutable,
which defeats the skill-file audit trail that motivated this.

**Merkle tree over blocks.** Rejected as over-engineered for sequences of five
to twenty blocks. A linear chain has the same properties at this scale with a
tenth of the explanation.

## References

- [The Chain](../spec/07-chain.md)
- [Failure Modes](../spec/09-failure-modes.md)
