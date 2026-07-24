"""Command-line interface for the BHIL Colophon reference tools.

Five subcommands, each mapping to a stage of the lifecycle:

``validate``
    Check artifacts against the numbered conformance requirements.
``route``
    Run the reference router and report dispatch decisions.
``seal``
    Print the ``prior`` digest that a newly appended block must carry.
``extract``
    Lift the latest colophon into flat frontmatter for the UMR sidecar, so
    Dataview can see it.
``stamp``
    Print the branded footer stamp for a binary deliverable.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from . import chain
from .parser import ColophonParseError, parse_file
from .router import Router
from .validator import validate, validate_frontmatter

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_USAGE = 2


def _load_grants(path: str | None) -> dict[str, Any] | None:
    """Load a grant mapping from a skill file or a bare YAML grant document."""
    if not path:
        return None
    text = Path(path).read_text(encoding="utf-8")
    if text.lstrip().startswith("---"):
        parts = text.split("---", 2)
        text = parts[1] if len(parts) >= 3 else text
    data = yaml.safe_load(text) or {}
    if not isinstance(data, dict):
        return None
    meta = data.get("metadata")
    return meta if isinstance(meta, dict) else data


def cmd_validate(args: argparse.Namespace) -> int:
    grants = _load_grants(args.grants)
    failed = False

    if args.grants:
        text = Path(args.grants).read_text(encoding="utf-8")
        front = text.split("---", 2)[1] if text.lstrip().startswith("---") else text
        fm_report = validate_frontmatter(yaml.safe_load(front) or {})
        if fm_report.findings:
            print(fm_report.summary())
            for finding in fm_report.findings:
                print(f"  {finding}")
        failed = failed or not fm_report.ok

    for path in args.artifacts:
        try:
            colophon = parse_file(path)
        except ColophonParseError as exc:
            print(f"FAIL  {path}  (unparseable: {exc})")
            failed = True
            continue
        report = validate(colophon, grants=grants, artifact=path)
        print(report.summary())
        for finding in report.findings:
            print(f"  {finding}")
        failed = failed or not report.ok

    return EXIT_FAIL if failed else EXIT_OK


def cmd_route(args: argparse.Namespace) -> int:
    grants = _load_grants(args.grants)
    if grants is None:
        print(
            "error: --grants is required; the router cannot invent a destination", file=sys.stderr
        )
        return EXIT_USAGE

    colophon = parse_file(args.artifact)
    router = Router(grants, dry_run=args.dry_run)
    result = router.route(colophon)

    print(f"run: {colophon.run_id or '(none)'}   profile: {colophon.profile}")
    print(f"hitl floor active: {router.hitl_floor}")
    print("-" * 64)
    for decision in result.decisions:
        print(f"  {decision}")
    print("-" * 64)
    print(result.summary())

    return EXIT_FAIL if result.quarantined else EXIT_OK


def cmd_seal(args: argparse.Namespace) -> int:
    colophon = parse_file(args.artifact)
    digest = chain.seal_next(colophon)
    print(f"prior: {digest}")
    if args.verbose:
        print(f"body bytes: {colophon.body_end}")
        print(f"body sha256: {chain.compute_body_digest(colophon)}")
        print(f"blocks present: {len(colophon.blocks)}")
    return EXIT_OK


def cmd_extract(args: argparse.Namespace) -> int:
    """Project the latest colophon into flat frontmatter for Dataview.

    Dataview reads front matter only; end matter is invisible to it. The
    colophon stays the append-only source of truth, and the sidecar is a
    regenerable projection for querying.
    """
    colophon = parse_file(args.artifact)
    flat: dict[str, str] = {}

    def flatten(prefix: str, value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                flatten(f"{prefix}-{k}" if prefix else str(k), v)
        elif isinstance(value, list):
            if value and all(not isinstance(i, (dict, list)) for i in value):
                flat[prefix] = ", ".join(str(i) for i in value)
        else:
            flat[prefix] = str(value)

    for blk in colophon.blocks:
        flatten("", blk.data)

    # Surface the productization metrics Dataview queries against.
    for _bi, kind, item in colophon.routed_items():
        if kind == "promote":
            for cand in item.get("candidates") or []:
                flat["working-name"] = str(cand.get("working_name", ""))
                flat["reuse-count"] = str(cand.get("reuse_count", ""))
                flat["confidence"] = str(cand.get("confidence", ""))
                flat["ladder"] = str(cand.get("to_ladder", ""))
                flat["proposed-owner"] = str(cand.get("proposed_owner", ""))

    if args.json:
        print(json.dumps(flat, indent=2, sort_keys=True))
    else:
        print("---")
        for key in sorted(flat):
            print(f'{key}: "{flat[key]}"')
        print("---")
    return EXIT_OK


def cmd_stamp(args: argparse.Namespace) -> int:
    colophon = parse_file(args.artifact)
    digest = chain.compute_body_digest(colophon)
    print(chain.footer_stamp(colophon.run_id or "RUN-UNKNOWN", digest))
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="colophon",
        description="Reference tools for the BHIL Colophon end-matter specification.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="check artifacts against conformance requirements")
    p_validate.add_argument("artifacts", nargs="+")
    p_validate.add_argument("--grants", help="path to the producing SKILL.md or a grant YAML file")
    p_validate.set_defaults(func=cmd_validate)

    p_route = sub.add_parser("route", help="run the reference router over an artifact")
    p_route.add_argument("artifact")
    p_route.add_argument(
        "--grants", required=True, help="path to the producing SKILL.md or grant YAML"
    )
    p_route.add_argument("--dry-run", action="store_true", help="decide but do not invoke handlers")
    p_route.set_defaults(func=cmd_route)

    p_seal = sub.add_parser("seal", help="print the prior digest for the next appended block")
    p_seal.add_argument("artifact")
    p_seal.add_argument("-v", "--verbose", action="store_true")
    p_seal.set_defaults(func=cmd_seal)

    p_extract = sub.add_parser(
        "extract", help="project the colophon into flat frontmatter for Dataview"
    )
    p_extract.add_argument("artifact")
    p_extract.add_argument("--json", action="store_true")
    p_extract.set_defaults(func=cmd_extract)

    p_stamp = sub.add_parser("stamp", help="print the BHIL branded footer stamp for a deliverable")
    p_stamp.add_argument("artifact")
    p_stamp.set_defaults(func=cmd_stamp)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ColophonParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_FAIL
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
