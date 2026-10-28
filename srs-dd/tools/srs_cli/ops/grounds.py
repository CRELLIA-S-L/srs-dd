# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The grounds register: its checker, its citations, its blast radius and its page."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation, switches


# implements: FR-DB-020, FR-DB-040
# The register is one verb and not four, because every reading here is of the
# same optional layer: a project without a `grounds/` directory has none of
# them, and the tool says so once.
@operation
class Grounds:
    """Check the grounds register, name its records, or print its dashboard."""

    name = "grounds"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """The check, the page, and the two readings that take a list."""
        parser.add_argument("--no-write", action="store_true", help="check only; the dashboard is left as it is")
        parser.add_argument("--strict", action="store_true", help="a warning fails the check as an error does")
        parser.add_argument("--html", action="store_true", help="print the dashboard as one page")
        parser.add_argument("--link", metavar="PAGE,…", help="with --html: the published pages beside it")
        # The two that take a list are exclusive because the tool reads each
        # of them as the rest of the line: both in one call would hand the
        # second reading the words of the first.
        reading = parser.add_mutually_exclusive_group()
        reading.add_argument("--cite", nargs="+", metavar="ID", help="name these records as a person is told them")
        reading.add_argument(
            "--blast", nargs="+", metavar="PATH", help="what the requirements behind these files are staked on"
        )

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the register's checker the reading the call asked for."""
        call = switches(args, "no-write", "strict", "html")
        if args.link:
            call += ["--link", args.link]
        # Last, both of them: the tool takes everything after the flag.
        if args.cite:
            call += ["--cite", *args.cite]
        if args.blast:
            call += ["--blast", *args.blast]
        return delegate("srs_grounds", call)


# srs-end: FR-DB-020, FR-DB-040
