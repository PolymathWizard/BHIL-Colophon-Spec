---
title: "The Chain"
description: "Each appended block commits to the content and every block before it. Editing invalidates; appending does not."
date: 2026-07-24
author: "Barry Hurd Intelligence Lab"
tags: [chain, sha256, tamper-evidence, git, canonicalization]
related: ["06-binary-sidecars.md", "09-failure-modes.md"]
---

# The Chain

Carried forward from v0.1, condensed. The chain is what makes a colophon
tamper-evident without a sidecar registry to maintain.

## The rule

Each appended block commits to the content **and every block before it**.

- Block 0's `content.sha256` covers bytes `[0, R)` — the artifact body.
- Block *n* carries `prior:` = SHA-256 of `[0, S_n)`, where `S_n` is the offset
  of block *n*'s own `...` delimiter.

The blank separator line that precedes a delimiter falls **inside** the sealed
region. This is the single most common implementation bug: a digest computed
without the separator is short by exactly one byte and fails verification in a
way that looks indistinguishable from tampering.

```
┌─────────────────────────────── artifact body ──┐
│ # ACME Holdings — LOCUS Territory Brief        │
│ ...                                            │  bytes [0, R)
│                                                │  ← separator, inside the seal
├────────────────────────────────────────────────┤  R = block 0 delimiter offset
│ ...                                            │
│ colophon: 0.2                                  │  block 0
│ content: { bytes: R, sha256: H([0,R)) }        │
├────────────────────────────────────────────────┤  S₁
│ ...                                            │
│ prior: H([0,S₁))                               │  block 1 — covers body + block 0
├────────────────────────────────────────────────┤  S₂
│ ...                                            │
│ prior: H([0,S₂))                               │  block 2 — covers body + blocks 0,1
└────────────────────────────────────────────────┘
```

## The three consequences

**Editing the body invalidates everything.** Every seal covers a range starting
at byte 0, so a body edit shifts and changes bytes that every block committed
to.

**Editing block 2 invalidates 3..n.** Block 2's own `prior` covers only what
preceded it, so it survives its own edit. Everything after does not. This gives
localized blame: the first block to fail verification points at where the edit
landed.

**Appending block n+1 invalidates nothing.** The new block commits to
everything before it; nothing before it commits to the new block. This is the
property that makes O(1) writes possible at delivery time, with no re-sealing of
history.

Verify the behavior yourself:

```bash
python3 -m pytest tests/test_chain.py -v
```

Those three properties are each pinned by a named test — `test_editing_the_body_invalidates_everything`,
`test_editing_a_middle_block_invalidates_later_blocks_only`, and
`test_appending_invalidates_nothing`.

## Why this matters for BHIL specifically

Two concrete places.

**Client deliverables** get a tamper-evident record of who reviewed what and
when, with no sidecar registry to maintain. The provenance travels with the
document. A client who forwards the brief forwards the record.

**Skill files** get an audit trail showing that a skill's eval scores were not
retroactively improved. That is the difference between a maturity ladder and a
wish list. A ladder where L3 can be claimed by editing a number is not a
measurement; it is a self-assessment with a schema.

The second case is the one that matters internally, and it is worth being
blunt about why: the temptation to quietly improve a stale eval score is real,
and it is not resisted by good intentions. It is resisted by the edit being
detectable.

## Canonicalization

Set `canon: lf` in block 0 and pair it with `.gitattributes`:

```gitattributes
* text=auto eol=lf
*.md text eol=lf
```

CRLF conversion changes byte offsets and therefore breaks every seal in the
file. On a Windows checkout without this pinning, seals break on clone — before
anyone has edited anything — which produces a false tamper signal and rapidly
teaches everyone to ignore tamper signals.

Pair it with `.editorconfig` to stop trailing-whitespace stripping:

```ini
[*.md]
trim_trailing_whitespace = false
insert_final_newline = false
```

Both files ship in this repository and are the recommended baseline.

## Git behavior

Appending produces a **pure-addition diff at EOF** — no context churn, no merge
conflicts against concurrent front-matter edits.

Front-matter updates produce diffs at the top of the file, which is exactly where
every other edit also lands. On a repository like the LOCUS one, this is the
difference between a clean history and a noisy one:

| Operation | Diff location | Conflict risk |
|---|---|---|
| Append colophon block | EOF, addition only | None |
| Update `metadata:` field | Top of file | High — collides with every other front-matter edit |
| Edit body | Middle | Moderate |

Two agents appending blocks to the same artifact concurrently will produce a
conflict-free merge in Git's default strategy — though the resulting chain will
be broken, since each sealed against a file state that no longer exists. Merge
tooling must be colophon-aware; see
[Failure Modes](09-failure-modes.md).

## Computing the next seal

```bash
colophon seal outputs/brief.md -v
```

```
prior: 7e407350e53baa13c51655e3ef261d2b7d1eb47392f8376342d3fefa322ec22a
body bytes: 1458
body sha256: 031c38ceda20f9e88303beb13968ace46e1f09b2673c34813ccc574ea9a7b5c2
blocks present: 6
```

The `prior` value returned already accounts for the blank separator line the
append will write. In code:

```python
from bhil_colophon import parse_file, seal_next

colophon = parse_file("outputs/brief.md")
prior = seal_next(colophon)            # includes the "\n" separator by default
```

## Digest elision

Recorded digests may be elided for readability — `4f2a1c88…c19d` or
`4f2a1c88...c19d` — and the reference validator accepts head/tail matching. A
bare prefix is accepted only if it is at least six characters.

Elision is a display convenience with a real cost: an elided digest is weaker
evidence than a full one. Use full digests in anything machine-verified; reserve
elision for prose and examples.

## Compaction

A long-lived `SKILL.md` accumulates blocks indefinitely. Compact by replacing
blocks `1..k` with a single block:

```yaml
...
event: compact
prior: <hash of [0, S_n)>
replaced_blocks: 12
replaced_range_sha256: <hash of the bytes removed>
note: "Eval blocks 2024-11 through 2026-03 compacted."
```

History stays attested even where detail is discarded: the hash of what was
removed is retained, so anyone holding the original bytes can prove they match.

## Related reading

- [Failure Modes](09-failure-modes.md) — concatenation, editor mangling, truncation
- [Binary Sidecars](06-binary-sidecars.md) — sealing artifacts that cannot hold text
- [ADR-0004](../decisions/adr-0004-hash-chain-append-only.md) — the decision record
