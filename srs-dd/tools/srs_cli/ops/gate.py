# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gate: what the pre-commit hook and the pipeline run."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# The gate's own text is three words long and the reports a reader needs are
# the checkers'. It was a child of this process for exactly that reason, and
# the reason went when the three checkers became callable: the gate asks each
# of them for its report now, so its answer carries all of it (ADR-0080).
@operation
class Gate:
    """Run the checkers and compare every generated file with what git holds."""

    name = "gate"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """What is compared, and what a warning is worth."""
        parser.add_argument("--staged", action="store_true", help="and what the staged files are staked on")
        parser.add_argument("--strict", action="store_true", help="a warning fails the checkers too")

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the gate for its verdict and everything the checkers said on the way."""
        return computed("srs_gate", "report", staged=args.staged, strict=args.strict)


# srs-end: FR-DB-020, FR-DB-040
