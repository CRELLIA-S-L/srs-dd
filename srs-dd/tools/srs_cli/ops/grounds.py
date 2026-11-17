# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The grounds register: its checker, its citations, its blast radius and its page."""

from __future__ import annotations

import argparse
import datetime
import re

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.ops.base import Span, Voice, article
from srs_cli.read import grounds

SAYS = Voice("grounds")
# The table the row goes under, found by the one column only it has, and the
# heading the format declares for it — read from the layer's own declaration
# rather than spelled a second time here.
COLUMN = "verdict"
HEADING = grounds.NAMED_TABLES[COLUMN]
RE_ROW = re.compile(r"^\s*\|")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# What a cell of a measurement that is a quantity may be. Named for the
# shape rather than for the word "number", which is the identifier's
# grammar and belongs to the parser alone.
RE_DECIMAL = re.compile(r"^-?\d+(?:\.\d+)?$")


# implements: FR-GND-590
class Row:
    """One measurement as the evidence table holds it: five cells in the order the heading declares."""

    def __init__(self, cells: dict) -> None:
        """The cells as the call gave them, keyed by the column each belongs under."""
        self.cells = {key: (value or "").strip() for key, value in cells.items()}

    def __repr__(self) -> str:
        """The row, which is what a refusal about it names."""
        return f"Row({self.text})"

    @property
    def text(self) -> str:
        """The row as the table carries it."""
        return "| " + " | ".join(self.cells[column] for column in HEADING) + " |"

    def refusal(self) -> str | None:
        """What the format cannot hold in this row, or nothing.

        The shape and nothing else: whether a sample of that size can carry
        that verdict is the checker's reading, which computes the interval
        and says where a row crossed a threshold the sample does not support.
        """
        for column in HEADING:
            if not self.cells[column]:
                return f"a measurement carries every cell its table declares, and {column} is empty"
        if not RE_DATE.match(self.cells["date"]):
            return f"the date of a measurement is YYYY-MM-DD, and {self.cells['date']!r} is not"
        for column in ("value", "n"):
            if not RE_DECIMAL.match(self.cells[column]):
                return f"{column} of a measurement is a number, and {self.cells[column]!r} is not"
        if self.cells[COLUMN] not in grounds.VERDICTS:
            return (
                f"the verdict of a measurement is {' or '.join(grounds.VERDICTS)}, "
                f"and {self.cells[COLUMN]!r} is neither"
            )
        for column, cell in self.cells.items():
            if "|" in cell:
                return f"{column} carries the character the table is made of, which would split the row"
        return None


class Measured:
    """One call: the hypothesis the measurement belongs to, and the row it appends."""

    def __init__(self, identifier: str, row: Row) -> None:
        """That hypothesis, and that row."""
        self.identifier = identifier
        self.row = row
        self.register = grounds.Register()

    def __repr__(self) -> str:
        """The hypothesis, which is what the call addressed."""
        return f"Measured({self.identifier})"

    def answer(self) -> Answer:
        """The hypothesis the row was appended to, or the reason nothing was."""
        wrong = self.row.refusal()
        if wrong is not None:
            return SAYS.refuses(wrong)
        if not self.register.grounds.is_dir():
            return SAYS.refuses("this project keeps no grounds register: there is nothing to measure against")
        held = grounds.Records.read(self.register).held.get(self.identifier)
        if held is None:
            return SAYS.refuses(f"no record {self.identifier} in this register")
        if held.kind != "H":
            return SAYS.refuses(
                f"{self.identifier} is {article(grounds.KINDS[held.kind])} {grounds.KINDS[held.kind]} "
                "and evidence is a hypothesis's: "
                "a measurement is what a threshold is compared against"
            )
        where = self.register.root / held.where.split(":")[0]
        span = Span(where, self.identifier, grounds.RE_HEADING)
        lines = span.text()
        if lines is None or not span.replaced([*self._appended(lines), ""]):
            return SAYS.refuses(f"{self.identifier} stands under no heading this register can find")
        # implements: INV-SPEC-190
        # The hypothesis the measurement is about, not the file of the
        # register it was written into.
        return Answer(text=f"{self.identifier} measured")
        # srs-end: INV-SPEC-190

    def _appended(self, lines: list[str]) -> list[str]:
        """The record's lines with the row under the table it carries, or under a table opened for it.

        The table is found the way every reading of this register finds it —
        by the one column only it has — and the row goes after the last row
        already there, because a measurement is appended and the one before
        it is what it is a change from.
        """
        at = self._table(lines)
        if at is None:
            return [*lines, "", "| " + " | ".join(HEADING) + " |", "|" + "---|" * len(HEADING), self.row.text]
        end = at
        while end + 1 < len(lines) and RE_ROW.match(lines[end + 1]):
            end += 1
        return [*lines[: end + 1], self.row.text, *lines[end + 1 :]]

    @staticmethod
    def _table(lines: list[str]) -> int | None:
        """Where the evidence table's heading stands among those lines, or nothing."""
        for index, line in enumerate(lines):
            if RE_ROW.match(line) and COLUMN in [cell.strip() for cell in line.strip().strip("|").split("|")]:
                return index
        return None


# srs-end: FR-GND-590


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
        # implements: FR-GND-590
        # The one write this layer permits, as a flag on its own noun: what a
        # record says stays its author's, and a measurement is data.
        parser.add_argument("--measured", metavar="H-NNN", help="append a measurement to that hypothesis")
        parser.add_argument("--value", help="with --measured: what was measured")
        parser.add_argument("--sample", metavar="N", help="with --measured: how many it was measured over")
        parser.add_argument(
            "--verdict", metavar="WORD", help="with --measured: supported or refuted, against the threshold"
        )
        parser.add_argument("--by", metavar="WHO", help="with --measured: who or what measured it")
        parser.add_argument("--on", metavar="YYYY-MM-DD", help="with --measured: the day, today where none is given")
        # srs-end: FR-GND-590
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
        if args.measured:
            return Measured(args.measured, cls.row(args)).answer()
        register = grounds.Grounds()
        if args.cite:
            return reported(register.citations(args.cite))
        if args.blast:
            return reported(register.staked(args.blast))
        return reported(register.report(write=not args.no_write, strict=args.strict, html=args.html, link=args.link))

    @staticmethod
    def row(args: argparse.Namespace) -> Row:
        """The measurement the call carried, with the day of whoever ran it where the call gave none."""
        today = datetime.date.today().isoformat()  # noqa: DTZ011 — the day of whoever measures it
        return Row(
            {
                "date": args.on or today,
                "value": args.value,
                "n": args.sample,
                "verdict": args.verdict,
                "by": args.by,
            }
        )


# srs-end: FR-DB-020, FR-DB-040
