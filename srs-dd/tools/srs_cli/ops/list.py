# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The requirements a set of filters selects, and what each one obliges."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import FILTERS
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# One verb, and the filters narrow together: the viewer takes them in one
# call and intersects them, so a verb per filter would both multiply the
# operations and lose the only way to ask a narrow question.
@operation
class List:
    """List the requirements the filters select."""

    name = "list"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Every filter the listing narrows by, and whether the statements come with it."""
        for narrowing in FILTERS:
            narrowing.declare(parser)
        parser.add_argument(
            "--statements", action="store_true", help="print what each requirement obliges beneath its line"
        )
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
        """Project the requirements the call's filters select."""
        # A filter nobody gave is its own absence: the reading takes all six
        # and narrows by the ones that are there, which is what it did when
        # they were flags.
        return view.answered(lambda terminal: terminal.selection(args), args.fields)


# srs-end: FR-DB-020, FR-DB-040
