# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Which record a call names, and which kind of record it is."""

from __future__ import annotations

import re
from pathlib import Path

from srs_cli.read import check, parse


# implements: FR-SPEC-080
# Asked of the specification rather than guessed from the identifier's shape:
# the two kinds live in different files and are found by different headings,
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
        """Look for it among the requirements and then among the questions."""
        for full, rel in self.specification.files():
            for record in self.specification.parse_file(full, rel, []):
                if record.id == self.identifier:
                    self.path = Path(full)
                    return True
        return self._question()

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


# srs-end: FR-SPEC-080
