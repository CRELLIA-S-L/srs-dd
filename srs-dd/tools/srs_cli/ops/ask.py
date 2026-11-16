# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write an open question under the next free number the project has.

    srs-dd/spec ask --about FR-CORE-020 <<'BLOCK'
    Whether autosave should survive a crash with the window focused

    **Found:** while reviewing autosave.

    Saving on loss of focus leaves the work unsaved for as long as the
    window keeps it.

    **Decision needed.** Persist on a timer as well, or say in the
    requirement that a focused crash is out of scope.
    BLOCK

The title comes first, then what is being asked. The metadata block is not
the caller's: a question written by this operation is open, carries the day
it was written, and is about whatever `--about` named — which is the whole
of what a question's block holds that nothing can compute. The identifier
comes back, because nothing else knows it yet.
"""

# file implements: FR-SPEC-200

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check, parse

SAYS = Voice("ask")
STEP = 10
# A line that is nothing but one italicised sentence: how a document of
# records that holds none says so, in whatever language it says it in. It is
# the one line a first question takes the place of, and it is recognised by
# its shape because its words are the project's.
RE_PLACEHOLDER = re.compile(r"^\s*\*[^*\s].*\*\s*$")


class Asked:
    """One call: the question a caller wrote, and the document it goes into."""

    def __init__(self, text: str, about: str) -> None:
        """The text as it arrived on the standard input, and what the call said it is about."""
        self.lines = text.replace("\r\n", "\n").split("\n")
        self.about = about.strip()
        self.specification = check.Specification()
        self.today = datetime.date.today().isoformat()  # noqa: DTZ011 — the day of whoever writes it

    def __repr__(self) -> str:
        """The title, which is what a failure in a lab is about."""
        return f"Asked({self.title()})"

    def title(self) -> str:
        """The first line that says anything, which is the question's title."""
        for line in self.lines:
            if line.strip():
                return line.strip()
        return ""

    def body(self) -> list[str]:
        """What is being asked: everything under the title, with the blank lines before it dropped."""
        body: list[str] = []
        for index, line in enumerate(self.lines):
            if line.strip():
                body = self.lines[index + 1 :]
                break
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        return body

    def answer(self) -> Answer:
        """The identifier written, or the reason nothing was."""
        document = self.specification.project.questions
        refused = self._refusal(document)
        if refused is not None:
            return refused
        held = self._taken(document) | self._archived()
        number = max(held) + STEP if held else STEP
        identifier = f"Q-{number:03d}"
        Page(document).written(self._block(identifier))
        # implements: INV-SPEC-190
        # The identifier alone, as every other write of a record answers:
        # which document it landed in is the tooling's business.
        return Answer(text=f"{identifier} written")
        # srs-end: INV-SPEC-190

    def _refusal(self, document: Path) -> Answer | None:
        """What is wrong with the call before anything is written, or None."""
        if not document.is_file():
            return SAYS.refuses(
                f"this project keeps no {document.name} — a question goes in the document "
                "a project keeps for them, and the words of its heading are the project's"
            )
        if not self.title():
            return SAYS.refuses("nothing on the standard input: the title comes first, then what is being asked")
        if not self.body():
            return SAYS.refuses(
                "nothing under the title: a question that does not say what is being asked "
                "is a heading, and the decision it needs is what somebody opens it for"
            )
        return self._about()

    # implements: FR-SPEC-130
    # The one field of this record a call fills, judged by the two readings the
    # checker judges it by — a record of this specification, or a decision of
    # this project — so that a question this writes is one the next check reads
    # without a word, and a call that misspells an identifier hears it before
    # the file is opened. Whether the record named exists is the checker's: it
    # reads the whole specification, and this reads one document.
    def _about(self) -> Answer | None:
        """What is wrong with the records the call says it is about, or None."""
        configuration = self.specification.configuration
        for named in [item.strip() for item in self.about.split(",") if item.strip()]:
            if configuration.in_text.fullmatch(named) or check.RE_DECISION_ID.match(named):
                continue
            return SAYS.refuses(
                f"--about names {named!r}, which is neither a record of this specification "
                "nor a decision of this project: one is <TYPE>-<AREA>-<NNN>, the other ADR-NNNN"
            )
        return None

    # srs-end: FR-SPEC-130

    def _taken(self, document: Path) -> set[int]:
        """Every number the open questions carry, read through the one parser."""
        rel = document.relative_to(self.specification.project.root).as_posix()
        text = document.read_text(encoding="utf-8")
        return self._numbers(parse.parse_entries(text, rel, [], check.RE_QUESTION_HEADING))

    # implements: FR-SPEC-200
    # The archive as well as the document, because a question that was
    # settled and moved out of the way keeps its number: a number given twice
    # makes two different questions one in every record that names either.
    # Nothing under `archive/` is read for requirements, so this is the one
    # reading that goes there, and it goes there for numbers alone.
    def _archived(self) -> set[int]:
        """Every number the questions moved out of the way carry."""
        archive = self.specification.project.archive
        if not archive.is_dir():
            return set()
        held: set[int] = set()
        for where in sorted(archive.rglob("*.md")):
            rel = where.relative_to(self.specification.project.root).as_posix()
            text = where.read_text(encoding="utf-8")
            held |= self._numbers(parse.parse_entries(text, rel, [], check.RE_QUESTION_HEADING))
        return held

    # srs-end: FR-SPEC-200

    @staticmethod
    def _numbers(entries: list) -> set[int]:
        """The numbers of those records, as integers."""
        return {int(entry.id.split("-")[1]) for entry in entries}

    def _block(self, identifier: str) -> list[str]:
        """The record as it goes into the file: the heading, the block this writes, and the body."""
        named = ", ".join(item.strip() for item in self.about.split(",") if item.strip())
        about = f"[{named}]" if named else "[]"
        return [
            f"## {identifier} — {self.title()}",
            "",
            "```yaml",
            "status: open",
            f"about: {about}",
            "settled_by: []",
            f"created: {self.today}",
            "```",
            "",
            *self.body(),
        ]


class Page:
    """The document the question is written into, at the end of what it already holds."""

    def __init__(self, where: Path) -> None:
        """That file, read as the lines it holds."""
        self.path = where
        self.lines = where.read_text(encoding="utf-8").rstrip("\n").split("\n")

    def __repr__(self) -> str:
        """The file, so a failure in a lab says which document was written."""
        return f"Page({self.path})"

    def written(self, block: list[str]) -> None:
        """That block appended, with the line that said there were none taken out.

        The line a project is installed with says the document holds no
        question at the moment, and a document that answers its own first
        entry with that is worse than one nobody had opened. It goes only
        while nothing stands above it: afterwards such a line is somebody's
        prose and not a statement about the document.
        """
        kept = self.lines if self._holds_one() else [line for line in self.lines if not RE_PLACEHOLDER.match(line)]
        while kept and not kept[-1].strip():
            kept.pop()
        self.path.write_text("\n".join([*kept, "", *block]).rstrip("\n") + "\n", encoding="utf-8")

    def _holds_one(self) -> bool:
        """Whether the document already holds a question, by the heading one is found by."""
        return any(check.RE_QUESTION_HEADING.match(line) for line in self.lines)


# implements: FR-DB-020, FR-DB-040
# The fourth operation that writes a record of the specification, and the
# first that writes one of a kind other than a requirement: what is kept out
# of a project's specification is the framework writing of its own accord,
# not a call somebody makes on purpose (ADR-0009).
@operation
class Ask:
    """Write an open question under the next free number the project has."""

    name = "ask"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """What it is about; the question itself arrives on the standard input."""
        parser_.add_argument(
            "--about", metavar="ID,ID", default="", help="the records it is a question about, comma-separated"
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write what the standard input carries, or say why it was not written."""
        try:
            return Asked(sys.stdin.read(), args.about).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
