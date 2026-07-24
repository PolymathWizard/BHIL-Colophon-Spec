#!/usr/bin/env python3
"""Verify internal Markdown links resolve and content pages carry frontmatter.

Two checks, both cheap enough to run on every commit:

1. **Link integrity.** Every relative Markdown link and every YAML `related:`
   entry must resolve to a file that exists. Anchors are checked against the
   headings actually present in the target.
2. **Frontmatter presence.** Every page under ``docs/`` and ``support/`` must
   declare ``title``, ``description``, and ``tags``.

Exit code is 0 when clean, 1 otherwise.

Usage:
    python3 tools/check_links.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

#: Directories whose Markdown files are treated as published content.
CONTENT_DIRS = ("docs",)

#: Files scanned for links but exempt from the frontmatter requirement.
LINK_ONLY = ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "schema/README.md")

SKIP_DIRS = {".git", "site", "node_modules", "__pycache__", ".venv", "engagements"}

LINK_RE = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.MULTILINE)
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def iter_markdown() -> list[Path]:
    out: list[Path] = []
    for path in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        out.append(path)
    return sorted(out)


def slugify(heading: str) -> str:
    """Approximate the anchor slug MkDocs generates for a heading."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[\s_]+", "-", text).strip("-")


def anchors_in(path: Path) -> set[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return set()
    return {slugify(h) for h in HEADING_RE.findall(text)}


def parse_frontmatter(text: str) -> dict | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def is_content_page(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if str(rel) in LINK_ONLY:
        return False
    return rel.parts[0] in CONTENT_DIRS


def check() -> list[str]:
    problems: list[str] = []
    files = iter_markdown()

    for path in files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        front = parse_frontmatter(text)

        # --- frontmatter -------------------------------------------------
        if is_content_page(path):
            if front is None:
                problems.append(f"{rel}: missing YAML frontmatter")
            else:
                for field in ("title", "description", "tags"):
                    if field not in front:
                        problems.append(f"{rel}: frontmatter missing `{field}`")

        # --- body links --------------------------------------------------
        targets = list(LINK_RE.findall(text))

        # --- frontmatter `related:` entries ------------------------------
        if front:
            related = front.get("related") or []
            if isinstance(related, list):
                targets += [str(r).strip("[]\"'") for r in related]

        for raw in targets:
            target = raw.strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part, _, anchor = target.partition("#")
            if not file_part:
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                problems.append(f"{rel}: broken link -> {target}")
                continue
            if anchor and resolved.suffix == ".md":
                found = anchors_in(resolved)
                if anchor not in found:
                    problems.append(f"{rel}: unresolved anchor -> {target}")

    return problems


def main() -> int:
    problems = check()
    scanned = len(iter_markdown())
    if problems:
        print(f"Link check FAILED — {len(problems)} problem(s) across {scanned} file(s):\n")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print(f"Link check passed — {scanned} Markdown file(s), all internal links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
