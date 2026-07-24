"""Hash chain conformance tests.

The three properties under test are the ones the whole design rests on:
editing the body invalidates everything, editing block *k* invalidates
*k+1..n*, and appending invalidates nothing.
"""

from __future__ import annotations

import hashlib

from bhil_colophon import chain
from bhil_colophon.parser import parse_text

BODY = "# Sealed artifact\n\nOriginal body.\n"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def build(body: str, extra_blocks: int = 0) -> str:
    """Assemble a correctly sealed artifact.

    The sealed region for any block is everything preceding that block's own
    ``...`` delimiter, blank separator line included.
    """
    text = body + "\n"
    region = text
    text += "...\n"
    text += (
        "colophon: 0.2\ncanon: lf\nrun: RUN-T\n"
        f"content:\n  bytes: {len(region.encode())}\n  sha256: {_sha(region)}\n"
    )
    for i in range(extra_blocks):
        text += "\n"
        text += f"...\nprior: {_sha(text)}\nnote: block {i + 1}\n"
    return text


def test_sealed_artifact_verifies():
    artifact = build(BODY, extra_blocks=2)
    results = chain.verify(parse_text(artifact))
    assert results, "expected at least the body seal"
    assert all(r.ok for r in results), [str(r) for r in results if not r.ok]


def test_editing_the_body_invalidates_everything():
    artifact = build(BODY, extra_blocks=2)
    tampered = artifact.replace("Original body.", "Tampered body.")
    results = chain.verify(parse_text(tampered))
    assert not any(r.ok for r in results), "a body edit must break every seal"


def test_editing_a_middle_block_invalidates_later_blocks_only():
    artifact = build(BODY, extra_blocks=3)
    tampered = artifact.replace("note: block 1", "note: block 1 (edited)")
    results = chain.verify(parse_text(tampered))
    by_index = {r.block_index: r for r in results}
    assert by_index[0].ok, "the body seal is unaffected by a later-block edit"
    assert by_index[1].ok, "block 1's own prior covers only what preceded it"
    assert not by_index[2].ok, "block 2 commits to block 1 and must break"
    assert not by_index[3].ok


def test_appending_invalidates_nothing():
    artifact = build(BODY, extra_blocks=1)
    before = chain.verify(parse_text(artifact))
    prior = chain.seal_next(parse_text(artifact))
    appended = artifact + f"\n...\nprior: {prior}\nevent: dispatched\n"
    after = chain.verify(parse_text(appended))
    assert all(r.ok for r in before)
    assert all(r.ok for r in after), "an O(1) append must not disturb existing seals"
    assert len(after) == len(before) + 1


def test_digest_matches_tolerates_elision():
    full = "4f2a1c8823ffb1069b7bd1a54ae4b0f0e1cc4a0a5b6d7e8f90112233445c19d0"
    assert chain.digest_matches(full, full)
    assert chain.digest_matches("4f2a1c88\u2026c19d0", full)
    assert chain.digest_matches("4f2a1c88...c19d0", full)
    assert chain.digest_matches("4f2a1c", full)
    assert not chain.digest_matches("deadbeef\u2026c19d0", full)
    assert not chain.digest_matches("4f2a", full), "too short to be meaningful"


def test_body_length_check_detects_truncation():
    artifact = build(BODY, extra_blocks=0)
    truncated = artifact.replace("Original body.", "Original")
    ok, actual, declared = chain.check_body_length(parse_text(truncated))
    assert not ok
    assert actual < declared


def test_body_length_absent_is_not_a_failure():
    artifact = BODY + "\n...\ncolophon: 0.2\nrun: RUN-T\n"
    ok, _actual, declared = chain.check_body_length(parse_text(artifact))
    assert ok and declared is None


def test_footer_stamp_uses_six_hex_characters():
    stamp = chain.footer_stamp("RUN-20260724-0917", "9b31f0a1b2c3d4e5f6")
    assert stamp.endswith("9b31f0")
    assert "Human-Directed. AI-Enabled. Commercially Tested." in stamp
