# BHIL Colophon Specification

**An append-only trailing metadata block for `SKILL.md` files and the artifacts they produce.**
*Front matter is a promise. End matter is a receipt.*

[![Quality gate](https://github.com/PolymathWizard/BHIL-Colophon-Spec/actions/workflows/quality-gate.yml/badge.svg)](https://github.com/PolymathWizard/BHIL-Colophon-Spec/actions/workflows/quality-gate.yml)
[![Spec version](https://img.shields.io/badge/spec-v0.2%20draft-blue)](CHANGELOG.md)
[![Code MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![Content CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-green)](LICENSE-CONTENT)

---

## What this is

Frameworks and ideas die before productization. The abstraction step — turning a
one-off client engagement into a named, reusable, sellable asset — is manual,
unscheduled, and loses every fight against billable work.

Front matter cannot fix this, because front matter is written *before* the
engagement runs. At that moment you do not yet know what pattern you found, what
it cost, or whether it is worth promoting.

The colophon is written *after*. Every skill run deposits, at the bottom of its
own output, the structured residue of what it just learned: KPIs, follow-up
tasks, and promotion candidates routed straight into the Framework Master Table.
**Productization stops being a separate task and becomes a byproduct of
delivery.**

This repository contains the specification, a working reference implementation,
JSON Schemas, conformance requirements, and validated examples.

## Key ideas

| | |
|---|---|
| **Extraction on delivery** | Every run deposits promotion candidates with evidence attached. Nobody has to remember. → [Rationale](docs/spec/01-rationale.md) |
| **The allocation rule** | Front matter carries only what decides whether to trigger. It is charged on *every* conversation; end matter is free until read. → [Tokenomics](docs/spec/02-tokenomics.md) |
| **The capability split** | Front matter declares the routing table; end matter selects from it. **End matter can never invent a destination.** → [Capability Model](docs/spec/04-capability-model.md) |
| **The reuse threshold** | A pattern seen once is noise. Seen three times across unrelated engagements, it is a framework trying to be born. → [The CORTEX Ladder](docs/reference/ladder-levels.md) |
| **Append-only chaining** | Editing the body invalidates everything. Appending invalidates nothing. → [The Chain](docs/spec/07-chain.md) |

## Start here

| If you want to... | Go to |
|---|---|
| Understand why this exists | [Rationale](docs/spec/01-rationale.md) |
| Try it on one skill today | [Quickstart](docs/guides/quickstart.md) |
| Roll it out across a practice | [Migration Path](docs/guides/migration-path.md) |
| Know exactly what is required | [Conformance](docs/reference/conformance.md) |
| Look up a field | [Field Reference](docs/reference/field-reference.md) |
| Understand a design decision | [Decision Records](docs/decisions/adr-0001-end-matter-over-front-matter.md) |
| Fix something that is broken | [Troubleshooting](docs/support/troubleshooting.md) |
| Ask a question | [FAQ](docs/support/faq.md) |

## What a colophon looks like

```markdown
Body of the delivered brief.

...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
skill:
  name: bhil-locus-brief
  sha256: 4f2a1c88…c19d
  ladder: L3-skill
engagement:
  client: acme-holdings
  code: ACME-2026-Q3

...
prior: 5084f7…3a9f
promote:
  route: framework-master-table
  requires_approval: true
  candidates:
    - working_name: "Signal Decay Curve"
      from_ladder: L0-raw
      to_ladder: L1-pattern
      evidence: [ACME-2026-Q3, RUBICON-2026-Q1, GEEKWIRE-2025-Q4]
      reuse_count: 3
      confidence: 0.72
```

Every `route:` must be a member of the corresponding `routes-*` grant in the
producing skill's front matter. A router encountering an ungranted route refuses
the dispatch and quarantines the block.

## Try it

```bash
git clone https://github.com/PolymathWizard/BHIL-Colophon-Spec.git
cd BHIL-Colophon-Spec
make install
make test        # 47 conformance tests
make validate    # all three example artifacts seal and pass
make route       # dry-run the reference router
```

```
PASS  examples/run-colophon-locus-brief.md  (0 error(s), 0 warning(s))
PASS  examples/skill-colophon-bhil-docx.md  (0 error(s), 0 warning(s))
PASS  examples/binary-sidecar.docx.colophon.md  (0 error(s), 0 warning(s))
```

The examples carry live SHA-256 chains, not illustrative placeholders. The two
fixtures in `examples/invalid/` are asserted in CI to **fail** with specific
rule IDs.

## Repository structure

```
BHIL-Colophon-Spec/
├── docs/
│   ├── spec/           # The specification, nine pages
│   ├── guides/         # Quickstart, migration, authoring, Dataview, promotion review
│   ├── reference/      # Conformance, field reference, ladder, glossary, schema
│   ├── decisions/      # Five ADRs, including deferred open questions
│   └── support/        # FAQ, troubleshooting, three task-oriented articles
├── schema/             # JSON Schema for colophon blocks and front-matter grants
├── examples/           # Validated artifacts with live hashes; invalid/ must fail
├── src/bhil_colophon/  # Reference parser, chain, validator, router, CLI
├── tests/              # 47 conformance tests
├── tools/              # Example generator, link checker
└── engagements/        # Gitignored — client artifacts never leave the machine
```

## The CLI

```
colophon validate <artifact> --grants <SKILL.md>   # conformance requirements
colophon route    <artifact> --grants <SKILL.md>   # dispatch decisions
colophon seal     <artifact>                       # prior digest for the next block
colophon extract  <artifact>                       # flat frontmatter for Dataview
colophon stamp    <artifact>                       # branded footer for a binary
```

## Contents

**Specification** — [Rationale](docs/spec/01-rationale.md) ·
[Tokenomics](docs/spec/02-tokenomics.md) ·
[Two Document Types](docs/spec/03-document-types.md) ·
[Capability Model](docs/spec/04-capability-model.md) ·
[Block Schemas](docs/spec/05-block-schemas.md) ·
[Binary Sidecars](docs/spec/06-binary-sidecars.md) ·
[The Chain](docs/spec/07-chain.md) ·
[HITL](docs/spec/08-hitl.md) ·
[Failure Modes](docs/spec/09-failure-modes.md)

**Guides** — [Quickstart](docs/guides/quickstart.md) ·
[Migration Path](docs/guides/migration-path.md) ·
[Authoring Front Matter](docs/guides/authoring-front-matter.md) ·
[Obsidian and Dataview](docs/guides/obsidian-dataview.md) ·
[Promotion Review](docs/guides/promotion-ladder.md)

**Reference** — [Conformance](docs/reference/conformance.md) ·
[Field Reference](docs/reference/field-reference.md) ·
[CORTEX Ladder](docs/reference/ladder-levels.md) ·
[Glossary](docs/reference/glossary.md) ·
[Schema](docs/reference/schema.md)

**Decisions** — [ADR-0001](docs/decisions/adr-0001-end-matter-over-front-matter.md) ·
[ADR-0002](docs/decisions/adr-0002-capability-split-routing.md) ·
[ADR-0003](docs/decisions/adr-0003-sidecar-for-binaries.md) ·
[ADR-0004](docs/decisions/adr-0004-hash-chain-append-only.md) ·
[ADR-0005](docs/decisions/adr-0005-open-questions-deferred.md)

**Support** — [FAQ](docs/support/faq.md) ·
[Troubleshooting](docs/support/troubleshooting.md) ·
[Instrument Your First Skill](docs/support/articles/instrument-your-first-skill.md) ·
[Validate a Colophon](docs/support/articles/validate-a-colophon.md) ·
[Read the Promotion Backlog](docs/support/articles/read-the-promotion-backlog.md)

## Status

**v0.2 — Draft. Nothing frozen.**

Conformance requirement IDs are stable: a retired requirement is marked
*withdrawn*, never reused. Fields may still change, which is exactly why
[the migration path](docs/guides/migration-path.md) puts chaining last — sealing
a schema you are still editing just means re-sealing.

Four design questions remain open and are recorded rather than papered over in
[ADR-0005](docs/decisions/adr-0005-open-questions-deferred.md), each with the
criteria that would settle it.

## Contributing

Corrections are the most valuable contribution to a spec repository — a wrong
requirement is worse than a missing one. See [CONTRIBUTING.md](CONTRIBUTING.md)
for the workflow, including the propagation checklist for schema changes.

## License

Dual licensed. Code, schemas, and tooling under [MIT](LICENSE). Documentation
and specification content under [CC BY 4.0](LICENSE-CONTENT).

---

*Barry Hurd Intelligence Lab*
**Human-Directed. AI-Enabled. Commercially Tested.**
