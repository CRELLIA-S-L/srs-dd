# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Move the questions a project has settled out of the way.

    srs-dd/spec archive

Every question whose status says it was settled leaves the document of open
questions and lands in the project's archive, in the order it stood in; every
question still open stays where it was. The identifiers come back, because
what moved is the one thing a caller cannot see from the answer otherwise.

A question keeps its number wherever it stands: the archive is read for the
numbers a new question may not take and for reading one back, and for
nothing else.
"""

# file implements: FR-SPEC-210

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check, parse

SAYS = Voice("archive")
SETTLED = "settled"


class Moved:
    """One call: which questions are settled, and the two documents they move between."""

    def __init__(self) -> None:
        """The project this command was installed in."""
        self.specification = check.Specification()
        self.source = self.specification.project.questions

    def __repr__(self) -> str:
        """The document the questions leave."""
        return f"Moved({self.source})"

    def answer(self) -> Answer:
        """The questions moved, or the reason none was."""
        if not self.source.is_file():
            return SAYS.refuses(
                f"this project keeps no {self.source.name} — there is no document of open questions to move from"
            )
        lines = self.source.read_text(encoding="utf-8").split("\n")
        settled = self._settled()
        if not settled:
            # implements: INV-SPEC-190
            # An answer and not a refusal: nothing is wrong with the call, and
            # a document holding no settled question is the state a project
            # that runs this regularly is in.
            return Answer(text="no settled question to move")
            # srs-end: INV-SPEC-190
        taken, kept = self._apart(lines, settled)
        Archive(self.specification.project, lines).keeping(taken)
        self.source.write_text("\n".join(kept).rstrip("\n") + "\n", encoding="utf-8")
        return Answer(text="{} moved".format(", ".join(entry.id for entry in settled)))

    def _settled(self) -> list[parse.Entry]:
        """The questions whose status says they were settled, in the order the document holds them.

        Read through the one parser, so a heading inside an example is no
        question here either, and the word is the format's own rather than a
        second spelling of it.
        """
        rel = self.source.relative_to(self.specification.project.root).as_posix()
        text = self.source.read_text(encoding="utf-8")
        held = parse.parse_entries(text, rel, [], check.RE_QUESTION_HEADING)
        return [entry for entry in held if entry.fields.get("status") == SETTLED]

    def _apart(self, lines: list[str], settled: list[parse.Entry]) -> tuple[list[str], list[str]]:
        """Those records' own lines, and everything else — the two halves of the document.

        A record ends where the next heading of any kind opens, by the
        parser's own walk, so a fenced block holding a heading of its own
        moves with the record it is written in.
        """
        taken: list[str] = []
        spans = [(entry.line - 1, self._ends(lines, entry.line)) for entry in settled]
        for first, last in spans:
            taken += [*lines[first:last], ""]
        inside = {index for first, last in spans for index in range(first, last)}
        kept = [line for index, line in enumerate(lines) if index not in inside]
        return taken, kept

    @staticmethod
    def _ends(lines: list[str], opened: int) -> int:
        """The index the record opening at that 1-based line ends before."""
        index = opened
        while index < len(lines):
            if parse.RE_FENCE.match(lines[index]):
                index = parse.skip_fence(lines, index)
                continue
            if parse.RE_ANY_HEADING.match(lines[index]):
                return index
            index += 1
        return len(lines)


# implements: FR-SPEC-210
class Archive:
    """The document the settled questions are kept in, under the directory nothing is read from."""

    def __init__(self, project: check.Project, source: list[str]) -> None:
        """That project's archive, and the lines of the document the questions are leaving."""
        self.path = project.archive / project.questions.name
        self.source = source

    def __repr__(self) -> str:
        """The file the questions are kept in."""
        return f"Archive({self.path})"

    def keeping(self, taken: list[str]) -> None:
        """Those records appended, the file opened with the heading the document they left carries.

        The heading is copied rather than worded here, because the words of a
        document's heading are the project's and this file is the same
        document's other half. What is kept is kept whole: a record moved is
        the lines it stood in, so the archive holds the questions as they were
        written and a reading of it finds the same records.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        heading = self._heading()
        if self.path.exists():
            held = self.path.read_text(encoding="utf-8").rstrip("\n").split("\n")
        else:
            held = [heading] if heading else []
        body = [*held, "", *taken] if held else taken
        self.path.write_text("\n".join(body).rstrip("\n") + "\n", encoding="utf-8")

    def _heading(self) -> str:
        """What the document the questions are leaving opens with."""
        return next((line for line in self.source if line.startswith("# ")), "")


# srs-end: FR-SPEC-210


# implements: FR-DB-020, FR-DB-040
# The fifth operation that writes a record of the specification, and the one
# a caller runs when a document has grown rather than when something is
# decided: moving the settled ones out of the way is a step somebody takes
# and never a side effect of settling one (ADR-0009).
@operation
class ArchiveQuestions:
    """Move the questions a project has settled out of the way."""

    name = "archive"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """Nothing: the operation moves whatever the document says was settled."""

    @classmethod
    def run(cls, _args: argparse.Namespace) -> Answer:
        """Move them, or say why none was moved."""
        try:
            return Moved().answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
