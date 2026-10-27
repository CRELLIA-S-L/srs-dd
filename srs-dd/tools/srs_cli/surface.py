# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""What a module writes against: the operation, its answer, and the decorator.

This is the whole surface an operation's author touches, which is why it is a
file of its own: `srs_cli.registry` is how operations are found and
`srs_cli.command` is what a call becomes, and a module in the operations
directory has no business importing either. The forms here are `S-200` the
operation and `S-210` the answer.

Named for the surface and not for the operation it publishes, because the
decorator below is `operation` too: the architecture checker keys an import
by the last segment of the module path, so a module sharing a name with a
symbol inside it makes every import out of it read as an entry into that
symbol's form, and `FR-ARCH-950` reports each one against a `shape` that was
never crossed. `ADR-0071` is the decision.
"""

from __future__ import annotations

import abc
import argparse
import contextlib
import io
import json
from dataclasses import dataclass

from srs_cli.tools import tool

MARK = "__srs_operation__"
REQUIRED = ("name", "run")


# implements: IF-DB-020
# Both forms live on the answer, so that an operation cannot have one and
# not the other: a form of every answer is what a caller binds to, and an
# operation printing straight to the terminal would have neither.
@dataclass
class Answer:
    """What an operation produced, and how bad it was."""

    text: str = ""
    data: dict | None = None
    severity: int = 0

    def to_text(self) -> str:
        """The answer as a person reads it."""
        return self.text

    def to_json(self) -> str:
        """The answer as a caller parses it."""
        data = self.data
        if data is None:
            data = {"lines": self.text.split("\n") if self.text else []}
        return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)


# srs-end: IF-DB-020


# implements: IF-DB-030
# Abstract, so a module omitting a member is refused where it is written
# rather than where somebody runs it. A module never inherits from it: the
# decorator below is the only way in, and it checks the three members,
# registers the plain class as a virtual subclass — so that the published
# type holds with no base class in the module at all — and marks it for the
# loader to find. Inheriting by hand would be one more thing to get wrong,
# and a module that forgot the base would have worked anyway.
#
# The three members are a name, the arguments the operation accepts and the
# call that produces its answer. `arguments` is given the operation's own
# parser to fill, so that what a call may contain is declared once, in the
# argument parser of the standard library, and the usage, the help and the
# refusal of a bad call are that parser's rather than this engine's.
class Operation(abc.ABC):
    """One thing the tooling can be asked for."""

    name: str

    def arguments(self, parser: argparse.ArgumentParser) -> None:  # noqa: B027 — a default, not a forgotten abstract
        """Declare what a call to this operation may contain.

        An operation that takes none leaves this as it is.
        """

    @abc.abstractmethod
    def run(self, args: argparse.Namespace) -> Answer:
        """Perform the operation over the parsed call and return an Answer."""


def operation(cls: type) -> type:
    """Mark a plain class as an operation of the published type."""
    for member in REQUIRED:
        if getattr(cls, member, None) is None:
            raise TypeError(f"{cls.__name__} declares no {member} and is not an operation")
    if not isinstance(cls.name, str) or not cls.name:
        raise TypeError(f"{cls.__name__} declares a name that is not one")
    # An operation that accepts nothing says nothing: the published type's own
    # `arguments` is put on the class, so a module is spared a method whose
    # body would be empty, and the member is there for the command either way.
    declared = getattr(cls, "arguments", None)
    if declared is None:
        cls.arguments = Operation.arguments
    elif not callable(declared):
        raise TypeError(f"{cls.__name__} declares arguments that are not a call on a parser")
    Operation.register(cls)
    setattr(cls, MARK, True)
    return cls


# srs-end: IF-DB-030


def delegate(name: str, argv: list[str]) -> Answer:
    """Run a shipped tool's own main and keep everything it printed as the answer.

    The tool is named, not imported: `srs_cli.tools` resolves the name against
    the directory this package ships in, so what answers is this repository's
    tool and never a file of the same name somewhere on the path.

    Both streams, and the tool's own exit with them: a delegated tool ends a
    run by raising `SystemExit`, which would otherwise travel past the answer
    and decide the exit code itself, leaving the machine-readable form empty
    and the contract of `IF-DB-010` held by luck.
    """
    main_of = tool(name).main
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main_of(argv) or 0
        except SystemExit as exit_:
            code = exit_.code if isinstance(exit_.code, int) else 2
    text = "\n".join(part for part in (out.getvalue().rstrip("\n"), err.getvalue().rstrip("\n")) if part)
    return Answer(text=text, severity=0 if not code else min(code, 2))
