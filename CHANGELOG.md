# Changelog

All notable changes to the BHIL Colophon specification and its reference
implementation. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

Conformance requirement IDs are stable. A retired requirement keeps its number
and is marked **withdrawn**; IDs are never reused.

## [Unreleased]

Nothing yet.

## [0.2.0] — 2026-07-24

First published version. Supersedes the unpublished v0.1 draft.

### Added

- **Routed end matter.** Five payload kinds — `deliverables`, `kpi`, `tasks`,
  `promote`, `signal` — each governed by a matching `routes-*` front-matter
  grant.
- **The capability model.** Front matter declares the routing table; end matter
  selects from it. End matter can never invent a destination. Resolves the
  inertness objection carried over from v0.1.
- **Promotion candidates and the CORTEX ladder feed.** `reuse_count >= 3` across
  unrelated engagements auto-surfaces a candidate for naming.
- **Two document types.** Type A skill colophons and Type B run colophons, linked
  by `skill.sha256` for full lineage.
- **Binary sidecar pattern.** `<full-filename>.colophon.md`, a six-character
  footer stamp, and OOXML custom properties.
- **HITL supervision floor.** `hitl-score` of 4 or 5 forces `requires_approval`
  on every block. A skill cannot lower its own supervision level.
- **Conformance requirements C-001 through C-023**, each enforced by the
  reference validator and covered by tests.
- **Reference implementation** — parser (both serialization profiles), chain
  verifier, validator, router, and a five-subcommand CLI.
- **JSON Schemas** for colophon blocks and front-matter grants.
- **Validated examples** with live SHA-256 chains, plus negative fixtures that
  must fail.

### Changed from v0.1

- The inertness rule is now enforced *mechanically* by the capability split,
  rather than stated as policy.
- The chain section is condensed; the separator-line inclusion rule is stated
  explicitly, since omitting it was the most common implementation error.
- UMR allocation is stated as a rule rather than a table of preferences: four of
  ten sections are structurally post-hoc.

### Known limitations

- **Concatenation** strands the first colophon mid-file. No syntactic fix; merge
  tooling must be colophon-aware.
- **Dataview blindness.** End matter is invisible to Dataview and the extraction
  step fails *silently* if skipped.
- **Cross-engagement dedupe.** The same pattern under three different working
  names never reaches the reuse threshold. Currently caught only by hand-review.
- **The chain proves self-consistency, not authorship.** Detecting wholesale
  re-sealing requires an external anchor, deliberately out of scope.

### Open questions

Four questions are deferred with explicit settling criteria in
[ADR-0005](https://polymathwizard.github.io/BHIL-Colophon-Spec/decisions/adr-0005-open-questions-deferred/): whether `promote`
belongs in a separate stream, cross-engagement dedupe, client visibility
profiles, and whether `ladder` belongs in front matter at all.

[Unreleased]: https://github.com/PolymathWizard/BHIL-Colophon-Spec/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/PolymathWizard/BHIL-Colophon-Spec/releases/tag/v0.2.0
