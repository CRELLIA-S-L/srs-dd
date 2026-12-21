# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The one place this engine writes anything.

The form here is `S-250`. Everything else in the package answers with a
value: `Command.perform` returns an `Answer`, the register returns its
problems, and an operation returns what it produced. Writing is a separate
act with a separate reason, so it lives behind one object, and the lint rule
against printing is lifted for this file alone — which is what makes a
`print` anywhere else in the engine an error rather than a matter of taste.
"""

# file implements: INV-DB-010

from __future__ import annotations

import sys
from typing import TextIO

from srs_cli.base.surface import PROGRAM, REFUSED, Answer


class Output:
    """Where the answer and the problems go."""

    def __init__(self, out: TextIO | None = None, err: TextIO | None = None) -> None:
        """Write to these two streams, the process's own by default."""
        self.out = out if out is not None else sys.stdout
        self.err = err if err is not None else sys.stderr

    # implements: FR-INIT-130, FR-INIT-440
    # The two calls the upgrade shows its change and asks with, here because
    # this is the file that writes: it is the one operation that has to put
    # something in front of the person before its answer exists, and the
    # terminal a question needs is read for here rather than by it (ADR-0095).
    def say(self, text: str) -> None:
        """Put a line in front of the person now, rather than with the answer."""
        print(text, file=self.out, flush=True)

    def ask(self, question: str) -> str | None:
        """Put a question to the person and read the answer; nothing where there is no terminal to read."""
        if not sys.stdin.isatty():
            return None
        print(question, end="", file=self.out, flush=True)
        try:
            return input()
        except EOFError:
            return None

    # srs-end: FR-INIT-130, FR-INIT-440

    # implements: IF-DB-050
    # Beside the answer rather than in it: a caller redirecting the answer
    # into a file would otherwise find this line in the file, and the person
    # it is for would not see it at all. Flushed, because what it says is
    # about something that has not happened yet.
    def beside(self, text: str) -> None:
        """Say something the person needs before the answer exists, where the answer is not."""
        print(f"{PROGRAM}: {text}", file=self.err, flush=True)

    # srs-end: IF-DB-050

    # implements: FR-DB-050
    # Prefixed with the program's name because a problem is the command
    # speaking about itself, where the answer is the operation speaking
    # about the specification.
    def problem(self, text: str) -> None:
        """Say that something is wrong with the command's own state."""
        print(f"{PROGRAM}: {text}", file=self.err)

    # srs-end: FR-DB-050

    def answer(self, answer: Answer) -> None:
        """Write an answer where the shell looks for its kind.

        A refusal is about the call and goes where a shell looks for that;
        an answer, however bad the news in it, is the answer. An empty one
        is written nowhere, which is how an operation says nothing.

        What belongs beside the answer goes to the other stream, and first:
        a redirected answer is a file, and a word said after it is a word
        the person reads only once the file has gone past them.
        """
        if answer.aside:
            print(answer.aside, file=self.err)
        text = answer.to_text()
        if not text:
            return
        print(text, file=self.err if answer.severity == REFUSED else self.out)
