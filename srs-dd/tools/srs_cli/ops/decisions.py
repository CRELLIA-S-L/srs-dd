# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What this project has decided, as a journal.

    srs-dd/spec decisions
    srs-dd/spec decisions --status accepted

A line per decision, in the form a citation takes, ordered by number — which
is the order they were decided in. The status is printed as the project wrote
it, in whatever language that is, and is never translated.
"""

# file implements: FR-VIEW-520

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# A noun of its own, beside the operation that writes one: the journal was
# read by listing a directory until this, which is the one index it had.
@operation
class Decisions:
    """Print the decisions this project recorded."""

    name = "decisions"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The status to narrow to, in the project's own word for it."""
        parser_.add_argument("--status", metavar="WORD", default="", help="only the decisions of that status")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the journal, narrowed where the call narrowed it."""

        def shown(terminal: view.Terminal) -> None:
            """A problem in the specification first, as every terminal reading says it, then the journal."""
            terminal.problems()
            terminal.journal(args.status)

        return view.answered(shown)


# srs-end: FR-DB-020, FR-DB-040
