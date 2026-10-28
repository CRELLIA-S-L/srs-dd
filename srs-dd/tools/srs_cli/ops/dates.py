# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The date each requirement was written, taken from the history and written into the block."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# The one operation here that writes requirement blocks, which is why the
# tool behind it is run by a person and never by a gate: the dry run is a
# switch and not the default, because the migration is the reason it exists.
@operation
class Dates:
    """Write into each undated requirement the date its identifier first appeared."""

    name = "dates"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Whether the dates are written or only said."""
        parser.add_argument("--dry-run", action="store_true", help="say what would be written and write nothing")

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the tool for its report and answer with it."""
        return computed("srs_dates", "report", dry_run=args.dry_run)


# srs-end: FR-DB-020, FR-DB-040
