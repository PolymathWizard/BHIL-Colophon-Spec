#!/usr/bin/env python3
"""Generate the example artifacts with real, chained SHA-256 digests.

The examples in this repository are not illustrative fictions. They validate.
Regenerate them after any change to a body, then run ``make validate`` to
confirm the chain still seals.

Usage:
    python3 tools/build_examples.py
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(path: Path, body: str, blocks: list[str]) -> None:
    """Write an artifact and seal each appended block against everything before it.

    Block 0's ``{CONTENT_SHA}`` and ``{CONTENT_BYTES}`` placeholders are filled
    from the body. Every later block's ``{PRIOR}`` is filled from the file as it
    stands at the moment that block is appended.
    """
    text = body

    for i, block in enumerate(blocks):
        # The blank separator line sits *before* the delimiter, so it belongs to
        # the region being sealed, not to the block doing the sealing.
        text += "\n"
        region = text.encode("utf-8")
        filled = block.lstrip("\n")
        if i == 0:
            filled = filled.replace("{CONTENT_SHA}", sha256(region))
            filled = filled.replace("{CONTENT_BYTES}", str(len(region)))
        else:
            filled = filled.replace("{PRIOR}", sha256(region))
        text += filled

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(
        f"  wrote {path.relative_to(ROOT)}  "
        f"({len(text.encode('utf-8'))} bytes, {len(blocks)} block(s))"
    )


# --------------------------------------------------------------------------
# Example 1 — Type B run colophon on a client deliverable
# --------------------------------------------------------------------------

LOCUS_BODY = """# ACME Holdings — LOCUS Territory Brief

**Engagement ACME-2026-Q3 · Client Confidential**
*Barry Hurd Intelligence Lab · Human-Directed. AI-Enabled. Commercially Tested.*

## Executive Summary

ACME's distribution footprint across the South Central region shows a
concentration pattern inconsistent with its stated 2027 service-level target.
Three of eleven facilities carry more than 60% of regional throughput while
sitting outside the 90-minute drive-time isochrone for the two fastest-growing
metro clusters.

## Findings

**F-1 — Throughput concentration.** [CORROBORATED] Facility-level volume data
and public freight-flow records agree that the Dallas and San Antonio nodes
absorb disproportionate load.

**F-2 — Lease signal.** [VERIFIED] Three new distribution-center leases were
filed in Texas since April, all within 40 miles of the underserved clusters.

**F-3 — Coverage gap.** [INFERENCE] The lease pattern implies a planned
capacity shift that has not been announced. Confidence is moderate; the leases
could serve a third-party logistics arrangement instead.

## Recommendation

Model the 2027 network against both interpretations of F-3 before committing
capital to the Waco site. The downside case is a stranded asset; the upside case
is an 8-month lead on a competitor's undisclosed expansion.

---

*Prepared under BHIL evidence classification. Claims are tagged VERIFIED,
CORROBORATED, UNCORROBORATED, INFERENCE, or STATED.*
"""

LOCUS_BLOCKS = [
    """
...
colophon: 0.2
canon: lf
run: RUN-20260724-0917
skill:
  name: bhil-locus-brief
  sha256: 4f2a1c8823ffb1069b7bd1a54ae4b0f0e1cc4a0a5b6d7e8f90112233445c19d0
  ladder: L3-skill
engagement:
  client: acme-holdings
  code: ACME-2026-Q3
  framework: LOCUS
origin:
  model: claude-opus-5
  at: 2026-07-24T09:17:00Z
  duration_s: 412
content:
  bytes: {CONTENT_BYTES}
  sha256: {CONTENT_SHA}
""",
    """
...
prior: {PRIOR}
deliverables:
  - path: outputs/ACME-2026-Q3-LOCUS-brief.docx
    route: client-portal
    kind: brief
    pages: 14
    sha256: 71ba2f9c0e3d4a5b6c7d8e9f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b104c8
    disclosure: client-confidential
  - path: outputs/ACME-2026-Q3-LOCUS-data.xlsx
    route: engagement-archive
    kind: dataset
    sha256: e07c44d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e7f81f9
""",
    """
...
prior: {PRIOR}
kpi:
  route: bhil-metrics
  observed:
    sources_reviewed: 47
    citation_accuracy: 1.00
    inference_ratio: 0.31
    framework_reuse: 3
    promotion_candidates: 2
    hitl_touches: 4
    hitl_minutes: 22
    token_cost: 184300
    time_to_delivery_h: 6.4
""",
    """
...
prior: {PRIOR}
tasks:
  - route: hitl-queue
    action: "Verify parcel-level zoning for 3 sites flagged ambiguous"
    assignee: barry
    due: 2026-07-28
    blocking: true
    idempotency_key: 3f8c91a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c22ba
  - route: hitl-queue
    action: "Confirm ACME NDA covers publication of the density methodology"
    assignee: barry
    due: 2026-07-26
    blocking: false
    idempotency_key: a04e77b8c9d0e1f2039485a6b7c8d9e0f1a2b3c4d5e6f708192a3b4c5d6e79dc1
""",
    """
...
prior: {PRIOR}
promote:
  route: framework-master-table
  requires_approval: true
  candidates:
    - working_name: "Signal Decay Curve"
      cluster: competitive-intelligence
      from_ladder: L0-raw
      to_ladder: L1-pattern
      abstract: "Observed rate at which a competitor's public hiring signal loses
        predictive value for product launch timing; appears stable at ~90 days
        across three unrelated engagements."
      evidence:
        - ACME-2026-Q3
        - RUBICON-2026-Q1
        - GEEKWIRE-2025-Q4
      reuse_count: 3
      confidence: 0.72
      proposed_owner: barry
""",
    """
...
prior: {PRIOR}
signal:
  route: sentinel-index
  emit:
    - subject: "acme-holdings"
      kind: expansion
      observation: "Three new distribution-center leases filed in TX since April"
      confidence: 0.81
      monitor_until: 2026-10-01
""",
]


# --------------------------------------------------------------------------
# Example 2 — Type A skill colophon, accruing over months
# --------------------------------------------------------------------------

SKILL_BODY = """---
name: bhil-docx
description: Use this skill to produce branded, professional Word documents for
  BHIL or any client engagement. Triggers on "branded doc", "BHIL style", or any
  Word deliverable requiring corporate color, logo placement, or table styling.
allowed-tools: [bash_tool, create_file, view]
metadata:
  umr: "PRM-20251102-004"
  framework: "BHIL-DOCX"
  cluster: "document-production"
  ladder: "L3-skill"
  hitl-score: "2"
  disclosure-tier: "internal-only"
  routes-kpi: "bhil-metrics"
  routes-promotion: "framework-master-table"
---

# bhil-docx

Produces branded Word documents using the BHIL cover, header, and table
conventions. The body of the skill definition follows: token palette, layout
rules, and the generation recipe.

Everything below the first `...` delimiter is the **skill colophon** — Type A.
It records facts about this skill definition, not about any single run. It
accrues slowly, over months, one appended block per eval cycle.
"""

SKILL_BLOCKS = [
    """
...
colophon: 0.2
canon: lf
type: skill
skill:
  name: bhil-docx
  version: 2.1.0
  ladder: L3-skill
eval:
  at: 2026-03-14
  trigger_precision: 0.91
  trigger_recall: 0.88
  n_cases: 64
content:
  bytes: {CONTENT_BYTES}
  sha256: {CONTENT_SHA}
""",
    """
...
prior: {PRIOR}
type: skill
eval:
  at: 2026-06-02
  trigger_precision: 0.94
  trigger_recall: 0.90
  n_cases: 112
  note: "Precision gain traced to the explicit BHIL-style trigger phrase."
""",
    """
...
prior: {PRIOR}
type: skill
kpi:
  route: bhil-metrics
  observed:
    invocations_90d: 148
    promotion_candidates: 4
    mean_time_to_doc_min: 3.8
""",
]


# --------------------------------------------------------------------------
# Example 3 — Binary sidecar
# --------------------------------------------------------------------------

SIDECAR_BODY = """# Colophon sidecar — ACME-2026-Q3-LOCUS-brief.docx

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
"""

SIDECAR_BLOCKS = [
    """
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
  bytes: {CONTENT_BYTES}
  sha256: {CONTENT_SHA}
"""
]


# --------------------------------------------------------------------------
# Negative fixtures — these MUST fail validation
# --------------------------------------------------------------------------

UNGRANTED_BODY = """# Negative fixture — ungranted route

This artifact is well-formed but proposes a destination the producing skill was
never granted. A conforming router MUST refuse the dispatch and quarantine the
block. Validation MUST report C-005.

The grant in `examples/frontmatter-grant.yml` authorizes
`routes-deliverable: "client-portal, engagement-archive"`. This colophon asks
for `public-website`, which is not a member.
"""

UNGRANTED_BLOCKS = [
    """
...
colophon: 0.2
canon: lf
run: RUN-20260724-9999
skill:
  name: bhil-locus-brief
  ladder: L3-skill
content:
  bytes: {CONTENT_BYTES}
  sha256: {CONTENT_SHA}
deliverables:
  - path: outputs/leak.docx
    route: public-website
    kind: brief
    sha256: 00ff11ee22dd33cc44bb55aa66997788990011223344556677889900aabbccdd
    disclosure: client-confidential
"""
]

BROKEN_CHAIN_BODY = """# Negative fixture — broken chain

Block 0 records a `content.sha256` that does not match the body bytes, which is
what a post-hoc body edit looks like. Validation MUST report C-011.

Editing the body invalidates everything. That is the whole point of the seal.
"""

BROKEN_CHAIN_BLOCKS = [
    """
...
colophon: 0.2
canon: lf
run: RUN-20260724-8888
skill:
  name: bhil-locus-brief
content:
  bytes: 99999
  sha256: deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef
"""
]


def main() -> int:
    print("Building example artifacts with live digests...")
    build(EXAMPLES / "run-colophon-locus-brief.md", LOCUS_BODY, LOCUS_BLOCKS)
    build(EXAMPLES / "skill-colophon-bhil-docx.md", SKILL_BODY, SKILL_BLOCKS)
    build(EXAMPLES / "binary-sidecar.docx.colophon.md", SIDECAR_BODY, SIDECAR_BLOCKS)
    build(EXAMPLES / "invalid" / "ungranted-route.md", UNGRANTED_BODY, UNGRANTED_BLOCKS)

    # The broken-chain fixture is written raw: its digest is wrong on purpose.
    path = EXAMPLES / "invalid" / "broken-chain.md"
    path.write_text(
        BROKEN_CHAIN_BODY + "\n" + BROKEN_CHAIN_BLOCKS[0].lstrip("\n"),
        encoding="utf-8",
        newline="\n",
    )
    print(f"  wrote {path.relative_to(ROOT)}  (intentionally unsealed)")

    print("Done. Run `make validate` to confirm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
