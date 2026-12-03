# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What one file of a project's checks covers, as the verification document records it."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.ops.base.covers import Row
from srs_cli.read import check

SAYS = Voice("suite")


# implements: FR-SPEC-190
class Table:
    """The rows of a project's verification document that each name a file of its checks."""

    def __init__(self, project: check.Project) -> None:
        """The project whose verification document a row is written into."""
        self.project = project
        self.lines: list[str] = []
        self.roots: list[str] = []

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose document was read."""
        return f"Table({self.project.root})"

    def describes(self, named: str, said: str) -> Answer:
        """Write what that file covers as a row, or refuse the call with nothing written.

        Everything the call carried is judged before the document is opened
        for writing: a row naming a file the project does not keep is a
        document its own gate refuses afterwards, which costs more than this
        refusal.
        """
        declared = check.Configuration.load(self.project).test_roots
        # A root is a directory, and a project may write one as `tests` or as
        # `tests/`: the rest of the engine joins a path onto it and cannot
        # tell the two apart, so neither does the prefix this reads a row by.
        self.roots = [root.rstrip("/") for root in declared]
        wrong = self._refusal(named, said)
        if wrong is not None:
            return SAYS.refuses(wrong)
        document = self.project.verification
        self.lines = document.read_text(encoding="utf-8").split("\n")
        rows = self._rows()
        if not rows:
            return SAYS.refuses(
                f"{document.name} holds no table of what a file of checks covers, "
                "and the words of its heading are the project's, not this engine's"
            )
        standing = [index for index in rows if Row(self.lines[index]).named == named]
        # implements: FR-SPEC-195
        shape = [index for index in rows if Row(self.lines[index]).shows_the_shape]
        if standing:
            self.lines[standing[0]] = self._row(named, said)
        elif len(shape) == len(rows):
            # The table holds nothing but the rows a starter carries to show
            # the shape of one, and a document whose first check reads
            # `*a file of checks*` is worse than one nobody opened. Only
            # while nothing else stands there: afterwards a row of that shape
            # is somebody's own entry.
            self.lines[shape[0]] = self._row(named, said)
            self.lines = [line for index, line in enumerate(self.lines) if index not in set(shape[1:])]
        else:
            self.lines.insert(rows[-1] + 1, self._row(named, said))
        # srs-end: FR-SPEC-195
        document.write_text("\n".join(self.lines), encoding="utf-8")
        # The file the caller named, not the document the row was written
        # into, as every other write of a specification answers.
        return Answer(text=f"{named} described")

    def _refusal(self, named: str, said: str) -> str | None:
        """What is wrong with the call, in the order a reader would find it out."""
        if not self.project.verification.is_file():
            return f"this project keeps no {self.project.verification.name}"
        if not any(named.startswith(f"{root}/") for root in self.roots):
            return f"{named} is under none of the directories this project keeps its checks in: {', '.join(self.roots)}"
        if not (self.project.root / named).is_file():
            return f"{named} is not a file of this project"
        if not said.strip():
            return "--covers says what that file covers and must not be empty"
        # A cell of a table is one line. A sentence carrying a break would be
        # written as two, the second of them no row, and the document would
        # render broken while its own gate — which reads whether the cell
        # holds anything — went on passing it.
        if "\n" in said:
            return "--covers takes one line, and the sentence given breaks across two"
        return None

    def _rows(self) -> list[int]:
        """Where the rows of that one table stand, in the order the document keeps them.

        The table is found by what its rows hold rather than by the words
        above it: a project writes its specification in the language its
        lexicon declares, so the heading over this table is that project's
        sentence and matching it would be matching the framework's own.
        """
        return [
            index
            for index, line in enumerate(self.lines)
            if line.startswith("|")
            # implements: FR-SPEC-195
            # The row a starter carries to show the shape of one is a row of
            # this table as well: without it a project as the installer left
            # it holds no table either operation can find, and its first
            # check would be refused.
            and (Row(line).shows_the_shape or any(Row(line).named.startswith(f"{root}/") for root in self.roots))
            # srs-end: FR-SPEC-195
        ]

    @staticmethod
    def _row(named: str, said: str) -> str:
        """The pair as one row, with the character the table is made of left to the table."""
        sentence = said.strip().replace("|", r"\|")
        return f"| `{named}` | {sentence} |"


# srs-end: FR-SPEC-190


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a flag on a reading, as the declaration of an
# area is: there is no reading of this table to put a write beside, and the
# noun a person reaches for is the file of checks they have just extended.
@operation
class Suite:
    """Record what one file of this project's checks covers."""

    name = "suite"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The file of checks, and the sentence saying what it covers."""
        parser_.add_argument("path", metavar="PATH", help="a file of checks, e.g. tests/new-smoke.sh")
        parser_.add_argument(
            "--covers",
            metavar="TEXT",
            required=True,
            help="the sentence saying what that file covers",
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write what that file covers into the verification document."""
        try:
            return Table(check.HERE).describes(args.path, args.covers)
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
