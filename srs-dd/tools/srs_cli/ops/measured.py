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

A requirement verified by test is refused. A suite is what asserts such a
requirement, so a row here would establish nothing whatever the sentence in
it reads, and a figure that settled a design belongs in the decision it
settled. The rows of one already written are taken back out by the operation
that clears them.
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
# Where a figure that settled a design is recorded instead, and the two calls
# a refusal sends the reader to: a decision of its own, or the section of the
# decision that figure settled, where one is already written.
RECORDED_BY = "srs-dd/spec decide"
REWRITTEN_BY = "srs-dd/spec rewrite"
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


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
        recorded = check.Recorded(self.lines)
        head = recorded.head()
        if head is None:
            return SAYS.refuses(
                f"{document.name} holds no table of recorded measurements, and the words "
                "of its heading are the project's, not this engine's"
            )
        # The table and its rows are two questions: one holding no row is
        # still the table, and the operation that takes the last row out
        # leaves exactly that.
        rows = recorded.rows()
        shape = [index for index in rows if check.Row(self.lines[index]).shows_the_shape]
        written = self._row(named, says, on or self._today())
        if shape and len(shape) == len(rows):
            # The table holds nothing but the rows a starter carries to show
            # the shape of one, and a document whose first measurement reads
            # `*what was measured, and how*` is worse than one nobody opened.
            self.lines[shape[0]] = written
            self.lines = [line for index, line in enumerate(self.lines) if index not in set(shape[1:])]
        else:
            # Above the rows already there: newest first, and the row below
            # is what this measurement is a change from. Where there are
            # none, directly under the head, which is the same place.
            self.lines.insert(rows[0] if rows else head + 1, written)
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
        operation that writes a decision leaves to it. The rule that reads
        this table reads the method of the requirement a row names and says
        nothing about a row it cannot resolve, so a number nobody wrote
        would stand in the table unremarked. A question cannot be reached —
        its identifier is `Q-NNN`, which the grammar refuses — so what this
        finds is a requirement.
        """
        if not self.specification.configuration.in_text.fullmatch(named.strip()):
            return f"{named!r} is no identifier: a measurement is of one requirement, and one is <TYPE>-<AREA>-<NNN>"
        addressed = Addressed(named.strip(), self.specification)
        if not addressed.find():
            return f"no record {named.strip()}: a measurement is of a requirement this specification holds"
        # implements: FR-SPEC-320
        # The method, off the record this call has just resolved, and nothing
        # of what the caller said: a requirement a suite asserts has its
        # conformance from that suite, so a row here would establish nothing
        # whatever the sentence in it reads. The boundary is the one a
        # machine can draw — a figure that settled a design recorded against
        # a requirement the document does verify is not separable from
        # evidence by anything but somebody reading it.
        if addressed.record is not None and addressed.record.asserted:
            return (
                f"{named.strip()} is verified by test, and a suite is what asserts it: this table records "
                f"what was measured of a requirement verified by demonstration, inspection or analysis, and "
                f"a figure that settled a design belongs in the decision it settled — {RECORDED_BY}, or "
                f"{REWRITTEN_BY} into the decision already written"
            )
        # srs-end: FR-SPEC-320
        return None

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
