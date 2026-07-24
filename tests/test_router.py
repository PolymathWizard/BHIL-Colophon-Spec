"""Router conformance tests.

End matter proposes; the router disposes. These tests pin that boundary.
"""

from __future__ import annotations

from bhil_colophon.parser import parse_text
from bhil_colophon.router import Router, dispatch_event_block

GRANTS = {
    "hitl-score": "2",
    "routes-deliverable": "client-portal, engagement-archive",
    "routes-kpi": "bhil-metrics",
    "routes-task": "hitl-queue",
    "routes-promotion": "framework-master-table",
}

BODY = "# Artifact\n\nBody.\n"


def artifact(*blocks: str) -> str:
    return BODY + "".join("\n...\n" + b for b in blocks)


def test_granted_route_dispatches_to_its_handler():
    calls: list[tuple[str, dict]] = []
    block = (
        "colophon: 0.2\nrun: RUN-1\n"
        "deliverables:\n  - path: outputs/x.docx\n    route: client-portal\n    sha256: aa11\n"
    )
    router = Router(GRANTS, handlers={"client-portal": lambda k, i: calls.append((k, i))})
    result = router.route(parse_text(artifact(block)))
    assert len(result.dispatched) == 1
    assert calls and calls[0][0] == "deliverables"


def test_ungranted_route_is_quarantined_not_dispatched():
    calls: list = []
    block = (
        "colophon: 0.2\nrun: RUN-1\n"
        "deliverables:\n  - path: outputs/leak.docx\n    route: public-website\n    sha256: aa11\n"
    )
    router = Router(GRANTS, handlers={"public-website": lambda k, i: calls.append(i)})
    result = router.route(parse_text(artifact(block)))
    assert len(result.quarantined) == 1
    assert not calls, "a handler must never fire for an ungranted destination"
    assert "ungranted route" in result.quarantined[0].reason


def test_end_matter_cannot_invent_a_destination():
    """The grant is exhaustive. An empty grant authorizes nothing."""
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: bhil-metrics\n  observed:\n    n: 1\n"
    router = Router({"hitl-score": "1"}, dry_run=True)
    result = router.route(parse_text(artifact(block)))
    assert len(result.quarantined) == 1


def test_requires_approval_holds_instead_of_dispatching():
    calls: list = []
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        '  requires_approval: true\n  candidates:\n    - working_name: "X"\n'
    )
    router = Router(GRANTS, handlers={"framework-master-table": lambda k, i: calls.append(i)})
    result = router.route(parse_text(artifact(block)))
    assert len(result.held) == 1
    assert not calls
    assert len(router.hitl_queue) == 1


def test_hitl_floor_overrides_the_run_proposal():
    """hitl-score 4 or 5 forces approval regardless of what the run asked for."""
    high = dict(GRANTS, **{"hitl-score": "5"})
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: bhil-metrics\n  observed:\n    n: 1\n"
    router = Router(high, handlers={"bhil-metrics": lambda k, i: None})
    result = router.route(parse_text(artifact(block)))
    assert len(result.held) == 1
    assert result.held[0].reason == "hitl-score floor"


def test_unreadable_hitl_score_fails_closed():
    weird = dict(GRANTS, **{"hitl-score": "not-a-number"})
    router = Router(weird, dry_run=True)
    assert router.hitl_floor is True


def test_duplicate_idempotency_key_is_suppressed():
    """A re-run must not flood the HITL queue."""
    block = (
        "colophon: 0.2\nrun: RUN-1\ntasks:\n"
        '  - route: hitl-queue\n    action: "A"\n    idempotency_key: k1\n'
        '  - route: hitl-queue\n    action: "A again"\n    idempotency_key: k1\n'
    )
    router = Router(GRANTS, dry_run=True)
    result = router.route(parse_text(artifact(block)))
    suppressed = [d for d in result.held if "duplicate" in d.reason]
    assert len(suppressed) == 1


def test_missing_handler_quarantines_rather_than_crashing():
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: bhil-metrics\n  observed:\n    n: 1\n"
    router = Router(GRANTS, handlers={})
    result = router.route(parse_text(artifact(block)))
    assert len(result.quarantined) == 1
    assert "no handler" in result.quarantined[0].reason


def test_approval_releases_the_held_item():
    calls: list = []
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        '  requires_approval: true\n  candidates:\n    - working_name: "X"\n'
    )
    router = Router(GRANTS, handlers={"framework-master-table": lambda k, i: calls.append(k)})
    router.route(parse_text(artifact(block)))
    route, _item = router.approve(0)
    assert route == "framework-master-table"
    assert calls == ["approved"]
    assert not router.hitl_queue


def test_dispatch_event_block_is_appendable():
    block = dispatch_event_block("RUN-1", "abc123", ["framework-master-table"], "barry")
    assert block.startswith("\n...\n")
    assert "event: dispatched" in block
    assert "approved_by: barry" in block
    parsed = parse_text(BODY + "\n...\ncolophon: 0.2\nrun: RUN-1\n" + block)
    assert parsed.blocks[-1].data["event"] == "dispatched"


def test_dry_run_invokes_nothing():
    calls: list = []
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: bhil-metrics\n  observed:\n    n: 1\n"
    router = Router(GRANTS, handlers={"bhil-metrics": lambda k, i: calls.append(i)}, dry_run=True)
    result = router.route(parse_text(artifact(block)))
    assert len(result.dispatched) == 1
    assert not calls
