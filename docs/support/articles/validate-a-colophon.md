---
title: "Validate a Colophon"
description: "Check an artifact against the conformance requirements, in CI or by hand."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [how-to, validation, ci]
---

# Validate a Colophon

**Goal:** confirm an artifact is well-formed, correctly sealed, and within its
grant.

## The one command

```bash
colophon validate outputs/brief.md --grants skills/bhil-locus-brief/SKILL.md
```

```
PASS  outputs/brief.md  (0 error(s), 0 warning(s))
```

Exit code `0` on pass, `1` when any error is present. Warnings do not fail.

## What gets checked

Three layers, in order:

| Layer | Checks | Requirements |
|---|---|---|
| Structure | Region present, version declared, identity present | C-001–C-003 |
| Chain | Digests match, body length matches | C-011, C-012 |
| Authorization | Routes within grant, payload rules, supervision floor | C-004–C-009, C-013–C-020 |

Front matter is checked too when `--grants` is supplied: illegal top-level keys
(C-021), nested metadata (C-022), missing grants (C-023).

## Reading the output

```
FAIL  outputs/brief.md  (2 error(s), 1 warning(s))
  ERROR   C-005 [block 1 / deliverables]: route `public-website` is not a member of routes-deliverable = ['client-portal', 'engagement-archive']
  ERROR   C-007 [block 3 / tasks]: task carries no `idempotency_key:`; re-runs will flood the HITL queue
  WARNING C-015 [block 4 / promote[0]]: reuse_count is 3 but only 1 evidence entries are attached
```

Each finding names the requirement ID, the location, and what to do. Look up any
ID in [Conformance](../../reference/conformance.md).

## Without a grant file

```bash
colophon validate outputs/brief.md
```

Structure and chain still verify. Route authorization downgrades to warnings,
because an unknown grant and a violated grant are different conditions and
should not report identically.

## Validating many artifacts

```bash
colophon validate outputs/*.md --grants skills/bhil-locus-brief/SKILL.md
```

Or across a tree, grouped by producing skill:

```bash
for skill in skills/*/SKILL.md; do
  name=$(basename "$(dirname "$skill")")
  colophon validate outputs/"$name"-*.md --grants "$skill" || true
done
```

## In CI

The quality gate workflow runs this on every pull request:

```yaml
- name: Validate example colophons
  run: |
    colophon validate examples/*.md --grants examples/frontmatter-grant.yml
```

Negative fixtures are asserted to fail:

```yaml
- name: Negative fixtures must fail
  run: |
    ! colophon validate examples/invalid/ungranted-route.md \
        --grants examples/frontmatter-grant.yml
```

A validator that stops catching its own negative fixtures has regressed, and
that regression is silent unless something asserts it.

## Against the JSON Schema

Schema covers shape; the validator covers context. Run both.

```bash
python3 - <<'PY'
import json, yaml, jsonschema
schema = json.load(open("schema/colophon.schema.json"))
for doc in yaml.safe_load_all(open("block.yml")):
    jsonschema.validate(doc, schema)
print("schema ok")
PY
```

A block can be schema-valid and non-conforming: the schema cannot know what the
grant says, what the bytes hash to, or whether a key is unique.

## As a library

```python
from bhil_colophon import parse_file, validate

colophon = parse_file("outputs/brief.md")
report = validate(colophon, grants={"routes-kpi": "bhil-metrics"})

if not report.ok:
    for finding in report.errors:
        print(finding)
```

## Expected outcome

A `PASS` line, or a list of findings each naming a requirement you can look up
and fix.

## Related

- [Conformance](../../reference/conformance.md)
- [Troubleshooting](../troubleshooting.md)
