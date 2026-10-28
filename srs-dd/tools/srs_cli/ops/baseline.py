# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The row that freezes the specification at a version."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# One verb over two tools, because the answer is the same row: the writer
# runs the checker and records it, and the viewer computes it and records
# nothing. Neither commits, and neither tags.
@operation
class Baseline:
    """Write the row that freezes the specification, or compute it and write nothing."""

    name = "baseline"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """The version, its date, and which of the two ways of not writing is wanted."""
        parser.add_argument("version", metavar="X.Y.Z", help="the baseline, e.g. 1.2.0")
        parser.add_argument("--date", metavar="YYYY-MM-DD", help="the baseline's date; today where it is left out")
        quiet = parser.add_mutually_exclusive_group()
        quiet.add_argument("--dry-run", action="store_true", help="run the checker, print the row, write nothing")
        quiet.add_argument("--row", action="store_true", help="compute the row alone, without running the checker")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the version to whichever of the two computes the row the call asked for."""
        if args.row:
            # The row alone is the viewer's reading: it computes one from the
            # specification in front of it and runs no checker to do it.
            return computed("srs_view", "baseline", version=args.version, date=args.date)
        return computed("srs_baseline", "report", version=args.version, date=args.date, dry_run=args.dry_run)


# srs-end: FR-DB-020, FR-DB-040
