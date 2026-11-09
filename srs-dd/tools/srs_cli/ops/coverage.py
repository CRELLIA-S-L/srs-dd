# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gaps: what is realized with no tests, what is built against a draft, what nothing describes."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# The report a listing cannot be narrowed into: its sections are computed
# against each other — a requirement without tests, a draft with code, a code
# file no requirement names — and none of them is a filter over a status.
@operation
class Coverage:
    """Print the gaps: requirements without tests, drafts with code, code outside the specification."""

    name = "coverage"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Which fields of each record the answer carries; there is nothing else to narrow here."""
        # implements: FR-VIEW-460
        parser.add_argument(
            "--fields",
            metavar="NAMES",
            default="",
            help="the fields of each record to print, comma-separated; --fields=+name adds one and --fields=-name drops one",
        )
        # srs-end: FR-VIEW-460

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the gaps."""
        return view.answered(cls.shown, args.fields)

    @staticmethod
    def shown(terminal: view.Terminal) -> None:
        """A problem in the specification first, then every gap the reading holds."""
        terminal.problems()
        terminal.coverage()


# srs-end: FR-DB-020, FR-DB-040
