# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""How one operation names itself to the person it is refusing."""

from __future__ import annotations

from srs_cli.base.surface import PROGRAM, REFUSED, Answer


def article(word: str) -> str:
    """The article a word of the format takes in a refusal: `an element`, `a bet`.

    Here rather than in each operation that names a kind of record to a
    person: two of them refuse by naming the kind, and a refusal that reads
    `a element` is one somebody has to stop and re-read.
    """
    return "an" if word[:1].lower() in "aeiou" else "a"


# implements: IF-DB-010, IF-DB-020
# The name is state, not a parameter: an operation has one and says it in
# every refusal it makes, and threading it through each call is how four
# plugins came to compose a refusal four ways — one of them in the name of a
# tool deleted in the same release, which nothing could catch, since no suite
# read a refusal's prefix.
#
# A refusal is about the call rather than about the specification, so it goes
# beside the answer and the answer itself stays empty: a caller redirecting
# the answer into a file gets the file and nothing else.
class Voice:
    """One operation, as it names itself: the words a refusal of it opens with."""

    def __init__(self, operation: str) -> None:
        """The operation as a person runs it — the command's own name, then this one's."""
        self.operation = operation

    def __repr__(self) -> str:
        """What a refusal of this operation opens with."""
        return f"Voice({self.named})"

    @property
    def named(self) -> str:
        """The call a person would type, which is what a refusal names itself by."""
        return f"{PROGRAM} {self.operation}"

    def refuses(self, message: str, code: int = REFUSED) -> Answer:
        """A refusal of this operation: the reason where a shell looks for one, and nothing written anywhere."""
        return Answer(aside=f"{self.named}: {message}", severity=code)


# srs-end: IF-DB-010, IF-DB-020
