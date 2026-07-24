# ACME Holdings — LOCUS Territory Brief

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
  bytes: 1458
  sha256: 031c38ceda20f9e88303beb13968ace46e1f09b2673c34813ccc574ea9a7b5c2

...
prior: 82e99481f322c87a2c4405d1bb51d2e8208dc2d3fd8a399dee3c8864c9e4d409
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

...
prior: 52da407f379d645278b464dab81bf756997bb1b8c4cd7455974f80eb9bf9bb6f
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

...
prior: 3bea71a8a986e4900e9ad2d6073d0e48235fd06130a073c48e1fbba59f994829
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

...
prior: ecba45149736e6d33fa45cb61f80561696f6ff456fdc48dc9b2a119c2444a52c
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

...
prior: 56478c4c430c179aa79d6d9ee170166533bbdf1d5a046c62b0ddefdb80c2e47b
signal:
  route: sentinel-index
  emit:
    - subject: "acme-holdings"
      kind: expansion
      observation: "Three new distribution-center leases filed in TX since April"
      confidence: 0.81
      monitor_until: 2026-10-01
