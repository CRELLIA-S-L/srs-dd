# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write what a term means into the project's glossary.

    srs-dd/spec define Target --means "A project SRS-DD is installed into"

The pair becomes a row of the glossary's table of terms, replacing the
meaning that term already has there and leaving every other row where it
stood. A term the glossary does not hold yet is appended where the table
ends, because the order of a glossary is thematic and not computable.

The table is found by its shape — two cells under a separator of two
columns — and never by the words above it: every heading in that file is the
project's own, in whatever language its lexicon defines.
"""

# file implements: FR-SPEC-220

from __future__ import annotations

import argparse
import re

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check

SAYS = Voice("define")
# The separator under the head of a table of exactly two columns, which is
# what a glossary's table is: a wider table in the same file is another
# table, and a row of two cells is the one shape this writes.
RE_TWO_COLUMNS = re.compile(r"^\|\s*:?-{3,}:?\s*\|\s*:?-{3,}:?\s*\|\s*$")
# The fewest segments a row of two cells leaves when it is split on the
# character the table is made of: the empty piece before its first bar, the
# two cells, and whatever stands after the last bar.
SEGMENTS = 4
# A row whose every cell is one italicised phrase: how a table of records
# that holds none shows the shape of a row, in whatever language the project
# wrote it in. It is what the first term written takes the place of, and it is
# recognised by its shape because its words are the project's.
RE_PLACEHOLDER_CELL = re.compile(r"^\*[^*\s].*\*$")


class Row:
    """One line of a table of two columns: the term it names, and whether it is a row at all."""

    def __init__(self, line: str) -> None:
        """That line, as the document holds it."""
        self.line = line

    def __repr__(self) -> str:
        """The term, which is what a row is addressed by."""
        return f"Row({self.named})"

    @property
    def is_row(self) -> bool:
        """Whether the line is a row of two cells rather than prose or a wider table's row."""
        return self.line.startswith("|") and len(self.line.split("|")) == SEGMENTS

    @property
    def named(self) -> str:
        """The term in its first cell, which is what the row is keyed on."""
        return self.line.split("|")[1].strip() if self.is_row else ""

    @property
    def shows_the_shape(self) -> bool:
        """Whether the row is the one a starter carries to show what a row looks like."""
        cells = [cell.strip() for cell in self.line.split("|")[1:-1]]
        return self.is_row and all(RE_PLACEHOLDER_CELL.match(cell) for cell in cells)


# implements: FR-SPEC-220
class Glossary:
    """The table of terms a project keeps, and the row one term has in it."""

    def __init__(self, project: check.Project) -> None:
        """The project whose glossary a row is written into."""
        self.project = project
        self.lines: list[str] = []

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose glossary was read."""
        return f"Glossary({self.project.root})"

    def defines(self, named: str, means: str) -> Answer:
        """Write what that term means as a row, or refuse the call with nothing written."""
        document = self.project.glossary
        wrong = self._refusal(named, means)
        if wrong is not None:
            return SAYS.refuses(wrong)
        self.lines = document.read_text(encoding="utf-8").split("\n")
        rows = self._rows()
        if not rows:
            return SAYS.refuses(
                f"{document.name} holds no table of terms, and the words of its heading "
                "are the project's, not this engine's"
            )
        standing = [index for index in rows if Row(self.lines[index]).named == named.strip()]
        shape = [index for index in rows if Row(self.lines[index]).shows_the_shape]
        if standing:
            self.lines[standing[0]] = self._row(named, means)
        elif len(shape) == len(rows):
            # The table holds nothing but the rows a starter carries to show
            # the shape of one, and a glossary that answers its own first
            # term with `*definition*` is worse than one nobody had opened.
            # Only while nothing else stands there: afterwards a row of that
            # shape is somebody's own entry.
            self.lines[shape[0]] = self._row(named, means)
            self.lines = [line for index, line in enumerate(self.lines) if index not in set(shape[1:])]
        else:
            self.lines.insert(rows[-1] + 1, self._row(named, means))
        document.write_text("\n".join(self.lines), encoding="utf-8")
        # The term the caller named, not the document the row was written
        # into, as every other write of a specification answers.
        return Answer(text=f"{named.strip()} defined")

    def _refusal(self, named: str, means: str) -> str | None:
        """What is wrong with the call, in the order a reader would find it out."""
        document = self.project.glossary
        if not document.is_file():
            return f"this project keeps no {document.name} — a term goes in the glossary a project keeps"
        if not named.strip():
            return "a term of no characters names nothing the glossary could be read for"
        if not means.strip():
            return (
                "a term is written with what it means — the cell this would leave empty is the glossary's whole content"
            )
        for text, what in ((named, "a term"), (means, "what a term means")):
            if "\n" in text:
                return f"{what} takes one line: a row of a table cannot break across two"
        return None

    def _rows(self) -> list[int]:
        """Where the rows of the first table of two columns stand, in the order the document keeps them.

        The table is found by its shape rather than by the words above it,
        and it ends where the rows do: the prose a glossary carries under its
        table is not a row, and a row appended after it would be read as
        prose by every renderer.
        """
        separator = next((index for index, line in enumerate(self.lines) if RE_TWO_COLUMNS.match(line)), None)
        if separator is None:
            return []
        held: list[int] = []
        for index in range(separator + 1, len(self.lines)):
            if not Row(self.lines[index]).is_row:
                break
            held.append(index)
        return held

    @staticmethod
    def _row(named: str, means: str) -> str:
        """The pair as one row, with the character the table is made of left to the table."""
        term = named.strip().replace("|", r"\|")
        sentence = means.strip().replace("|", r"\|")
        return f"| {term} | {sentence} |"


# srs-end: FR-SPEC-220


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a flag on a reading, as `suite` is: there is
# no reading of this table to put a write beside, and the noun a person
# reaches for is the word they have just started using (ADR-0009).
@operation
class Define:
    """Write what a term means into the project's glossary."""

    name = "define"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The term, and what it means."""
        parser_.add_argument("term", metavar="TERM", help="the word as the glossary names it")
        parser_.add_argument("--means", required=True, metavar="TEXT", help="what it means, in one line")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write the row, or say why it was not written."""
        try:
            return Glossary(check.Specification().project).defines(args.term, args.means)
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
