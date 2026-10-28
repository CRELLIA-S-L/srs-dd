# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification's own checker, and the matrix it regenerates."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# One verb for the checker, with the checker's own two switches: it is one
# answer — whether the specification holds together — and the switches say
# what it may write and how it prices a warning.
@operation
class Check:
    """Check the specification and regenerate the traceability matrix."""

    name = "check"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Whether the matrix may be rewritten, and what a warning is worth."""
        parser.add_argument("--no-write", action="store_true", help="check only; the matrix is left as it is")
        parser.add_argument("--strict", action="store_true", help="a warning fails the check as an error does")

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the checker for its report, with the two switches as arguments."""
        return computed("srs_check", "report", write=not args.no_write, strict=args.strict)


# srs-end: FR-DB-020, FR-DB-040
