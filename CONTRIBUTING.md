# Contributing

Corrections are the most valuable contribution to a specification repository. A
wrong requirement is worse than a missing one, because someone will implement it.

## Ways to contribute

| You want to | Do this |
|---|---|
| Report an error | [Correction form](https://github.com/PolymathWizard/BHIL-Colophon-Spec/issues/new?template=correction.yml) |
| Ask a question the docs should have answered | [Question form](https://github.com/PolymathWizard/BHIL-Colophon-Spec/issues/new?template=question.yml) |
| Suggest missing content | [Suggestion form](https://github.com/PolymathWizard/BHIL-Colophon-Spec/issues/new?template=suggestion.yml) |
| Propose a field or requirement change | [Schema change RFC](https://github.com/PolymathWizard/BHIL-Colophon-Spec/issues/new?template=schema-change.yml) |
| Discuss the design openly | [Discussions](https://github.com/PolymathWizard/BHIL-Colophon-Spec/discussions) |

Use Discussions for open-ended conversation. Use an Issue when something is
wrong, missing, or unclear — those are trackable defects.

## Editing without a local setup

Every page has an edit pencil on the [published site](https://polymathwizard.github.io/BHIL-Colophon-Spec/),
which opens GitHub's web editor. For a typo or a wording fix, that is the whole
workflow: edit, describe the change, propose it. You do not need Git installed
and you do not need to understand branches.

## Local setup

```bash
git clone https://github.com/PolymathWizard/BHIL-Colophon-Spec.git
cd BHIL-Colophon-Spec
make install
make test
```

Before opening a pull request:

```bash
make test                        # 47 conformance tests
make validate                    # examples must seal and pass
make lint                        # ruff + markdownlint
python3 tools/check_links.py     # internal links and frontmatter
mkdocs build --strict            # docs must build clean
```

## Content standards

**Frontmatter.** Every page under `docs/` carries `title`,
`description`, `date`, `tags`, and where useful `related`. The link checker
enforces the first three.

**Depth.** Content files run roughly 100–300 lines. Shorter usually means the
page should be folded into a neighbor; longer usually means it should split.

**Cross-references.** Every page ends with a "Related reading" section. Links are
relative and must resolve both on GitHub and on the published site. `README.md`,
`CONTRIBUTING.md`, and `CHANGELOG.md` live at the repo root and are surfaced on
the site by inclusion, so any link *inside* those three must be an absolute URL —
a relative path cannot resolve correctly in both contexts.

**Transformation, not restatement.** Content traces back to the source
specification but is written for its target reader. Spec pages assume someone
implementing this. Guides assume someone adopting it. Support content assumes
someone with a problem right now.

**Honest limits.** Where something does not work, say so. Two failure modes in
this spec have no clean fix, and the pages say that rather than implying a
workaround exists.

## Changing a field or a requirement

Format decisions must propagate from one source through all consumers
**simultaneously**. A change that lands in the schema but not the validator, or
in the docs but not the examples, leaves the repository internally inconsistent
in a way that CI may not catch.

When touching a field or conformance requirement, update all of:

- `schema/colophon.schema.json` or `schema/frontmatter-grants.schema.json`
- `src/bhil_colophon/validator.py`
- `docs/reference/conformance.md` — both the requirement text and the summary table
- `docs/reference/field-reference.md`
- `examples/` — regenerate with `python3 tools/build_examples.py`
- `tests/` — cover the new or changed behavior
- `CHANGELOG.md`

**Requirement IDs are stable.** A retired requirement keeps its number and is
marked *withdrawn* in the "Withdrawn requirements" section. Reusing an ID breaks
every implementation that pinned against it.

## Regenerating examples

The examples carry live SHA-256 chains. After editing any example body:

```bash
python3 tools/build_examples.py
make validate
```

CI fails if `examples/` is stale relative to the generator, so commit the
regenerated files.

## Negative fixtures

`examples/invalid/` must **fail** validation, with specific rule IDs:

| Fixture | Must report |
|---|---|
| `ungranted-route.md` | C-005 |
| `broken-chain.md` | C-011, C-012 |

A validator that stops catching its own negative fixtures has regressed silently.
CI asserts these failures explicitly.

## Commit messages

Conventional commits, scoped to the area touched:

```
colophon: add withdrawal procedure for retired requirement IDs
docs: clarify separator-line inclusion in the sealed region
schema: allow additional keys under kpi.observed
```

## Client material

`engagements/` is gitignored except for a tracked `.gitkeep`. Client artifacts
never enter this repository. When filing an issue, redact engagement codes and
client names — the validator output is usually sufficient without them.

## Review

Barry Hurd reviews all changes. Corrections with evidence are merged quickly.
Schema changes need the propagation checklist complete and, where the change is
motivated by operating experience, some description of that experience — the
spec is meant to be shaped by use rather than by argument.

---

*Barry Hurd Intelligence Lab — Human-Directed. AI-Enabled. Commercially Tested.*
