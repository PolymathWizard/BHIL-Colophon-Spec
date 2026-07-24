"""BHIL Colophon — reference implementation of the end-matter specification.

The colophon is an append-only trailing metadata block for ``SKILL.md`` files
and the artifacts they produce. Front matter is a promise; end matter is a
receipt.

Public surface:

- :func:`bhil_colophon.parser.parse_file` — read a colophon region
- :func:`bhil_colophon.chain.verify` — verify the hash chain
- :func:`bhil_colophon.validator.validate` — check conformance requirements
- :class:`bhil_colophon.router.Router` — enforce grants and HITL gating
"""

from .chain import seal_next, verify
from .parser import Block, Colophon, ColophonParseError, parse_file, parse_text
from .router import Router, RoutingResult
from .validator import SPEC_VERSION, Report, validate, validate_frontmatter

__version__ = "0.2.0"
__spec_version__ = SPEC_VERSION

__all__ = [
    "Block",
    "Colophon",
    "ColophonParseError",
    "Report",
    "Router",
    "RoutingResult",
    "SPEC_VERSION",
    "__spec_version__",
    "__version__",
    "parse_file",
    "parse_text",
    "seal_next",
    "validate",
    "validate_frontmatter",
    "verify",
]
