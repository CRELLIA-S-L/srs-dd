# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The files of checks a project's verification document names.

One rule in one place: the operation that writes a row and the operation that
runs what the rows name read the table the same way, and a project whose
verification document is written in its own language is read by the shape of
the rows rather than by the words of the heading above them.
"""

# file implements: FR-SPEC-190, FR-CI-240

from __future__ import annotations

import re

from srs_cli.read import check

# The fewest segments a row leaves when it is split on the character the table
# is made of: the empty piece before its first bar, the first cell, and
# whatever stands after it.
SEGMENTS = 3
# implements: FR-SPEC-195
# What a row of this table leaves when it is split on the character the table
# is made of: the empty piece before its first bar, its two cells, and
# whatever stands after the second. The count is read because this document's
# other table carries a row of the same kind with three cells, and a reading
# that asked only whether every cell was italicised would hand the first
# check's row to the recorded measurements.
CELLS = 4
# A cell that is one italicised phrase: how a table holding no check yet shows
# the shape of a row, in whatever language the project wrote it in, and it is
# recognised by its shape because its words are the project's.
RE_PLACEHOLDER_CELL = re.compile(r"^\*[^*\s].*\*$")
# srs-end: FR-SPEC-195


class Row:
    """One row of the table: the file it names, read out of its first cell."""

    def __init__(self, line: str) -> None:
        """The line as the document holds it."""
        self.line = line

    def __repr__(self) -> str:
        """The file the row is about, which is what it is keyed by."""
        return f"Row({self.named})"

    @property
    def named(self) -> str:
        """The path in its first cell, without the backticks the table writes it in.

        A path cannot hold the character the table is made of, so the first
        cell ends at the second of them and nothing here has to know how
        the sentence beside it escaped its own.
        """
        cells = self.line.split("|")
        return cells[1].strip().strip("`") if len(cells) >= SEGMENTS else ""

    # implements: FR-SPEC-195
    @property
    def shows_the_shape(self) -> bool:
        """Whether the row is the one a starter carries to show what a row looks like."""
        cells = self.line.split("|")
        if not self.line.startswith("|") or len(cells) != CELLS:
            return False
        # A row naming a file is that file's row, however it was written: a
        # registered path stands under one of the project's test roots and so
        # carries the separator, and a phrase showing the shape of a row does
        # not. Without this a project that wrote its one row in italics loses
        # it to the next check described.
        if "/" in cells[1]:
            return False
        return all(RE_PLACEHOLDER_CELL.match(cell.strip()) for cell in cells[1:-1])

    # srs-end: FR-SPEC-195


class Registered:
    """The files of checks one project's verification document names, in the order it holds them."""

    def __init__(self, project: check.Project) -> None:
        """The project whose verification document is read, and the roots a check may live under."""
        self.project = project
        # A root is a directory, and a project may write one as `tests` or as
        # `tests/`: the rest of the engine joins a path onto it and cannot
        # tell the two apart, so neither does the prefix this reads a row by.
        self.roots = [root.rstrip("/") for root in check.Configuration.load(project).test_roots]

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose document was read."""
        return f"Registered({self.project.root})"

    @property
    def lines(self) -> list[str]:
        """The verification document as it stands, or nothing where the project keeps none."""
        document = self.project.verification
        if not document.is_file():
            return []
        return document.read_text(encoding="utf-8").split("\n")

    @property
    def rows(self) -> list[int]:
        """Where the rows naming a file of checks stand, in the order the document keeps them."""
        return [
            index
            for index, line in enumerate(self.lines)
            if line.startswith("|") and any(Row(line).named.startswith(f"{root}/") for root in self.roots)
        ]

    @property
    def named(self) -> list[str]:
        """The file each of those rows names, with a file named twice read once."""
        lines = self.lines
        found: list[str] = []
        for index in self.rows:
            path = Row(lines[index]).named
            if path not in found:
                found.append(path)
        return found

    def refusal(self) -> str | None:
        """What stops this project's checks from being run at all, or nothing."""
        document = self.project.verification
        if not document.is_file():
            return f"this project keeps no {document.name}"
        named = self.named
        if not named:
            return (
                f"{document.name} names no file of checks — a row of its table of checks is "
                "written by `srs-dd/spec suite <path> --covers <text>`"
            )
        missing = [path for path in named if not (self.project.root / path).is_file()]
        if missing:
            return f"{missing[0]} is not a file of this project"
        return None
