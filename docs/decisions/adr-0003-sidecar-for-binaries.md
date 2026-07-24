---
title: "ADR-0003 — Sidecar files for binary deliverables"
description: "Word, PowerPoint, and Excel cannot carry Markdown end matter. Bind provenance three ways instead."
date: 2026-07-24
status: Accepted
tags: [adr, sidecar, ooxml, binary]
---

# ADR-0003 — Sidecar files for binary deliverables

**Status:** Accepted · **Date:** 2026-07-24

## Context

BHIL ships `.docx`, `.pptx`, and `.xlsx`. None can carry Markdown end matter
inline. These are also the highest-value artifacts in the practice — the ones
clients actually receive — so excluding them from provenance would exclude the
cases that matter most.

## Decision

Adopt the sidecar pattern with three bindings.

1. **Sidecar file.** `<full-filename>.colophon.md` beside the artifact, carrying
   a Type B run colophon with a `subject:` block hashing the binary. The
   extension is included in the base name so `brief.docx` and `brief.pptx` do
   not collide.
2. **Footer stamp.** Six hex characters in the existing BHIL branded footer:
   `BHIL · Human-Directed. AI-Enabled. Commercially Tested. · RUN-20260724-0917 · 9b31f0`
3. **OOXML custom properties.** Mirror `run`, `sha256`, and `umr` into document
   properties.

## Consequences

**Positive.** Provenance degrades gracefully: sidecar plus binary gives
everything; binary with custom properties gives enough to find the sidecar;
binary with footer alone gives enough to match against a record. The footer
extends an existing convention rather than adding a new visual element.

**Negative.** Sidecars are separate files and get lost, which is why three
bindings exist rather than one. The footer creates a chicken-and-egg problem —
the stamp is part of the document it hashes — requiring fixed-width placeholder
stamping. Custom properties do not survive every PDF export path.

**Neutral.** Six hex characters is 24 bits: adequate against accident, useless
against intent. That is the correct strength for its job, which is human
eyeball-matching, not cryptographic assurance.

## Alternatives considered

**Embed in OOXML custom properties only.** Rejected: property size limits make
full colophons impractical, and the data becomes invisible to text tooling,
Git diffs, and review.

**Convert deliverables to Markdown.** Rejected: clients want Word documents.
Changing the deliverable format to suit the metadata format is the tail wagging
the dog.

**Central provenance registry keyed by filename.** Rejected for the same reason
as ADR-0001: provenance stops traveling with the artifact, and the registry
becomes a synchronization burden.

## References

- [Binary Sidecars](../spec/06-binary-sidecars.md)
- [Two Document Types](../spec/03-document-types.md)
