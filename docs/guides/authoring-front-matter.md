---
title: "Authoring Front Matter"
description: "What earns its place in the grant, and what does not. Field-by-field guidance."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [front-matter, authoring, grants]
related: ["../spec/02-tokenomics.md", "../spec/04-capability-model.md"]
---

# Authoring Front Matter

Front matter is charged on every conversation, whether or not the skill fires.
Every field has to earn that.

## The test

For each field, ask: **does the model need this to decide whether to fire the
skill?**

- Yes → front matter. It earns its recurring cost.
- No, but it is needed once the skill fires → `references/`.
- No, and it is an observation → end matter.

Applying the test honestly removes most of what people put in `metadata:`.

## The six top-level keys

```yaml
---
name: bhil-locus-brief
description: Use this skill to produce a LOCUS geospatial intelligence brief for a
  client engagement. Triggers on "LOCUS brief", "location intelligence", "geospatial
  analysis", "site selection", or any request for territory or footprint analysis.
allowed-tools: [web_search, web_fetch, bash_tool, create_file]
metadata:
  # everything else goes here, as flat quoted strings
---
```

Anything outside `name`, `description`, `license`, `compatibility`,
`allowed-tools`, and `metadata` is rejected (C-021).

## Writing the description

The description **is** the trigger surface. It is the one field whose entire job
is the decision the allocation rule is about, so spend tokens here freely.

A good description has three parts:

1. **What it produces** — "produce a LOCUS geospatial intelligence brief"
2. **For whom or in what context** — "for a client engagement"
3. **Explicit trigger phrases** — "Triggers on 'LOCUS brief', 'location
   intelligence', 'geospatial analysis', 'site selection'..."

The third part is what moves trigger precision. A skill described only by what
it does fires on adjacent requests; a skill with named trigger phrases fires on
the ones you meant.

Precision and recall are measurable — record them in the skill's Type A colophon
and watch the trend. A description edit that moves precision from 0.91 to 0.94
is a real improvement with a real number attached, which is a rare thing in
prompt work.

## Scalar values only

Every value under `metadata:` must be a scalar (C-022). Obsidian cannot
round-trip nested properties, and a metadata layer that your own vault mangles
is not a metadata layer.

```yaml
# WRONG — nested
metadata:
  routes:
    deliverable: [client-portal, engagement-archive]

# RIGHT — flat, quoted, comma-delimited
metadata:
  routes-deliverable: "client-portal, engagement-archive"
```

Comma-delimited lists parse trivially and survive every editor in the chain.

## Writing grants

A grant is a security boundary. Write it as narrowly as the skill's actual job
requires.

```yaml
metadata:
  routes-deliverable: "client-portal, engagement-archive"
  routes-kpi: "bhil-metrics"
  routes-task: "hitl-queue"
  routes-promotion: "framework-master-table"
  routes-signal: "sentinel-index"
```

Guidance:

- **Omit what the skill does not produce.** A skill that never emits signals
  should have no `routes-signal`. An absent grant quarantines everything of that
  kind, which is the correct outcome.
- **Do not grant a destination "just in case."** The capability model constrains
  *where*, not *what*. Every granted destination is a place a compromised or
  confused run can send data.
- **Review grants when they grow.** A grant list that has accumulated six
  destinations deserves the same scrutiny as a permission scope that has
  accumulated six OAuth claims.

## Setting hitl-score

| Score | Use when |
|---|---|
| 1–2 | Output is internal, reversible, and low-consequence |
| 3 | Standard client work under review |
| 4–5 | Regulated, client-confidential, or newly deployed |

Scores 4 and 5 force `requires_approval: true` on every routed block regardless
of what the run proposes. **A skill cannot lower its own supervision level.**

Start any newly instrumented skill at 4. Lower it once you have read a few weeks
of its output and know what it actually proposes.

## What does not belong here

| Field | Where it belongs | Why |
|---|---|---|
| Eval scores | Type A end matter | Observed, accrues over time |
| Run KPIs | Type B end matter | Measured per execution |
| Workflow steps | `references/` | Loaded on fire, not on discovery |
| Output templates | `references/` | Loaded on fire |
| Promotion candidates | Type B end matter | Discovered through use |
| Client names | End matter | Per-engagement, not per-skill |

The `ladder` field is the contested case: arguably observed state, kept in front
matter because routers may need it before execution. It is mirrored from the last
Type A colophon rather than being authored directly. See
[ADR-0005](../decisions/adr-0005-open-questions-deferred.md).

## Validating

```bash
colophon validate outputs/artifact.md --grants skills/your-skill/SKILL.md
```

The front matter is checked alongside the colophon: illegal top-level keys
(C-021), nested metadata (C-022), invalid ladder values (C-014), and missing
grants (C-023).

## Related reading

- [Tokenomics](../spec/02-tokenomics.md) — the allocation rule in full
- [The Capability Model](../spec/04-capability-model.md) — what grants authorize
- [Field Reference](../reference/field-reference.md) — every legal key
