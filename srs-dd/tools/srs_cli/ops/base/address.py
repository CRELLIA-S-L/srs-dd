# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Which record a call names: its kind, the lines it stands in, and whether the history holds it."""

from __future__ import annotations

import re
from pathlib import Path

from srs_cli.ops.base.repository import Repository
from srs_cli.read import check, parse


# implements: FR-SPEC-080
# Asked of the specification rather than guessed from the identifier's shape:
# the three kinds live in different files and are found by different headings,
# and every operation that writes a record reads both off the answer. Here
# rather than in one of those operations because the second one to need it
# would have copied it, and a copy of this drifts into writing a question's
# field with a requirement's rules (ADR-0106).
class Addressed:
    """The record a call names: the file that holds it, its kind, and the heading it is found by."""

    def __init__(self, identifier: str, specification: check.Specification) -> None:
        """That identifier, looked for in that specification."""
        self.identifier = identifier
        self.specification = specification
        self.path: Path | None = None
        self.kind = check.REQUIREMENT
        self.heading: re.Pattern[str] = check.RE_HEADING

    def __repr__(self) -> str:
        """The record, which is what a refusal about the address names."""
        return f"Addressed({self.identifier})"

    def find(self) -> bool:
        """Look for it among the requirements, then the questions, then the decisions."""
        for full, rel in self.specification.files():
            for record in self.specification.parse_file(full, rel, []):
                if record.id == self.identifier:
                    self.path = Path(full)
                    return True
        return self._question() or self._decision()

    def _question(self) -> bool:
        """The questions of the project, read with the heading a question is found by."""
        document = self.specification.project.questions
        if not document.is_file():
            return False
        rel = document.relative_to(self.specification.project.root).as_posix()
        text = document.read_text(encoding="utf-8")
        for entry in parse.parse_entries(text, rel, [], check.RE_QUESTION_HEADING):
            if entry.id == self.identifier:
                self.path = document
                self.kind = check.QUESTION
                self.heading = check.RE_QUESTION_HEADING
                return True
        return False

    def _decision(self) -> bool:
        """The decisions of the project, each a file of its own, found by the heading rather than the file name.

        The number in the heading is the decision's name and the file name is a
        convention (*Workflow*, `srs-dd/standard.md`), so every file of the
        directory is read rather than one being guessed at; a file with no such
        heading — an index, a template — is no decision and is passed over, as
        it is everywhere else this directory is read.
        """
        directory = self.specification.project.decisions
        if not directory.is_dir():
            return False
        for record in sorted(directory.glob("*.md")):
            try:
                lines = record.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            head = parse.decision_head(lines)
            if head is not None and head["id"] == self.identifier:
                self.path = record
                self.kind = check.DECISION
                self.heading = parse.RE_DECISION_HEADING
                return True
        return False


# srs-end: FR-SPEC-080


# implements: FR-SPEC-240
class Published:
    """Whether the history of the project carries a record, which is what publication means here."""

    def __init__(self, project: check.Project) -> None:
        """The project whose history is read, and whose specification the record lives under."""
        self.project = project
        self.repository = Repository(project.root)

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose history was read."""
        return f"Published({self.project.root})"

    def holds(self, identifier: str) -> bool | None:
        """Whether any commit of any branch wrote the heading of that record, or None where git could not say.

        The heading rather than the identifier: a number occurs in another
        record's reasons, in a decision and in a suite's fixture, and none of
        those is the record being asked about.
        """
        under = self.project.specs.relative_to(self.project.root).as_posix()
        return self.repository.matched(f"^#+ {identifier} ", [under])


class Span:
    """The lines one record stands in, and the file with those lines taken out."""

    def __init__(self, path: Path, identifier: str, heading: object) -> None:
        """That file, the record inside it, and the heading it stands under."""
        self.path = path
        self.identifier = identifier
        self.heading = heading
        self.lines: list[str] = []

    def __repr__(self) -> str:
        """The record, which is what is being cut out."""
        return f"Span({self.identifier})"

    def text(self) -> list[str] | None:
        """The lines the record stands in, or None where its heading is nowhere in the file.

        Handed over rather than cut, for the caller that writes the record
        somewhere else before taking it out of here.
        """
        self.lines = self.path.read_text(encoding="utf-8").split("\n")
        opened = self._opens()
        if opened is None:
            return None
        held = self.lines[opened : self._ends(opened + 1)]
        while held and not held[-1].strip():
            held.pop()
        return held

    # implements: FR-GND-590
    # Written for the one write the grounds register permits — a measurement
    # appended under the table a hypothesis carries — and kept here with the
    # rest of what a record's span answers, because the next caller that
    # changes one part of a record will copy it otherwise.
    def replaced(self, block: list[str]) -> bool:
        """Write the file back with the record's lines replaced by these, and say whether it was found.

        For the caller that changes one part of a record it has read: the
        lines around it are written back exactly as they were read, so a
        record somewhere else in the file cannot move by a line.
        """
        self.lines = self.path.read_text(encoding="utf-8").split("\n")
        opened = self._opens()
        if opened is None:
            return False
        ends = self._ends(opened + 1)
        kept = [*self.lines[:opened], *block, *self.lines[ends:]]
        self.path.write_text("\n".join(kept).rstrip("\n") + "\n", encoding="utf-8")
        return True

    # srs-end: FR-GND-590

    def cut(self) -> bool:
        """Take the record out of the file, and say whether it was found.

        The blank lines under it go with it and the one above it stays, so
        the record before it keeps its own shape and the file does not gain a
        gap where something used to be.
        """
        self.lines = self.path.read_text(encoding="utf-8").split("\n")
        opened = self._opens()
        if opened is None:
            return False
        ends = self._ends(opened + 1)
        kept = [*self.lines[:opened], *self.lines[ends:]]
        while kept and not kept[-1].strip():
            kept.pop()
        self.path.write_text("\n".join(kept) + "\n", encoding="utf-8")
        return True

    def _opens(self) -> int | None:
        """The index of the record's heading, found by the parser's own walk over fences."""
        index = 0
        while index < len(self.lines):
            if parse.RE_FENCE.match(self.lines[index]):
                index = parse.skip_fence(self.lines, index)
                continue
            found = self.heading.match(self.lines[index])
            if found and found.group(1) == self.identifier:
                return index
            index += 1
        return None

    def _ends(self, index: int) -> int:
        """The index the record ends before: the next heading of any kind, or the end of the file."""
        while index < len(self.lines):
            if parse.RE_FENCE.match(self.lines[index]):
                index = parse.skip_fence(self.lines, index)
                continue
            if parse.RE_ANY_HEADING.match(self.lines[index]):
                return index
            index += 1
        return len(self.lines)


# srs-end: FR-SPEC-240
