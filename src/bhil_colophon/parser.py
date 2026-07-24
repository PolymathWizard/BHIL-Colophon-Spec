"""Parse append-only colophon blocks out of an artifact.

A colophon region is a sequence of YAML documents at the tail of a file, each
opened by a line containing exactly ``...`` and closed by the next such line or
by EOF. The region is discovered by scanning backward from EOF, which is what
makes appending O(1): a reader never has to traverse the body.

Two serialization profiles are supported:

``visible``
    Bare ``...`` delimiters. Preferred for ``SKILL.md`` and internal artifacts,
    where you want the block on screen.

``comment``
    The whole region wrapped in ``<!--colophon ... -->``. Preferred for
    client-facing Markdown, where renderers unaware of ``...`` would otherwise
    display the block as body text (see spec section 9, "Renderer passthrough").

Both profiles produce identical block dictionaries. Profile detection is
automatic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import yaml

DELIMITER = "..."
COMMENT_OPEN = "<!--colophon"
COMMENT_CLOSE = "-->"

_DELIM_RE = re.compile(r"^\.\.\.(?:#(?P<count>\d+))?\s*$")


class ColophonParseError(ValueError):
    """Raised when a colophon region is present but structurally unreadable."""


@dataclass
class Block:
    """One appended colophon block.

    Attributes:
        index: Zero-based position in the region. Block 0 is the origin block.
        data: The parsed YAML mapping.
        start_offset: Byte offset of this block's own ``...`` delimiter line.
        raw: The block's YAML source text, delimiter excluded.
    """

    index: int
    data: dict[str, Any]
    start_offset: int
    raw: str

    def kind_keys(self) -> list[str]:
        """Return the routed-payload keys this block carries."""
        routed = ("deliverables", "kpi", "tasks", "promote", "signal")
        return [k for k in routed if k in self.data]


@dataclass
class Colophon:
    """A parsed colophon region.

    Attributes:
        blocks: Ordered blocks, oldest first.
        body_end: Byte offset where the artifact body ends and the region begins.
        profile: ``"visible"``, ``"comment"``, or ``"none"``.
        source_bytes: The full file contents, used for chain verification.
    """

    blocks: list[Block] = field(default_factory=list)
    body_end: int = 0
    profile: str = "none"
    source_bytes: bytes = b""

    def __bool__(self) -> bool:
        return bool(self.blocks)

    @property
    def origin(self) -> dict[str, Any]:
        """The first block, which carries ``colophon``, ``run``, and ``content``."""
        if not self.blocks:
            raise ColophonParseError("no colophon region found")
        return self.blocks[0].data

    @property
    def run_id(self) -> str | None:
        return self.origin.get("run")

    @property
    def version(self) -> str | None:
        v = self.origin.get("colophon")
        return str(v) if v is not None else None

    def routed_items(self) -> list[tuple[int, str, dict[str, Any]]]:
        """Flatten every routed item across all blocks.

        Returns:
            Tuples of ``(block_index, kind, item)`` where ``kind`` is one of
            ``deliverables``, ``kpi``, ``tasks``, ``promote``, ``signal``.
        """
        out: list[tuple[int, str, dict[str, Any]]] = []
        for blk in self.blocks:
            for kind in blk.kind_keys():
                payload = blk.data[kind]
                for item in _as_list(payload):
                    if isinstance(item, dict):
                        out.append((blk.index, kind, item))
        return out


def _as_list(payload: Any) -> list[Any]:
    """Normalize a routed payload to a list of items.

    ``deliverables`` and ``tasks`` are sequences; ``kpi``, ``promote``, and
    ``signal`` are single mappings. Callers should not care which.
    """
    if isinstance(payload, list):
        return payload
    return [payload]


def _strip_comment_wrapper(text: str) -> tuple[str, bool]:
    """Unwrap the HTML-comment profile if present."""
    idx = text.rfind(COMMENT_OPEN)
    if idx == -1:
        return text, False
    close = text.rfind(COMMENT_CLOSE)
    if close < idx:
        raise ColophonParseError("unterminated <!--colophon comment wrapper")
    inner = text[idx + len(COMMENT_OPEN) : close]
    return text[:idx] + inner, True


def parse_text(text: str) -> Colophon:
    """Parse a colophon region from artifact text.

    Args:
        text: Full artifact contents, decoded as UTF-8.

    Returns:
        A :class:`Colophon`. An artifact with no region yields an empty one
        rather than raising, since "no colophon yet" is a valid state.

    Raises:
        ColophonParseError: If a region exists but a block fails to parse, or if
            the terminal ``...#N`` count does not match the number of blocks.
    """
    source_bytes = text.encode("utf-8")
    working, is_comment = _strip_comment_wrapper(text)

    lines = working.splitlines(keepends=True)
    delim_line_idxs: list[int] = []
    declared_count: int | None = None

    for i, line in enumerate(lines):
        m = _DELIM_RE.match(line)
        if m:
            delim_line_idxs.append(i)
            if m.group("count") is not None:
                declared_count = int(m.group("count"))

    if not delim_line_idxs:
        return Colophon(
            blocks=[], body_end=len(source_bytes), profile="none", source_bytes=source_bytes
        )

    # Byte offset of each line start, so blocks can report chain-relevant offsets.
    offsets: list[int] = []
    running = 0
    for line in lines:
        offsets.append(running)
        running += len(line.encode("utf-8"))

    blocks: list[Block] = []
    for n, line_idx in enumerate(delim_line_idxs):
        end_line = delim_line_idxs[n + 1] if n + 1 < len(delim_line_idxs) else len(lines)
        raw = "".join(lines[line_idx + 1 : end_line])
        # A terminal count marker closes the region without opening a block.
        if not raw.strip():
            if _DELIM_RE.match(lines[line_idx]).group("count") is not None:
                continue
            raise ColophonParseError(f"empty colophon block at line {line_idx + 1}")
        try:
            data = yaml.safe_load(raw)
        except yaml.YAMLError as exc:  # pragma: no cover - message passthrough
            raise ColophonParseError(f"block {n} is not valid YAML: {exc}") from exc
        if not isinstance(data, dict):
            raise ColophonParseError(f"block {n} must be a YAML mapping, got {type(data).__name__}")
        blocks.append(Block(index=len(blocks), data=data, start_offset=offsets[line_idx], raw=raw))

    if declared_count is not None and declared_count != len(blocks):
        raise ColophonParseError(
            f"terminal marker declares {declared_count} blocks; found {len(blocks)}. "
            "The colophon region is truncated."
        )

    return Colophon(
        blocks=blocks,
        body_end=offsets[delim_line_idxs[0]],
        profile="comment" if is_comment else "visible",
        source_bytes=source_bytes,
    )


def parse_file(path: str) -> Colophon:
    """Parse a colophon region from a file on disk."""
    with open(path, encoding="utf-8", newline="") as fh:
        return parse_text(fh.read())
