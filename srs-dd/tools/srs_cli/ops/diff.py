# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the specification gained, lost and changed since a revision."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# The revision is a word of the call rather than the value of a flag: the
# comparison is what the operation is for, and an operation whose one
# argument is optional would have a default nobody agreed on.
@operation
class Diff:
    """Compare the working tree against a revision or a baseline."""

    name = "diff"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The revision to compare against; a baseline version is one."""
        parser.add_argument("revision", metavar="REV", help="a git revision, or a baseline by version (1.2.0)")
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
        """Compare the working tree against the revision the call named."""
        return view.answered(lambda terminal: cls.shown(terminal, args.revision), args.fields)

    @staticmethod
    def shown(terminal: view.Terminal, revision: str) -> None:
        """The comparison, computed before anything is said: a revision nothing holds is a refusal."""
        difference = view.compared(terminal.reading, revision)
        terminal.problems()
        terminal.comparison(difference)


# srs-end: FR-DB-020, FR-DB-040
