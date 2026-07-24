---
title: "Binary Deliverables — The Sidecar Pattern"
description: "Word, PowerPoint, and Excel files cannot carry Markdown end matter. The sidecar binds provenance to bytes anyway."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [sidecar, docx, pptx, xlsx, ooxml, provenance]
related: ["03-document-types.md", "07-chain.md"]
---

# Binary Deliverables — The Sidecar Pattern

BHIL ships `.docx`, `.pptx`, and `.xlsx` — none of which can carry Markdown end
matter inline. The colophon still applies; it just travels alongside.

## The pattern

```
outputs/
  ACME-2026-Q3-LOCUS-brief.docx
  ACME-2026-Q3-LOCUS-brief.docx.colophon.md   ← the run colophon
```

The naming rule is mechanical: **append `.colophon.md` to the full filename**,
extension included. Not `ACME-2026-Q3-LOCUS-brief.colophon.md`, which collides
the moment a `.pptx` of the same name appears in the same directory.

The sidecar is a Type B run colophon with one addition: a `subject:` block
identifying the binary it describes.

```yaml
...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
type: sidecar
subject:
  path: outputs/ACME-2026-Q3-LOCUS-brief.docx
  media_type: application/vnd.openxmlformats-officedocument.wordprocessingml.document
  bytes: 1048576
  sha256: 9b31f0…80ae
```

## Three bindings, not one

A sidecar is a separate file, and separate files get lost. The pattern therefore
binds the artifact to its provenance three times, at descending levels of
convenience and ascending levels of durability.

### 1. The sidecar hashes the binary

`subject.sha256` covers the binary's bytes. Given both files, anyone can verify
that this colophon describes *this* document and not an earlier draft of it.

### 2. The binary carries a short hash in its footer

This extends the existing BHIL branded-footer convention rather than replacing
it:

```
BHIL · Human-Directed. AI-Enabled. Commercially Tested. · RUN-20260724-0917 · 9b31f0
```

Six hex characters are enough for a human to eyeball-match a delivered document
against its provenance record. It is not a cryptographic control — six hex
characters is 24 bits, which is fine against accident and useless against
intent. Its job is answering "is the PDF on my desk the one the record
describes?" without opening a terminal.

Generate the stamp with:

```bash
colophon stamp outputs/ACME-2026-Q3-LOCUS-brief.docx.colophon.md
```

### 3. OOXML custom document properties

Optionally mirror `run`, `sha256`, and `umr` into the document's custom
properties so the binding survives even if the sidecar is lost:

```python
from docx import Document

doc = Document("outputs/ACME-2026-Q3-LOCUS-brief.docx")
props = doc.custom_properties          # python-docx >= 1.2
props["bhil_run"] = "RUN-20260724-0917"
props["bhil_sha256"] = "9b31f0…80ae"
props["bhil_umr"] = "PRM-20260724-001"
doc.save("outputs/ACME-2026-Q3-LOCUS-brief.docx")
```

These survive email, SharePoint, and most conversion paths. They do not survive
"export to PDF" in every toolchain, which is why the footer stamp exists too.

## The chicken-and-egg problem

The footer stamp contains a hash of the document. The document contains the
footer stamp. Writing one changes the other.

Resolve it by hashing in two passes:

1. Generate the document with a placeholder stamp of fixed width
   (`······` — six characters).
2. Compute `sha256` over the **body content**, not the rendered file: for OOXML,
   the concatenated XML parts excluding the footer element.
3. Write the real stamp into the placeholder. Because the placeholder is the
   same width, no other bytes move.
4. Hash the finished file and record *that* as `subject.sha256`.

The sidecar therefore carries two digests with different jobs: the content
digest, which is stable across stamping, and the file digest, which identifies
the exact bytes delivered. Recording only the second is acceptable for a
single-pass workflow; recording only the first loses the ability to detect
post-delivery edits.

## Verification workflow

```bash
# 1. Does the sidecar describe this file?
shasum -a 256 outputs/ACME-2026-Q3-LOCUS-brief.docx
colophon validate outputs/ACME-2026-Q3-LOCUS-brief.docx.colophon.md \
  --grants skills/bhil-locus-brief/SKILL.md

# 2. Does the footer match?
colophon stamp outputs/ACME-2026-Q3-LOCUS-brief.docx.colophon.md
# compare the trailing six characters against the document footer

# 3. Route whatever the sidecar proposes
colophon route outputs/ACME-2026-Q3-LOCUS-brief.docx.colophon.md \
  --grants skills/bhil-locus-brief/SKILL.md --dry-run
```

## When the sidecar is lost

Degradation is graceful, in this order:

| Still have | Can establish |
|---|---|
| Sidecar + binary | Everything — full chain, KPIs, tasks, promotion candidates |
| Binary + OOXML properties | Run ID, content hash, UMR — enough to find the sidecar in the archive |
| Binary + footer stamp only | Run ID and six hex characters — enough to match against a record, not to reconstruct one |
| Binary alone | Nothing. Provenance is gone. |

The last row is the argument for doing all three bindings rather than picking
the most convenient one.

## Related reading

- [The Chain](07-chain.md) — sealing the sidecar itself
- [Two Document Types](03-document-types.md) — sidecars are Type B
- [Failure Modes](09-failure-modes.md) — concatenation, truncation, renderer passthrough
