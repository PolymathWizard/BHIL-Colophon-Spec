---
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
  bytes: 972
  sha256: 5749e897cd79a44ee620334af740f9a84ea194b0899c945a0710e6a95bbbf8e1

...
prior: 8dc4d260b98304b2fcfc82ef60778b08a3ad3be04f6ecad5ce3156c83ce836e2
type: skill
eval:
  at: 2026-06-02
  trigger_precision: 0.94
  trigger_recall: 0.90
  n_cases: 112
  note: "Precision gain traced to the explicit BHIL-style trigger phrase."

...
prior: e1122df75417033a90a2806d95012682830a6e5dbd770d549d08a87863240f5b
type: skill
kpi:
  route: bhil-metrics
  observed:
    invocations_90d: 148
    promotion_candidates: 4
    mean_time_to_doc_min: 3.8
