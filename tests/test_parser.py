"""Parser conformance tests."""

from __future__ import annotations

import pytest

from bhil_colophon.parser import ColophonParseError, parse_text

BODY = "# Artifact\n\nBody text that will be sealed.\n"

SINGLE = BODY + "\n...\ncolophon: 0.2\nrun: RUN-1\n"

MULTI = (
    BODY
    + "\n...\ncolophon: 0.2\nrun: RUN-1\n"
    + "\n...\nprior: abc123\nkpi:\n  route: bhil-metrics\n  observed:\n    sources_reviewed: 12\n"
    + '\n...\nprior: def456\ntasks:\n  - route: hitl-queue\n    action: "Check zoning"\n'
)


def test_no_colophon_is_not_an_error():
    """An artifact with no region yet is a valid state, not a failure."""
    colophon = parse_text(BODY)
    assert not colophon
    assert colophon.profile == "none"
    assert colophon.body_end == len(BODY.encode())


def test_single_block():
    colophon = parse_text(SINGLE)
    assert len(colophon.blocks) == 1
    assert colophon.version == "0.2"
    assert colophon.run_id == "RUN-1"
    assert colophon.profile == "visible"


def test_multiple_blocks_are_ordered_oldest_first():
    colophon = parse_text(MULTI)
    assert len(colophon.blocks) == 3
    assert [b.index for b in colophon.blocks] == [0, 1, 2]
    assert colophon.blocks[1].data["prior"] == "abc123"


def test_body_end_excludes_the_region():
    """The sealed region stops at the first delimiter, separator line included."""
    colophon = parse_text(MULTI)
    body = colophon.source_bytes[: colophon.body_end].decode()
    assert body == BODY + "\n"
    assert "..." not in body


def test_comment_profile_parses_identically():
    """The HTML-comment profile renders as nothing but must parse the same."""
    wrapped = BODY + "\n<!--colophon\n...\ncolophon: 0.2\nrun: RUN-1\n-->\n"
    colophon = parse_text(wrapped)
    assert colophon.profile == "comment"
    assert colophon.run_id == "RUN-1"


def test_routed_items_flattens_across_blocks():
    colophon = parse_text(MULTI)
    items = colophon.routed_items()
    kinds = [kind for _idx, kind, _item in items]
    assert kinds == ["kpi", "tasks"]
    assert items[1][2]["action"] == "Check zoning"


def test_kind_keys_ignores_non_routed_fields():
    colophon = parse_text(SINGLE)
    assert colophon.blocks[0].kind_keys() == []


def test_terminal_count_marker_detects_truncation():
    """`...#N` closes the region; a mismatched count means blocks were lost."""
    truncated = BODY + "\n...\ncolophon: 0.2\nrun: RUN-1\n\n...#4\n"
    with pytest.raises(ColophonParseError, match="truncated"):
        parse_text(truncated)


def test_terminal_count_marker_accepts_matching_count():
    exact = BODY + "\n...\ncolophon: 0.2\nrun: RUN-1\n\n...#1\n"
    colophon = parse_text(exact)
    assert len(colophon.blocks) == 1


def test_non_mapping_block_is_rejected():
    bad = BODY + "\n...\n- just\n- a\n- list\n"
    with pytest.raises(ColophonParseError, match="mapping"):
        parse_text(bad)


def test_origin_raises_when_region_absent():
    colophon = parse_text(BODY)
    with pytest.raises(ColophonParseError):
        _ = colophon.origin
