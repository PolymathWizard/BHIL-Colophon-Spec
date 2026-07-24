---
title: "Schema"
description: "Machine-readable JSON Schema definitions for colophon blocks and front-matter grants."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [schema, json-schema, validation]
related: ["conformance.md", "field-reference.md"]
---

# Schema

Machine-readable definitions for both halves of the capability split.

| File | Validates | Used by |
|---|---|---|
| `colophon.schema.json` | One appended colophon block | `colophon validate`, CI quality gate |
| `frontmatter-grants.schema.json` | A `SKILL.md` front-matter grant | `colophon validate --grants`, authoring lint |

Both target JSON Schema draft 2020-12. YAML is parsed to JSON before validation;
no YAML-specific constructs are used.

## Why two schemas

They describe different speech acts. Front matter **declares** — it is a
capability grant, written before the run, loaded into context every session.
End matter **observes** — it is a dispatch request, written after the run, read
only by the router. Validating them against a single schema would blur the
boundary the whole design depends on.

## Using them

```bash
# Via the reference CLI (recommended — also checks the chain and the grant)
colophon validate examples/run-colophon-locus-brief.md \
  --grants examples/frontmatter-grant.yml

# Directly, with any JSON Schema validator
python3 - <<'PY'
import json, yaml, jsonschema
schema = json.load(open("schema/colophon.schema.json"))
block = yaml.safe_load(open("block.yml"))
jsonschema.validate(block, schema)
PY
```

## Schema versus conformance

The schemas cover *shape*: field names, types, enums, required keys. They cannot
express the rules that depend on context — that a `route:` is a member of its
grant, that a digest matches the bytes it claims to cover, that an
`idempotency_key` is unique within a queue. Those live in
[Conformance](conformance.md) as numbered
requirements and are enforced by `bhil_colophon.validator`.

A block can be schema-valid and still non-conforming. Always run both.
