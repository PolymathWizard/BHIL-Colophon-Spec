---
title: "Troubleshooting"
description: "Symptom-first diagnosis for colophon validation, chain, and routing failures."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [troubleshooting, support, diagnosis]
---

# Troubleshooting

Symptom first. Every fix names the conformance requirement involved.

## Validation

### "no colophon region found" (C-001)

The parser scans backward from EOF for a line containing exactly `...`.

| Cause | Fix |
|---|---|
| Delimiter has trailing whitespace | Must be exactly `...` |
| Delimiter is `---` | `---` opens front matter; `...` opens end matter |
| Region is inside a fenced code block | Move it outside the fence |
| Comment wrapper unterminated | Every `<!--colophon` needs a closing `-->` |

```bash
tail -c 200 outputs/brief.md | cat -A | tail -20
```

`cat -A` reveals trailing whitespace as `$` at line end.

### "content.sha256 does not match computed digest" (C-011)

Almost always one of three things.

**Off by one byte.** The blank separator line before `...` belongs to the sealed
region. If your digest covers the body but not that newline, it will be short by
exactly one byte.

```bash
colophon seal outputs/brief.md -v     # prints the correct values
```

**Line endings.** CRLF changes every offset. Check:

```bash
file outputs/brief.md                  # "with CRLF line terminators" is the problem
git config core.autocrlf               # should not be `true` for this repo
```

Fix by ensuring `.gitattributes` pins `*.md text eol=lf`, then re-checkout.

**Trailing whitespace stripped.** An editor cleaned the file after sealing. Ship
`.editorconfig` with `trim_trailing_whitespace = false` for Markdown.

### "content.bytes declares N but body measures M" (C-012)

The body changed after sealing, or `bytes` was computed over a different range
than `sha256`. Both fields must cover `[0, R)` — identical range.

If `M` is much smaller than `N`, the file is genuinely truncated.

### "route X is not a member of routes-Y" (C-005)

The colophon proposed a destination the skill was not granted.

```bash
grep 'routes-' skills/your-skill/SKILL.md
```

Either add the destination to the grant, or fix the emitting prompt. Adding it
is a security decision, not a formality — see
[Authoring Front Matter](../guides/authoring-front-matter.md).

### "route unverifiable: no front-matter grants supplied"

A warning, not an error. Pass `--grants`:

```bash
colophon validate outputs/brief.md --grants skills/your-skill/SKILL.md
```

### "task carries no idempotency_key" (C-007)

Required. Derive from task content:

```python
import hashlib
key = hashlib.sha256(f"{engagement}{action_kind}{subject}".encode()).hexdigest()
```

Never derive from the run ID or a timestamp — a key that varies per run
deduplicates nothing.

### "promotion blocks MUST set requires_approval: true" (C-008)

The ladder is human-gated regardless of `hitl-score`. Add
`requires_approval: true` to the `promote` block.

### "metadata.X is nested" (C-022)

Obsidian cannot round-trip nested front-matter properties. Flatten:

```yaml
# WRONG
metadata:
  routes:
    kpi: bhil-metrics

# RIGHT
metadata:
  routes-kpi: "bhil-metrics"
```

## Routing

### Everything is quarantined

Check whether the skill declares any grants at all:

```bash
colophon validate outputs/brief.md --grants skills/your-skill/SKILL.md 2>&1 | grep C-023
```

An absent grant authorizes nothing. That is correct behavior and almost never
what the author intended.

### Everything is held, nothing dispatched

Expected when `hitl-score` is 4 or 5 — the floor forces approval on every block.

```bash
colophon route outputs/brief.md --grants skills/your-skill/SKILL.md --dry-run | head -3
```

If `hitl floor active: True` and you did not intend that, check for a malformed
`hitl-score`. An unreadable score fails closed.

### Tasks appear twice in the queue

Two different `idempotency_key` values for the same logical task. The key is
probably derived from something that varies per run. Derive it from content.

### The Master Table stopped updating

The extraction step is not running. This fails **silently** — no error anywhere.

```bash
find vault/UMR -name '*.md' -mtime -7 | wc -l
find outputs -name '*.md' -mtime -7 -exec grep -l '^\.\.\.$' {} + | wc -l
```

A gap between these two numbers is the diagnosis.
→ [Obsidian and Dataview](../guides/obsidian-dataview.md)

## Rendering

### Clients can see YAML at the bottom of the brief

Renderers unaware of `...` display the block as body text. Use the HTML-comment
profile for anything client-facing:

```markdown
<!--colophon
...
colophon: 0.2
run: RUN-20260724-0917
-->
```

Both profiles parse identically.

### The footer hash doesn't match the sidecar

Chicken-and-egg: the stamp is inside the document it hashes. Use fixed-width
placeholder stamping, then hash the finished file.
→ [Binary Sidecars](../spec/06-binary-sidecars.md)

## Chain

### Seals broke and nobody edited anything

Almost certainly line endings, on a fresh checkout. Confirm:

```bash
git config --get core.autocrlf
cat .gitattributes | grep '\.md'
```

### The first block validates but later ones fail

That is localized blame working correctly: the edit landed at or before the
first failing block. Block *n*'s `prior` covers everything preceding it, so the
first failure points at where the change was made.

### I need to fix a block in the middle

You cannot, without invalidating everything after it. That is the design.

Append a correction instead:

```yaml
...
event: corrected
prior: <colophon seal output>
corrects_block: 2
note: "Superseded: sources_reviewed was 47, not 74."
```

The original stays, the correction chains, and the history is honest.

## Still stuck

Open an issue with the artifact (redacted), the grant front matter, and the full
validator output:

```bash
colophon validate outputs/brief.md --grants skills/your-skill/SKILL.md 2>&1 | tee report.txt
```

→ [Report an issue](https://github.com/PolymathWizard/BHIL-Colophon-Spec/issues/new/choose)
