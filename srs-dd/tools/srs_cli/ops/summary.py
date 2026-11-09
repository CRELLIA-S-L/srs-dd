# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification at a glance: the counts, the areas and every requirement."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# The viewer's default answer, which is three readings in one — how many
# requirements of each status, what the specification is divided into, and
# the whole listing. No filters: narrowing is what `list` is for, and a
# summary of a tenth of a specification is a listing with a header on it.
@operation
class Summary:
    """Print the counts, the areas and every requirement."""

    name = "summary"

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
        """Project the whole reading."""
        return view.answered(lambda terminal: terminal.summary(), args.fields)


# srs-end: FR-DB-020, FR-DB-040
