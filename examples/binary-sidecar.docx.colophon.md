# Colophon sidecar — ACME-2026-Q3-LOCUS-brief.docx

This file is the run colophon for a binary deliverable that cannot carry
Markdown end matter inline. It sits beside the artifact it describes:

```
outputs/
  ACME-2026-Q3-LOCUS-brief.docx
  ACME-2026-Q3-LOCUS-brief.docx.colophon.md   <- this file
```

The colophon hashes the binary; the binary carries a short hash in its footer:

```
BHIL - Human-Directed. AI-Enabled. Commercially Tested. - RUN-20260724-0917 - 9b31f0
```

Six hex characters are enough for a human to eyeball-match a delivered document
against its provenance record. Mirror `run`, `sha256`, and `umr` into OOXML
custom document properties so the binding survives even if this sidecar is lost.

...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
type: sidecar
subject:
  path: outputs/ACME-2026-Q3-LOCUS-brief.docx
  media_type: application/vnd.openxmlformats-officedocument.wordprocessingml.document
  bytes: 1048576
  sha256: 9b31f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b1c2d3e4f5061728394a5b80ae
engagement:
  client: acme-holdings
  code: ACME-2026-Q3
deliverables:
  - path: outputs/ACME-2026-Q3-LOCUS-brief.docx
    route: client-portal
    kind: brief
    pages: 14
    sha256: 9b31f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b1c2d3e4f5061728394a5b80ae
    disclosure: client-confidential
content:
  bytes: 719
  sha256: 560aa78b01882c5943cf169b3ef3c8b7aae2eff42e358c0b888fd9af7e50b874
