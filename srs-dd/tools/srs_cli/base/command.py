# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What a call becomes: one operation, and the number its caller branches on.

The form here is `S-240` the call; the operation and its answer are
`srs_cli.base.surface`, the register and the directory `srs_cli.base.registry`.
"""

from __future__ import annotations

import argparse

from srs_cli.base.output import PROGRAM, Output
from srs_cli.base.registry import Loader, Registry
from srs_cli.base.surface import REFUSED, Answer, UnreadableInputError


class RefusalError(Exception):
    """What the parser says when it will not take a call.

    The text is composed here rather than at the raise, so that a refusal
    reads the same wherever one is made: the usage of whatever was being
    parsed, then the program and the parser's own complaint.
    """

    def __init__(self, parser: argparse.ArgumentParser, complaint: str) -> None:
        """Compose the refusal of this parser over this complaint."""
        super().__init__(f"{parser.format_usage()}{parser.prog}: error: {complaint}")


# implements: INV-SPEC-220
# Here rather than in each operation that writes, because the failure is the
# same wherever it happens and so is the answer owed for it: a guard in one of
# the operations that write a file of the specification is a property nobody
# can rely on. The prefix a refusal opens with is composed in two places
# now — where an operation refuses a call of its own, and here — and a suite
# reads it in both, which is what keeps the two from drifting (ADR-0105).
class Unwritable:
    """A file the system would not open, and the refusal this command answers with."""

    def __init__(self, operation: str, failure: OSError) -> None:
        """The operation that was running, and what the system said about the file."""
        self.operation = operation
        self.failure = failure

    def __repr__(self) -> str:
        """The file, which is what a failure in a lab is about."""
        return f"Unwritable({self.named})"

    @property
    def named(self) -> str:
        """The file the call had to open, as the error carries it.

        An `OSError` raised over no particular file carries none, and the
        refusal then says that much rather than the word `None`.
        """
        return self.failure.filename or "a file this call had to open"

    def answer(self) -> Answer:
        """The refusal: the operation's own name, the file, and the reason the system gave."""
        reason = self.failure.strerror or str(self.failure)
        return Answer(aside=f"{PROGRAM} {self.operation}: {self.named} cannot be opened: {reason}", severity=REFUSED)


# srs-end: INV-SPEC-220


class Parser(argparse.ArgumentParser):
    """An argument parser that refuses a call instead of ending the process.

    `argparse` answers a bad call by writing to the error stream and raising
    `SystemExit`, which would decide where the text goes and what the exit
    code is — both of which belong to the answer here.
    """

    def error(self, message: str) -> None:
        """Refuse the call rather than write and exit, as `argparse` would."""
        raise RefusalError(self, message)


# implements: FR-DB-010
# The only part of this engine that is a call rather than a thing: the first
# argument names an operation, which is a subparser of the standard
# library's argument parser, so that what a call may contain is declared by
# each operation and refused by that parser rather than by anything here.
class Command:
    """One call: the operation its first argument names, and its exit code."""

    def __init__(self) -> None:
        """Build the register by reading the operations directory once."""
        self.registry = Registry()
        Loader().discover(self.registry)

    # implements: FR-DB-030, IF-DB-020
    # The operations are the parser's own choices, so an empty call and an
    # unknown name are answered with the list by the parser itself, in the
    # order the register gives them. `--json` is added to every operation
    # rather than ahead of the name, because the first argument names the
    # operation and a switch cannot lead the call.
    def parser(self) -> Parser:
        """The parser of one call: an operation, and what that operation accepts."""
        parser = Parser(
            prog=PROGRAM,
            description="The specification engine: one command, one operation per call.",
        )
        operations = parser.add_subparsers(dest="operation", required=True)
        for op in self.registry.listing():
            summary = (op.__doc__ or "").strip().splitlines()[0] if op.__doc__ else None
            sub = operations.add_parser(op.name, help=summary, description=summary)
            sub.add_argument("--json", action="store_true", help="answer as JSON rather than as text")
            op.arguments(sub)
            sub.set_defaults(operation_object=op)
        return parser

    # srs-end: FR-DB-030, IF-DB-020

    def perform(self, argv: list[str]) -> Answer:
        """The answer to one call, with nothing written anywhere.

        This is what a caller inside this repository asks for; `run` is the
        same thing for a caller that is a shell. An operation's answer is
        returned as it came, and a call the parser refuses is an answer of
        its own, carrying what the parser would have printed. So is a file
        the system would not open, which is an answer here rather than the
        end of the process.
        """
        try:
            args = self.parser().parse_args(argv)
        except RefusalError as refusal:
            return Answer(text=str(refusal).rstrip("\n"), severity=REFUSED)
        try:
            answer = args.operation_object.run(args)
        # implements: IF-DB-040, IF-DB-060
        # Beside the file that would not open, and for the same reason: the
        # record a write takes on the standard input is taken before anything
        # is opened, so a stream it cannot be taken from is a refusal that
        # changed nothing, and the six operations that take one would
        # otherwise have answered it six times.
        except UnreadableInputError as unreadable:
            answer = Answer(aside=f"{PROGRAM} {args.operation}: {unreadable}", severity=REFUSED)
        # srs-end: IF-DB-040, IF-DB-060
        except OSError as failure:
            answer = Unwritable(args.operation, failure).answer()
        return Answer(text=answer.to_json(), severity=answer.severity) if args.json else answer

    def run(self, argv: list[str], output: Output | None = None) -> int:
        """Write the answer through the output given and return its exit code."""
        writing = output if output is not None else Output()
        # implements: FR-DB-050
        for problem in self.registry.problems:
            writing.problem(problem)
        # srs-end: FR-DB-050
        answer = self.perform(argv)
        writing.answer(answer)
        # implements: IF-DB-010
        # Read once, from the answer, so that the contract cannot differ
        # between operations: 0 where nothing was reported, 1 where the
        # operation reported, and 2 where the call could not run at all.
        return answer.severity
        # srs-end: IF-DB-010


# srs-end: FR-DB-010
