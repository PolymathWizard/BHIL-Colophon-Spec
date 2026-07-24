# Schema files

| File | Validates |
|---|---|
| `colophon.schema.json` | One appended colophon block |
| `frontmatter-grants.schema.json` | A `SKILL.md` front-matter capability grant |

Both target JSON Schema draft 2020-12.

Full documentation, including why there are two schemas and how they relate to
the numbered conformance requirements, is at
[docs/reference/schema.md](../docs/reference/schema.md).

Schemas cover *shape*. Context-dependent rules — grant membership, digest
correctness, key uniqueness — live in
[docs/reference/conformance.md](../docs/reference/conformance.md) and are
enforced by `bhil_colophon.validator`. Run both.
