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

from __future__ import annotations

import sys
from typing import TextIO

from srs_cli.surface import REFUSED, Answer

PROGRAM = "spec"


class Output:
    """Where the answer and the problems go."""

    def __init__(self, out: TextIO | None = None, err: TextIO | None = None) -> None:
        """Write to these two streams, the process's own by default."""
        self.out = out if out is not None else sys.stdout
        self.err = err if err is not None else sys.stderr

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
        """
        text = answer.to_text()
        if not text:
            return
        print(text, file=self.err if answer.severity == REFUSED else self.out)
