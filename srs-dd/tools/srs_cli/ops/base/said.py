# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What a call wrote on the standard input: the stream it is taken from, and its shape."""

from __future__ import annotations

import os
import select
import sys
from typing import TextIO

from srs_cli.base.output import Output
from srs_cli.base.surface import UnreadableInputError

# What the environment calls the wait, for a check that exercises the refusal
# and would otherwise stand for the whole of it, and the wait where the
# environment names none. Ten seconds because the wait can only run out where
# nothing at all arrived: a heredoc and a file deliver their first character
# in hundredths of a second.
WAIT = "SRS_DD_INPUT_WAIT"
SECONDS = 10.0
# What a terminal is told before it is read, since it is the one stream waited
# on without a limit and a command that waits looks like a command that works.
TOLD = "reading the record on the standard input; end it with Ctrl-D"


# implements: IF-DB-040, IF-DB-050, IF-DB-060
# The stream is state and so is the wait, so this is a thing rather than a
# call the six operations would each have carried.
#
# It is watched rather than read, because reading cannot tell a stream with
# nothing in it from one nobody has closed yet: `select` answers whether
# anything can be read, and what follows is the read every operation always
# made. Nothing is started to do the watching — a thread blocked on the
# stream holds the lock of its buffer, and finalising an interpreter under one
# aborts the process, which costs the person a crash report rather than an
# answer (ADR-0133).
class Stream:
    """The standard input a write takes its record on, and how long it is waited on."""

    def __init__(self, reading: TextIO | None = None, seconds: float | None = None) -> None:
        """The stream, the process's own by default, and the wait, the declared one by default."""
        self.reading = sys.stdin if reading is None else reading
        self.seconds = seconds

    def __repr__(self) -> str:
        """The wait as it was given, which is what a failure in a lab is about.

        Read off what was handed over rather than through the reading below,
        which refuses a wait that is no number of seconds: a refusal raised
        inside a representation would take the message it was written for.
        """
        return f"Stream({self.seconds if self.seconds is not None else os.environ.get(WAIT, SECONDS)})"

    @property
    def waited(self) -> float:
        """How long the first character is waited for: what the environment names, or ten seconds."""
        if self.seconds is not None:
            return self.seconds
        named = os.environ.get(WAIT, "").strip()
        if not named:
            return SECONDS
        try:
            return float(named)
        except ValueError:
            raise UnreadableInputError(f"{WAIT}={named!r} is no number of seconds to wait for a record") from None

    def taken(self) -> str:
        """The record the call wrote there, or a refusal where none can be taken from it."""
        if self.reading is None:
            raise UnreadableInputError("this call was given no standard input, and a write takes its record from it")
        waited = self.waited
        if self.reading.isatty():
            Output().beside(TOLD)
            return self._held()
        try:
            ready, _, _ = select.select([self.reading], [], [], waited)
        except (OSError, ValueError):
            # A stream this system cannot watch — which is what Windows
            # answers for anything but a socket — is read as it always was.
            return self._held()
        if not ready:
            raise UnreadableInputError(
                f"nothing was written to the standard input in {waited:g} seconds: a write takes "
                f"the record it writes from there, as a heredoc or through a pipe"
            )
        # Readable means somebody wrote or somebody left, and which of the two
        # it was is the read's business: from here the record is read to its
        # end with no limit at all, because a writer that has written is one
        # whose pace is its own.
        return self._held()

    def _held(self) -> str:
        """What the stream holds, with bytes that are no text refused rather than raised."""
        try:
            return self.reading.read()
        except UnicodeDecodeError as undecodable:
            raise UnreadableInputError(f"the standard input holds bytes that are no text: {undecodable}") from None


# srs-end: IF-DB-040, IF-DB-050, IF-DB-060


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
