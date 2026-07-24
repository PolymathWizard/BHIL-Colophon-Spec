"""Validator conformance tests, keyed to requirement IDs."""

from __future__ import annotations

from bhil_colophon.parser import parse_text
from bhil_colophon.validator import split_csv, validate, validate_frontmatter

GRANTS = {
    "hitl-score": "3",
    "ladder": "L3-skill",
    "routes-deliverable": "client-portal, engagement-archive",
    "routes-kpi": "bhil-metrics",
    "routes-task": "hitl-queue",
    "routes-promotion": "framework-master-table",
    "routes-signal": "sentinel-index",
}

BODY = "# Artifact\n\nBody.\n"


def artifact(*blocks: str) -> str:
    return BODY + "".join("\n...\n" + b for b in blocks)


def rules(report) -> set[str]:
    return {f.rule for f in report.findings}


def error_rules(report) -> set[str]:
    return {f.rule for f in report.errors}


def test_missing_region_reports_c001():
    report = validate(parse_text(BODY), GRANTS)
    assert "C-001" in error_rules(report)


def test_missing_version_reports_c002():
    report = validate(parse_text(artifact("run: RUN-1\n")), GRANTS)
    assert "C-002" in error_rules(report)


def test_ungranted_route_reports_c005():
    block = (
        "colophon: 0.2\nrun: RUN-1\n"
        "deliverables:\n  - path: outputs/x.docx\n    route: public-website\n"
        "    sha256: aa11bb22cc33\n"
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-005" in error_rules(report)


def test_granted_route_passes():
    block = (
        "colophon: 0.2\nrun: RUN-1\n"
        "deliverables:\n  - path: outputs/x.docx\n    route: client-portal\n"
        "    sha256: aa11bb22cc33\n    disclosure: client-confidential\n"
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-005" not in error_rules(report)


def test_route_unverifiable_without_grants_is_a_warning_not_an_error():
    """An unknown grant and a violated grant are different conditions."""
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: anything\n  observed:\n    n: 1\n"
    report = validate(parse_text(artifact(block)), grants=None)
    assert "C-005" in rules(report)
    assert "C-005" not in error_rules(report)


def test_task_without_idempotency_key_reports_c007():
    block = 'colophon: 0.2\nrun: RUN-1\ntasks:\n  - route: hitl-queue\n    action: "Do a thing"\n'
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-007" in error_rules(report)


def test_duplicate_idempotency_key_reports_c007():
    block = (
        "colophon: 0.2\nrun: RUN-1\ntasks:\n"
        '  - route: hitl-queue\n    action: "A"\n    idempotency_key: dup1\n'
        '  - route: hitl-queue\n    action: "B"\n    idempotency_key: dup1\n'
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-007" in error_rules(report)


def test_promotion_without_approval_reports_c008():
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        '  candidates:\n    - working_name: "Signal Decay Curve"\n      to_ladder: L1-pattern\n'
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-008" in error_rules(report)


def test_invalid_ladder_level_reports_c014():
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        "  requires_approval: true\n  candidates:\n"
        '    - working_name: "X"\n      from_ladder: L9-imaginary\n      to_ladder: L1-pattern\n'
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-014" in error_rules(report)


def test_confidence_outside_unit_interval_reports_c016():
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        "  requires_approval: true\n  candidates:\n"
        '    - working_name: "X"\n      to_ladder: L1-pattern\n      confidence: 1.4\n'
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-016" in error_rules(report)


def test_reuse_count_exceeding_evidence_warns_c015():
    block = (
        "colophon: 0.2\nrun: RUN-1\npromote:\n  route: framework-master-table\n"
        "  requires_approval: true\n  candidates:\n"
        '    - working_name: "X"\n      to_ladder: L1-pattern\n      reuse_count: 3\n'
        "      evidence:\n        - ACME-2026-Q3\n"
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-015" in rules(report)


def test_hitl_floor_forces_approval_c009():
    """A skill cannot lower its own supervision level."""
    high = dict(GRANTS, **{"hitl-score": "5"})
    block = "colophon: 0.2\nrun: RUN-1\nkpi:\n  route: bhil-metrics\n  observed:\n    n: 1\n"
    report = validate(parse_text(artifact(block)), high)
    assert "C-009" in error_rules(report)


def test_deliverable_without_hash_reports_c018():
    block = (
        "colophon: 0.2\nrun: RUN-1\n"
        "deliverables:\n  - path: outputs/x.docx\n    route: client-portal\n"
    )
    report = validate(parse_text(artifact(block)), GRANTS)
    assert "C-018" in error_rules(report)


def test_frontmatter_rejects_illegal_top_level_key_c021():
    front = {"name": "s", "description": "d", "umr": "PRM-1"}
    assert "C-021" in error_rules(validate_frontmatter(front))


def test_frontmatter_rejects_nested_metadata_c022():
    front = {"name": "s", "metadata": {"routes": {"kpi": "bhil-metrics"}}}
    assert "C-022" in error_rules(validate_frontmatter(front))


def test_frontmatter_without_grants_warns_c023():
    front = {"name": "s", "metadata": {"framework": "LOCUS"}}
    assert "C-023" in rules(validate_frontmatter(front))


def test_split_csv_handles_forms():
    assert split_csv("a, b,c") == ["a", "b", "c"]
    assert split_csv(["a", "b"]) == ["a", "b"]
    assert split_csv(None) == []
    assert split_csv("") == []
