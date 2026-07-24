"""Compute and verify the colophon hash chain.

The chain gives an artifact a tamper-evident record without a sidecar registry.
Two rules define it:

1. Block 0 carries ``content.sha256``, the digest of bytes ``[0, R)`` where
   ``R`` is the offset of block 0's own ``...`` delimiter. That is the artifact
   body, and nothing else.
2. Block *n* (for *n* >= 1) carries ``prior``, the digest of bytes ``[0, S_n)``
   where ``S_n`` is the offset of block *n*'s own delimiter. That covers the
   body *and* every block before it.

The consequences are the useful part. Editing the body invalidates every block.
Editing block 2 invalidates blocks 3 through *n*. Appending block *n+1*
invalidates nothing, which is why the structure can be written to at delivery
time without re-sealing history.

Canonicalization is LF-only (``canon: lf``). CRLF conversion changes byte
offsets and therefore breaks every seal in the file, which is why the repo ships
a ``.gitattributes`` that pins ``*.md text eol=lf``.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .parser import Colophon

CANON_LF = "lf"


@dataclass
class ChainResult:
    """Outcome of verifying one seal in the chain."""

    block_index: int
    field: str
    expected: str | None
    actual: str
    ok: bool

    @property
    def truncated_expected(self) -> str:
        return _short(self.expected) if self.expected else "(absent)"


def sha256_hex(data: bytes) -> str:
    """Full lowercase hex digest."""
    return hashlib.sha256(data).hexdigest()


def _short(digest: str) -> str:
    """The six-character eyeball form used in BHIL document footers."""
    return digest.replace("\u2026", "").replace("...", "")[:6]


def digest_matches(recorded: str, actual_full: str) -> bool:
    """Compare a recorded digest against a computed one, tolerating elision.

    Specs in the wild record digests elided for readability, as
    ``4f2a1c88...c19d`` or with a Unicode ellipsis. A recorded value matches if
    it equals the full digest, or if its head and tail segments both align.

    Args:
        recorded: The digest as written in the colophon.
        actual_full: The full 64-character digest computed from bytes.

    Returns:
        True when the recorded value is consistent with the computed one.
    """
    rec = recorded.strip().lower()
    act = actual_full.lower()
    if rec == act:
        return True
    for ell in ("\u2026", "..."):
        if ell in rec:
            head, _, tail = rec.partition(ell)
            return act.startswith(head) and act.endswith(tail)
    # A bare prefix is accepted only if it is long enough to be meaningful.
    return len(rec) >= 6 and act.startswith(rec)


def compute_body_digest(colophon: Colophon) -> str:
    """Digest of the artifact body, bytes ``[0, R)``."""
    return sha256_hex(colophon.source_bytes[: colophon.body_end])


def compute_prior_digest(colophon: Colophon, block_index: int) -> str:
    """Digest of bytes ``[0, S_n)`` for the block at ``block_index``."""
    blk = colophon.blocks[block_index]
    return sha256_hex(colophon.source_bytes[: blk.start_offset])


def verify(colophon: Colophon) -> list[ChainResult]:
    """Verify every seal in a colophon region.

    Args:
        colophon: A parsed region.

    Returns:
        One :class:`ChainResult` per seal checked, in block order. A block that
        records no seal is reported with ``expected=None`` and ``ok=False``,
        because an unsealed block in a chained artifact is a gap, not a pass.
        Block 0 of an unchained artifact is the exception: if it carries no
        ``content.sha256`` at all, no result is emitted for it.
    """
    results: list[ChainResult] = []
    if not colophon.blocks:
        return results

    origin = colophon.blocks[0].data
    content = origin.get("content") or {}
    recorded_body = content.get("sha256") if isinstance(content, dict) else None
    if recorded_body:
        actual = compute_body_digest(colophon)
        results.append(
            ChainResult(
                0,
                "content.sha256",
                str(recorded_body),
                actual,
                digest_matches(str(recorded_body), actual),
            )
        )

    for blk in colophon.blocks[1:]:
        recorded_prior = blk.data.get("prior")
        actual = compute_prior_digest(colophon, blk.index)
        ok = bool(recorded_prior) and digest_matches(str(recorded_prior), actual)
        results.append(
            ChainResult(
                blk.index, "prior", str(recorded_prior) if recorded_prior else None, actual, ok
            )
        )

    return results


def check_body_length(colophon: Colophon) -> tuple[bool, int, int | None]:
    """Detect body truncation using ``content.bytes``.

    EOF closes the colophon region, so a file truncated mid-body still parses
    cleanly. The declared body length is the only cheap defense.

    Returns:
        ``(ok, actual_bytes, declared_bytes)``. ``ok`` is True when no length was
        declared, since absence is not a failure.
    """
    content = colophon.origin.get("content") or {}
    declared = content.get("bytes") if isinstance(content, dict) else None
    actual = colophon.body_end
    if declared is None:
        return True, actual, None
    return int(declared) == actual, actual, int(declared)


def seal_next(colophon: Colophon, separator: str = "\n") -> str:
    """Return the ``prior`` value a newly appended block must carry.

    A block's seal covers bytes ``[0, S_n)`` where ``S_n`` is the offset of its
    own ``...`` delimiter. Appending by convention writes a blank separator line
    first, so that separator falls *inside* the sealed region and must be
    included here. Omitting it produces a digest that is short by exactly one
    byte, which fails verification in a way that looks like tampering.

    Args:
        colophon: The region as it currently stands.
        separator: Text written between EOF and the new delimiter. Pass ``""``
            when appending the delimiter directly against EOF.

    Returns:
        The full hex digest to write as ``prior:``.
    """
    return sha256_hex(colophon.source_bytes + separator.encode("utf-8"))


def footer_stamp(run_id: str, body_digest: str) -> str:
    """Build the BHIL branded footer stamp for a binary deliverable.

    Six hex characters are enough for a human to eyeball-match a delivered
    document against its provenance record.
    """
    return (
        "BHIL \u00b7 Human-Directed. AI-Enabled. Commercially Tested. "
        f"\u00b7 {run_id} \u00b7 {_short(body_digest)}"
    )
