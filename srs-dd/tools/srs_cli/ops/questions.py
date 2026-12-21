# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the project has not settled yet, and what it has.

    srs-dd/spec questions
    srs-dd/spec questions --status open

A line per question, in the form a citation takes: the identifier is what the
next call carries, and the whole record is one `show` away. The settled ones
stand beside the open ones, because a settled question keeps its number and
is still read by it.
"""

# file implements: FR-VIEW-510

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# A noun of its own rather than a narrowing of the listing: that one answers
# about requirements, and every filter it carries — an area, a code path, a
# verification method — is a field a question does not have.
@operation
class Questions:
    """Print the questions this project holds, open and settled alike."""

    name = "questions"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The status to narrow to, where the call came with one question rather than all of them."""
        parser_.add_argument("--status", metavar="WORD", default="", help="only the questions of that status")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the questions, narrowed where the call narrowed them."""

        def shown(terminal: view.Terminal) -> None:
            """A problem in the specification first, as every terminal reading says it, then the questions."""
            terminal.problems()
            terminal.questions(args.status)

        return view.answered(shown)


# srs-end: FR-DB-020, FR-DB-040
