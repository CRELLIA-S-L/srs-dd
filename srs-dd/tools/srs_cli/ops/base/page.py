# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""A document records are appended to, and the line a starter carries while it holds none."""

from __future__ import annotations

import re
from pathlib import Path

# A line that is nothing but one italicised sentence: how a document of
# records that holds none says so, in whatever language it says it in. It is
# the one line a first record takes the place of, and it is recognised by its
# shape because its words are the project's.
RE_PLACEHOLDER = re.compile(r"^\s*\*[^*\s].*\*\s*$")


# implements: FR-SPEC-200, FR-ARCH-1005
# Here rather than in one of the operations that append a record, because the
# second one to need it copied it: both write into a document a project is
# installed with, and both meet the line that says the document is empty.
class Page:
    """One document of records: what it already holds, and what a record appended to it leaves."""

    def __init__(self, where: Path, heading: re.Pattern[str]) -> None:
        """That file, and the heading a record of its kind is found by."""
        self.path = where
        self.heading = heading

    def __repr__(self) -> str:
        """The file, so a failure in a lab says which document was written."""
        return f"Page({self.path})"

    def written(self, block: list[str], opening: str = "") -> None:
        """That block appended, with the line that said the document held none taken out.

        The line a project is installed with says the document holds no
        record at the moment, and a document that answers its own first
        entry with that is worse than one nobody had opened. It goes only
        while nothing stands above it: afterwards such a line is somebody's
        prose and not a statement about the document.

        A document the project has not opened yet is opened with `opening`
        as its first line, where the caller gave one — the words of a
        heading are the project's, and an operation that has none to write
        refuses the call instead.
        """
        held = self._held(opening)
        kept = held if self._holds_one(held) else [line for line in held if not RE_PLACEHOLDER.match(line)]
        while kept and not kept[-1].strip():
            kept.pop()
        self.path.write_text("\n".join([*kept, "", *block]).rstrip("\n") + "\n", encoding="utf-8")

    def _held(self, opening: str) -> list[str]:
        """The lines the document holds, or the one it is opened with."""
        if not self.path.exists():
            return [opening] if opening else []
        return self.path.read_text(encoding="utf-8").rstrip("\n").split("\n")

    def _holds_one(self, held: list[str]) -> bool:
        """Whether the document already holds a record, by the heading one is found by."""
        return any(self.heading.match(line) for line in held)


# srs-end: FR-SPEC-200, FR-ARCH-1005
