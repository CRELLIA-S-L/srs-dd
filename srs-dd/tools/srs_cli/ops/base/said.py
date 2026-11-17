# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What a call wrote on the standard input, read as a title and what stands under it."""

from __future__ import annotations


# implements: FR-SPEC-200, FR-SPEC-260
# The shape of every record a call writes in its own words rather than in
# fields: the title on the first line that says anything, the rest under it.
# Here rather than in one of the operations that take such a record because
# the second one to need it would have copied it, and the two copies would
# then disagree about what a blank first line means.
class Said:
    """The text of one call: the title it opens with, and the body under that."""

    def __init__(self, text: str) -> None:
        """That text as it arrived, read with either kind of line ending."""
        self.lines = text.replace("\r\n", "\n").split("\n")

    def __repr__(self) -> str:
        """The title, which is what a failure in a lab is about."""
        return f"Said({self.title})"

    @property
    def title(self) -> str:
        """The first line that says anything, which is the title."""
        for line in self.lines:
            if line.strip():
                return line.strip()
        return ""

    @property
    def body(self) -> list[str]:
        """Everything under the title, with the blank lines at either end dropped."""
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


# srs-end: FR-SPEC-200, FR-SPEC-260
