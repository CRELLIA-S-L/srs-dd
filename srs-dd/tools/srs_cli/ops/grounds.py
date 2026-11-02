# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The grounds register: its checker, its citations, its blast radius and its page."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.read import grounds


# implements: FR-DB-020, FR-DB-040
# The register is one verb and not four, because every reading here is of the
# same optional layer: a project without a `grounds/` directory has none of
# them, and the `Register` says so once.
#
# What the register is made of is `srs_cli.read.grounds`, a module of the engine
# rather than of this plugin, and it is imported at the top as the core's
# plugins import theirs. A project that declined the register carries neither
# this plugin nor that module (ADR-0093), so the two are never apart; where a
# refresh left them apart, the import fails and the loader reports this module
# as one that would not load, which is the third exit code and a sentence,
# rather than a refusal this plugin composes (ADR-0094).
@operation
class Grounds:
    """Check the grounds register, name its records, or print its dashboard."""

    name = "grounds"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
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

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Ask the register's checker for the reading the call asked for.

        One call per reading rather than one with every argument: the three
        answer different questions, and a citation does not read the
        configuration a check prices its findings by.
        """
        register = grounds.Grounds()
        if args.cite:
            return reported(register.citations(args.cite))
        if args.blast:
            return reported(register.staked(args.blast))
        return reported(register.report(write=not args.no_write, strict=args.strict, html=args.html, link=args.link))


# srs-end: FR-DB-020, FR-DB-040
