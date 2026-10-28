# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gate: what the pre-commit hook and the pipeline run."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, operation, spawn, switches


# implements: FR-DB-020, FR-DB-040
# The one operation whose answer is written by programs it runs rather than
# by itself: the gate calls the checkers as children, which inherit the
# terminal and not this process's streams, so a delegated gate answers with
# its own two lines and leaves the checkers' reports out of both forms of the
# answer. Run as a child of its own, the whole of it is captured.
@operation
class Gate:
    """Run the checkers and compare every generated file with what git holds."""

    name = "gate"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """What is compared, and what a warning is worth."""
        parser.add_argument("--staged", action="store_true", help="and what the staged files are staked on")
        parser.add_argument("--strict", action="store_true", help="a warning fails the checkers too")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the gate its two switches and keep everything it and its children printed."""
        return spawn("srs_gate", switches(args, "staged", "strict"))


# srs-end: FR-DB-020, FR-DB-040
