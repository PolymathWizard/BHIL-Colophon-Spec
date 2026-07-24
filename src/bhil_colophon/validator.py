"""Validate a colophon against the numbered conformance requirements.

Every check here maps to a requirement ID in ``docs/reference/conformance.md``.
The IDs are stable across versions; a requirement that is retired keeps its
number and is marked withdrawn rather than being reused.

The validator is deliberately separate from the router. Validation asks "is this
colophon well-formed and within its grant?" Routing asks "what should happen to
it?" A colophon can be perfectly valid and still dispatch nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from . import chain
from .parser import Colophon

SPEC_VERSION = "0.2"

#: Routed payload keys and the front-matter grant key that authorizes each.
ROUTE_GRANTS: dict[str, str] = {
    "deliverables": "routes-deliverable",
    "kpi": "routes-kpi",
    "tasks": "routes-task",
    "promote": "routes-promotion",
    "signal": "routes-signal",
}

LADDER_LEVELS = ("L0-raw", "L1-pattern", "L2-named-framework", "L3-skill", "L4-sku")

DISCLOSURE_TIERS = ("public", "client-shareable", "client-confidential", "internal-only")

#: Front-matter keys the Agent Skills spec allows at top level.
SPEC_ALLOWED_KEYS = ("name", "description", "license", "compatibility", "allowed-tools", "metadata")


@dataclass
class Finding:
    """One validation result.

    Attributes:
        rule: Conformance requirement ID, e.g. ``C-004``.
        severity: ``error``, ``warning``, or ``info``.
        message: Human-readable explanation.
        location: Where the problem sits, e.g. ``block 1 / tasks[0]``.
    """

    rule: str
    severity: str
    message: str
    location: str = ""

    def __str__(self) -> str:
        loc = f" [{self.location}]" if self.location else ""
        return f"{self.severity.upper():7} {self.rule}{loc}: {self.message}"


class Report:
    """Accumulated findings for one artifact."""

    def __init__(self, artifact: str) -> None:
        self.artifact = artifact
        self.findings: list[Finding] = []

    def add(self, rule: str, severity: str, message: str, location: str = "") -> None:
        self.findings.append(Finding(rule, severity, message, location))

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "warning"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def summary(self) -> str:
        verdict = "PASS" if self.ok else "FAIL"
        return (
            f"{verdict}  {self.artifact}  "
            f"({len(self.errors)} error(s), {len(self.warnings)} warning(s))"
        )


def split_csv(value: Any) -> list[str]:
    """Split a comma-delimited grant string into destinations.

    Grants are flat quoted strings because Obsidian cannot round-trip nested
    frontmatter properties. Comma-delimited lists parse trivially and survive
    every editor in the chain.
    """
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def validate(
    colophon: Colophon, grants: dict[str, Any] | None = None, artifact: str = "<artifact>"
) -> Report:
    """Run all conformance checks.

    Args:
        colophon: A parsed colophon region.
        grants: The ``metadata`` mapping from the producing skill's front matter.
            When omitted, route-authorization checks downgrade to warnings, since
            an ungranted route cannot be distinguished from an unknown grant.
        artifact: Label used in the report header.

    Returns:
        A :class:`Report`.
    """
    rpt = Report(artifact)

    if not colophon.blocks:
        rpt.add("C-001", "error", "no colophon region found at EOF")
        return rpt

    origin = colophon.origin

    # --- Structure -------------------------------------------------------
    if "colophon" not in origin:
        rpt.add("C-002", "error", "block 0 must declare a `colophon:` version key", "block 0")
    elif str(origin["colophon"]) != SPEC_VERSION:
        rpt.add(
            "C-002",
            "warning",
            f"declares colophon {origin['colophon']}; this validator implements {SPEC_VERSION}",
            "block 0",
        )

    if "run" not in origin and "skill" not in origin:
        rpt.add(
            "C-003", "error", "block 0 must carry `run:` (Type B) or `skill:` (Type A)", "block 0"
        )

    for blk in colophon.blocks[1:]:
        if "prior" not in blk.data:
            rpt.add(
                "C-010", "warning", "appended block carries no `prior:` seal", f"block {blk.index}"
            )

    # --- Chain -----------------------------------------------------------
    for result in chain.verify(colophon):
        if not result.ok:
            rpt.add(
                "C-011",
                "error",
                f"{result.field} does not match computed digest "
                f"(recorded {result.truncated_expected}\u2026, computed {result.actual[:6]}\u2026)",
                f"block {result.block_index}",
            )

    length_ok, actual, declared = chain.check_body_length(colophon)
    if not length_ok:
        rpt.add(
            "C-012",
            "error",
            f"content.bytes declares {declared} but body measures {actual}; artifact is truncated",
            "block 0",
        )

    # --- Routing authorization ------------------------------------------
    for block_index, kind, item in colophon.routed_items():
        loc = f"block {block_index} / {kind}"
        route = item.get("route")
        if not route:
            rpt.add("C-004", "error", f"`{kind}` item declares no `route:`", loc)
            continue
        grant_key = ROUTE_GRANTS[kind]
        if grants is None:
            rpt.add(
                "C-005",
                "warning",
                f"route `{route}` unverifiable: no front-matter grants supplied",
                loc,
            )
            continue
        allowed = split_csv(grants.get(grant_key))
        if not allowed:
            rpt.add(
                "C-005",
                "error",
                f"front matter grants no `{grant_key}`; route `{route}` is unauthorized",
                loc,
            )
        elif route not in allowed:
            rpt.add(
                "C-005",
                "error",
                f"route `{route}` is not a member of {grant_key} = {allowed}",
                loc,
            )

    # --- Payload-specific rules -----------------------------------------
    _validate_tasks(colophon, rpt)
    _validate_promotions(colophon, rpt)
    _validate_deliverables(colophon, rpt)
    _validate_hitl(colophon, grants, rpt)

    return rpt


def _validate_tasks(colophon: Colophon, rpt: Report) -> None:
    seen: dict[str, str] = {}
    for block_index, kind, item in colophon.routed_items():
        if kind != "tasks":
            continue
        loc = f"block {block_index} / tasks"
        if not item.get("action"):
            rpt.add("C-006", "error", "task carries no `action:`", loc)
        key = item.get("idempotency_key")
        if not key:
            rpt.add(
                "C-007",
                "error",
                "task carries no `idempotency_key:`; re-runs will flood the HITL queue",
                loc,
            )
        elif str(key) in seen:
            rpt.add("C-007", "error", f"duplicate idempotency_key `{key}` within one colophon", loc)
        else:
            seen[str(key)] = loc


def _validate_promotions(colophon: Colophon, rpt: Report) -> None:
    for block_index, kind, item in colophon.routed_items():
        if kind != "promote":
            continue
        loc = f"block {block_index} / promote"
        if item.get("requires_approval") is not True:
            rpt.add(
                "C-008",
                "error",
                "promotion blocks MUST set `requires_approval: true`; the ladder is human-gated",
                loc,
            )
        for i, cand in enumerate(item.get("candidates") or []):
            cloc = f"{loc}[{i}]"
            if not cand.get("working_name"):
                rpt.add("C-013", "error", "candidate carries no `working_name:`", cloc)
            for fld in ("from_ladder", "to_ladder"):
                level = cand.get(fld)
                if level and level not in LADDER_LEVELS:
                    rpt.add("C-014", "error", f"{fld} `{level}` is not a CORTEX ladder level", cloc)
            evidence = cand.get("evidence") or []
            reuse = cand.get("reuse_count")
            if reuse is not None and len(evidence) < int(reuse):
                rpt.add(
                    "C-015",
                    "warning",
                    f"reuse_count is {reuse} but only {len(evidence)} evidence "
                    "entries are attached",
                    cloc,
                )
            conf = cand.get("confidence")
            if conf is not None and not 0.0 <= float(conf) <= 1.0:
                rpt.add("C-016", "error", f"confidence {conf} is outside [0.0, 1.0]", cloc)


def _validate_deliverables(colophon: Colophon, rpt: Report) -> None:
    for block_index, kind, item in colophon.routed_items():
        if kind != "deliverables":
            continue
        loc = f"block {block_index} / deliverables"
        if not item.get("path"):
            rpt.add("C-017", "error", "deliverable carries no `path:`", loc)
        if not item.get("sha256"):
            rpt.add(
                "C-018", "error", "deliverable carries no `sha256:`; provenance is unbound", loc
            )
        tier = item.get("disclosure")
        if tier and tier not in DISCLOSURE_TIERS:
            rpt.add("C-019", "warning", f"disclosure tier `{tier}` is not a known tier", loc)


def _validate_hitl(colophon: Colophon, grants: dict[str, Any] | None, rpt: Report) -> None:
    """A skill cannot lower its own supervision level."""
    if not grants:
        return
    try:
        score = int(grants.get("hitl-score", 0))
    except (TypeError, ValueError):
        rpt.add("C-020", "warning", "hitl-score is not an integer", "front matter")
        return
    if score < 4:
        return
    for block_index, kind, item in colophon.routed_items():
        if item.get("requires_approval") is not True:
            rpt.add(
                "C-009",
                "error",
                f"hitl-score {score} forces `requires_approval: true` on every routed block",
                f"block {block_index} / {kind}",
            )


def validate_frontmatter(front: dict[str, Any]) -> Report:
    """Validate the producing skill's front matter as a capability grant.

    Args:
        front: The full parsed front-matter mapping, not just ``metadata``.

    Returns:
        A :class:`Report` covering top-level key legality and grant shape.
    """
    rpt = Report("<front matter>")
    for key in front:
        if key not in SPEC_ALLOWED_KEYS:
            rpt.add(
                "C-021",
                "error",
                f"`{key}` is not one of the six spec-allowed top-level keys; "
                "nest it under `metadata:`",
                "front matter",
            )
    meta = front.get("metadata") or {}
    if not isinstance(meta, dict):
        rpt.add("C-022", "error", "`metadata:` must be a mapping", "front matter")
        return rpt
    for key, value in meta.items():
        if isinstance(value, (dict, list)):
            rpt.add(
                "C-022",
                "error",
                f"metadata.{key} is nested; Obsidian cannot round-trip it. "
                "Use a quoted, comma-delimited string.",
                "front matter",
            )
    ladder = meta.get("ladder")
    if ladder and ladder not in LADDER_LEVELS:
        rpt.add("C-014", "error", f"ladder `{ladder}` is not a CORTEX ladder level", "front matter")
    if not any(k in meta for k in ROUTE_GRANTS.values()):
        rpt.add(
            "C-023",
            "warning",
            "front matter declares no `routes-*` grant; every routed block "
            "from this skill will quarantine",
            "front matter",
        )
    return rpt
