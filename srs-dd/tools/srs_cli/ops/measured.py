# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What was measured of a requirement, as the verification document records it.

    srs-dd/spec measured NFR-CORE-010 --says "90 ms wall clock at 500 records"

The row goes above the rows already there, newest first, and a measurement
retaken is a row of its own: the older one is what the newer is a change
from. What was measured, and how, is the caller's sentence — nothing here
composes it — and the day is the day of whoever ran the call unless `--on`
names another.
"""

# file implements: FR-SPEC-310

from __future__ import annotations

import argparse
import datetime
import re

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Voice
from srs_cli.read import check

SAYS = Voice("measured")
# The separator under the head of a table of exactly three columns, which is
# what the table of recorded measurements is: the other tables of this
# document hold two, so the table is found by its shape and never by the
# words of the heading above it, which are the project's own sentence.
RE_THREE_COLUMNS = re.compile(r"^\|\s*:?-{3,}:?\s*\|\s*:?-{3,}:?\s*\|\s*:?-{3,}:?\s*\|\s*$")
# The fewest segments a row of three cells leaves when it is split on the
# character the table is made of: the empty piece before its first bar, the
# three cells, and whatever stands after the last bar.
SEGMENTS = 5
# A row whose every cell is one italicised phrase: how a table that holds no
# measurement yet shows the shape of a row, in whatever language the project
# wrote it in. It is what the first measurement written takes the place of,
# and it is recognised by its shape because its words are the project's.
RE_PLACEHOLDER_CELL = re.compile(r"^\*[^*\s].*\*$")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# The character the table is made of, where it divides two cells rather than
# standing inside one: a sentence carrying it is written escaped, and a row
# counted by the raw character is a row this would stop recognising the
# moment such a sentence was written into it.
RE_BAR = re.compile(r"(?<!\\)\|")


class Row:
    """One line of a table of three columns: whether it is a row at all, and its shape."""

    def __init__(self, line: str) -> None:
        """That line, as the document holds it."""
        self.line = line

    def __repr__(self) -> str:
        """The first cell, which is what the row is about."""
        return f"Row({self.named})"

    @property
    def cells(self) -> list[str]:
        """The line divided where the table divides it, which is at a character no cell escaped."""
        return RE_BAR.split(self.line)

    @property
    def is_row(self) -> bool:
        """Whether the line is a row of three cells rather than prose or another table's row."""
        return self.line.startswith("|") and len(self.cells) == SEGMENTS

    @property
    def named(self) -> str:
        """What stands in its first cell, which is the requirement the measurement is of."""
        return self.cells[1].strip() if self.is_row else ""

    @property
    def shows_the_shape(self) -> bool:
        """Whether the row is the one a starter carries to show what a row looks like."""
        return self.is_row and all(RE_PLACEHOLDER_CELL.match(cell.strip()) for cell in self.cells[1:-1])


# implements: FR-SPEC-310
class Measurements:
    """The table of recorded measurements a project keeps, and the row one measurement takes in it."""

    def __init__(self, specification: check.Specification) -> None:
        """The specification a measurement is of, which is where the requirement it names is looked for."""
        self.specification = specification
        self.project = specification.project
        self.lines: list[str] = []

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose document was read."""
        return f"Measurements({self.project.root})"

    def records(self, named: str, says: str, on: str) -> Answer:
        """Write the measurement as a row, or refuse the call with nothing written."""
        document = self.project.verification
        wrong = self._refusal(named, says, on)
        if wrong is not None:
            return SAYS.refuses(wrong)
        self.lines = document.read_text(encoding="utf-8").split("\n")
        rows = self._rows()
        if not rows:
            return SAYS.refuses(
                f"{document.name} holds no table of recorded measurements, and the words "
                "of its heading are the project's, not this engine's"
            )
        shape = [index for index in rows if Row(self.lines[index]).shows_the_shape]
        written = self._row(named, says, on or self._today())
        if len(shape) == len(rows):
            # The table holds nothing but the rows a starter carries to show
            # the shape of one, and a document whose first measurement reads
            # `*what was measured, and how*` is worse than one nobody opened.
            self.lines[shape[0]] = written
            self.lines = [line for index, line in enumerate(self.lines) if index not in set(shape[1:])]
        else:
            # Above the rows already there: newest first, and the row below
            # is what this measurement is a change from.
            self.lines.insert(rows[0], written)
        document.write_text("\n".join(self.lines), encoding="utf-8")
        # implements: INV-SPEC-190
        # The requirement the measurement is of, not the document the row was
        # written into, as every other write of a specification answers.
        return Answer(text=f"{named.strip()} measured")
        # srs-end: INV-SPEC-190

    def _refusal(self, named: str, says: str, on: str) -> str | None:
        """What is wrong with the call, in the order a reader would find it out."""
        document = self.project.verification
        if not document.is_file():
            return f"this project keeps no {document.name} — a measurement goes in the document that says how"
        unaddressed = self._unaddressed(named)
        if unaddressed is not None:
            return unaddressed
        if not says.strip():
            return "a measurement with nothing said of it is the one cell this row exists for"
        if "\n" in says:
            return "what was measured takes one line: a row of a table cannot break across two"
        if on and not RE_DATE.match(on.strip()):
            return f"--on {on!r} is no day: a date is written as YYYY-MM-DD"
        return None

    def _unaddressed(self, named: str) -> str | None:
        """What is wrong with the requirement the call names, or None.

        Resolved here rather than left to the checker, which is what the
        operation that writes a decision leaves to it: nothing reads this
        table afterwards, so a number nobody wrote would stand in it for
        good. A question cannot be reached — its identifier is `Q-NNN`,
        which the grammar refuses — so what this finds is a requirement.
        """
        if not self.specification.configuration.in_text.fullmatch(named.strip()):
            return f"{named!r} is no identifier: a measurement is of one requirement, and one is <TYPE>-<AREA>-<NNN>"
        if not Addressed(named.strip(), self.specification).find():
            return f"no record {named.strip()}: a measurement is of a requirement this specification holds"
        return None

    def _rows(self) -> list[int]:
        """Where the rows of the first table of three columns stand, in the order the document keeps them.

        The table ends where its rows do: the prose a document carries under
        a table is not a row, and a row written after it would be read as
        prose by every renderer.
        """
        separator = next((index for index, line in enumerate(self.lines) if RE_THREE_COLUMNS.match(line)), None)
        if separator is None:
            return []
        held: list[int] = []
        for index in range(separator + 1, len(self.lines)):
            if not Row(self.lines[index]).is_row:
                break
            held.append(index)
        return held

    @staticmethod
    def _today() -> str:
        """The day of whoever ran the call, which is what a measurement is dated by."""
        return datetime.date.today().isoformat()  # noqa: DTZ011 — the day of whoever writes it

    @staticmethod
    def _row(named: str, says: str, on: str) -> str:
        """The three cells as one row, with the character the table is made of left to the table."""
        sentence = says.strip().replace("|", r"\|")
        return f"| {named.strip()} | {sentence} | {on.strip()} |"


# srs-end: FR-SPEC-310


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a flag on a reading, as the row of the suites
# table beside it is: there is no reading of this table to put a write beside,
# and the noun a person reaches for is the measurement they have just taken.
@operation
class Measured:
    """Write what was measured of a requirement into the verification document."""

    name = "measured"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The requirement, what was measured, and the day where it is not today's."""
        parser_.add_argument("identifier", metavar="ID", help="the requirement measured, e.g. NFR-CORE-010")
        parser_.add_argument("--says", required=True, metavar="TEXT", help="what was measured and how, in one line")
        parser_.add_argument("--on", default="", metavar="YYYY-MM-DD", help="the day, where it is not today")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write the row, or say why it was not written."""
        try:
            return Measurements(check.Specification()).records(args.identifier, args.says, args.on)
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
