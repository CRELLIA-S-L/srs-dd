# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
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
symbol's form, and the architecture checker then reports each of them as a
crossing of a boundary nobody crossed.
"""

from __future__ import annotations

import abc
import argparse
import inspect
import io
import json
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass

from srs_cli.tools import TOOLS, moved, quietly, tool

MARK = "__srs_operation__"
REQUIRED = ("name", "run")
# The third of the three numbers the command's exit code contract publishes
# — a call that could not run at all. Here rather than beside the writing,
# because the engine reaches it in two places and the number is one fact.
REFUSED = 2


# implements: IF-DB-020
# Both forms live on the answer, so that an operation cannot have one and
# not the other: a form of every answer is what a caller binds to, and an
# operation printing straight to the terminal would have neither.
@dataclass
class Answer:
    """What an operation produced, what belongs beside it, and how bad it was."""

    text: str = ""
    data: dict | None = None
    severity: int = 0
    aside: str = ""

    def to_text(self) -> str:
        """The answer as a person reads it."""
        return self.text

    def to_json(self) -> str:
        """The answer as a caller parses it, with the aside where there is one."""
        data = self.data
        if data is None:
            data = {"lines": self.text.split("\n") if self.text else []}
        if self.aside:
            data = {**data, "aside": self.aside.split("\n")}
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


# implements: FR-DB-020, IF-DB-010, FR-DB-070
# Whatever the manner, the two streams stay two: a tool that writes a page on
# one and what it made of the register on the other is kept apart by its own
# requirement, and merging them here put a report inside somebody's page.
# The three manners a shipped tool answers in, and nothing else stands between
# an operation and one of them. Most of the tools write their text through the
# streams this process holds, and `delegate` keeps it. Two do not: the gate's
# own text is written by the checkers it runs, which inherit the terminal
# rather than this process's `sys.stdout`, and the upgrade asks a question,
# which nobody can answer out of a stream held until the run is over. Those
# two are run as children of their own.
def _absent(name: str) -> Answer | None:
    """The answer where this project does not have the tool an operation reaches for.

    The checkers of the two optional layers are installed only where the
    project keeps them, so an operation of a layer a project declined is a
    call that cannot run rather than one that failed: a sentence and the
    third of the published exit codes, where the import's own
    `ModuleNotFoundError` would be a traceback and a code nobody published.
    """
    # Either layout counts while the migration has both: a tool of an
    # optional layer is absent at the path that layer would have installed it
    # to, which is the one named below until those tools are modules too.
    if moved(name).is_file() or (TOOLS / f"{name}.py").is_file():
        return None
    return Answer(
        text=f"{TOOLS.parent.name}/{TOOLS.name}/{name}.py is not in this project, so this operation has "
        "nothing to answer through: the tools of the optional layers are installed only where the project "
        "keeps them",
        severity=REFUSED,
    )


def _severity(code: int) -> int:
    """What a tool's exit code is worth to a caller: the three numbers this command publishes."""
    return 0 if not code else min(code, 2)


def computed(name: str, function: str, **arguments: object) -> Answer:
    """Ask a tool for its report as a value, and answer with it.

    Where a tool computes its report rather than printing it there is nothing
    to hold: the call has a signature instead of a list of words, the text
    and the exit code come back as they are, and what the operation returns
    is a value a caller inside the repository can read without capturing a
    stream. This is where each of these tools ends up, and `delegate` below
    is what is left until they are all here.

    The tool is named rather than imported, for the reason `srs_cli.tools`
    gives, and the call on it is named too, so that both halves of reaching
    it read the same way. Bytecode stays off for the call and not only for
    the import that found the tool: a tool may reach one of its own while it
    works.
    """
    absent = _absent(name)
    if absent is not None:
        return absent
    with quietly():
        text, aside, code = getattr(tool(name), function)(**arguments)
    return Answer(text=text, aside=aside, severity=_severity(code))


def switches(args: argparse.Namespace, *names: str) -> list[str]:
    """The switches of this call that are set, spelled as the tool behind it spells them.

    A switch of a delegated tool passes through under its own name, and a
    hyphen in that name is an underscore in the parsed call; written out per
    operation it is the same three-line conditional once per flag.
    """
    return [f"--{name}" for name in names if getattr(args, name.replace("-", "_"))]


@contextmanager
def _called_as(name: str, argv: list[str]) -> Iterator[None]:
    """Stand in for this process's own arguments for the length of one call.

    Half of these tools take the call as a parameter and half read `sys.argv`,
    which is also where the standard library reads the program's name from
    when it composes a usage line.
    """
    arguments = sys.argv
    sys.argv = [f"{name}.py", *argv]
    try:
        yield
    finally:
        sys.argv = arguments


def delegate(name: str, argv: list[str]) -> Answer:
    """Run a shipped tool's own main and keep everything it printed as the answer.

    The tool is named, not imported: `srs_cli.tools` resolves the name against
    the directory this package ships in, so what answers is this repository's
    tool and never a file of the same name somewhere on the path.

    Both streams, and the tool's own exit with them: a delegated tool ends a
    run by raising `SystemExit`, which would otherwise travel past the answer
    and decide the exit code itself, leaving the machine-readable form empty
    and the contract of the exit codes held by luck.

    Bytecode is off for the whole call and not only for the import that
    reaches the tool: a tool may import one of its own halfway through a run
    — the viewer reaches the page's module when a page is asked for — and the
    switch each of these tools sets for itself was put back when the window
    that imported it closed, so a `.pyc` landed beside the tool.
    """
    absent = _absent(name)
    if absent is not None:
        return absent
    main_of = tool(name).main
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with redirect_stdout(out), redirect_stderr(err), quietly(), _called_as(name, argv):
        try:
            code = (main_of(argv) if inspect.signature(main_of).parameters else main_of()) or 0
        except SystemExit as exit_:
            code = exit_.code if isinstance(exit_.code, int) else 2
    return Answer(text=out.getvalue().rstrip("\n"), aside=err.getvalue().rstrip("\n"), severity=_severity(code))


def spawn(name: str, argv: list[str], *, converses: bool = False) -> Answer:
    """Run a shipped tool as a child process of its own and answer with how it ended.

    Captured, which is the answer, and the whole of it: a tool that runs
    programs of its own writes through their streams and not through this
    process's, so holding `sys.stdout` here would keep half an answer.

    Conversing, the terminal is the tool's: a question written into a buffer
    nobody is reading is a run that hangs with nothing on the screen. The
    answer is then the severity it ended with, in both forms, and the text
    the person already has.
    """
    absent = _absent(name)
    if absent is not None:
        return absent
    # Both calls below name this repository's own tool, by the path this
    # package ships at and never by a name a shell would look up, which is
    # what the linter's worry about a command from outside is about.
    command = [sys.executable, str(TOOLS / f"{name}.py"), *argv]
    if converses:
        done = subprocess.run(command, check=False)  # noqa: S603
        severity = _severity(done.returncode)
        return Answer(data={"tool": name, "severity": severity, "written": "terminal"}, severity=severity)
    done = subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603
    return Answer(text=done.stdout.rstrip("\n"), aside=done.stderr.rstrip("\n"), severity=_severity(done.returncode))


# srs-end: FR-DB-020, IF-DB-010, FR-DB-070
