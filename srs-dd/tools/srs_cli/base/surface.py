# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What a module writes against: the operation, its answer, and the decorator.

This is the whole surface an operation's author touches, which is why it is a
file of its own: `srs_cli.base.registry` is how operations are found and
`srs_cli.base.command` is what a call becomes, and a module in the operations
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
import json
from dataclasses import dataclass

REQUIRED = ("name", "run")
# The command's own name, which every operation refuses in the name of and
# which the writing prefixes a problem with. One place, because it is one
# fact: a copy in the writing is what let four plugins name themselves four
# ways.
PROGRAM = "spec"
# The third of the three numbers the command's exit code contract publishes
# — a call that could not run at all. Here rather than beside the writing,
# because the engine reaches it in two places and the number is one fact.
REFUSED = 2


# implements: IF-DB-040, IF-DB-060
# Raised where the record is taken off the standard input and answered where a
# call becomes an answer: the ways a record cannot be taken from that stream
# are the same for every operation that takes one, and a guard in each of the
# six is a property nobody can rely on. Here rather than beside either of
# them, because this file is what an operation writes against and what the
# command publishes (ADR-0133).
class UnreadableInputError(Exception):
    """The record a write takes could not be taken from the standard input."""


# srs-end: IF-DB-040, IF-DB-060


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


# implements: IF-DB-030, FR-DB-100
# A base class inherited by every operation, and the validation that makes it
# worth inheriting. `__init_subclass__` runs as a subclass's class statement
# is executed, so a module declaring a class that is not an operation is
# refused at its import — where it is written — rather than at a call
# somebody else was making. It reads the members rather than the abstract
# set: `__abstractmethods__` is computed by the metaclass after
# `__init_subclass__` has returned, and is empty while it would be read.
#
# Abstract, so that the declaration says which member is the operation's own
# to supply and a construction would still be refused. Nothing constructs
# one: an operation has no state to hold and none of them has ever had an
# `__init__`, so `arguments` and `run` are the class's own calls (ADR-0086).
#
# The three members are a name, the arguments the operation accepts and the
# call that produces its answer. `arguments` is given the operation's own
# parser to fill, so that what a call may contain is declared once, in the
# argument parser of the standard library, and the usage, the help and the
# refusal of a bad call are that parser's rather than this engine's.
class Operation(abc.ABC):
    """One thing the tooling can be asked for."""

    name: str

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Refuse a subclass that is not an operation, as it is made.

        Every subclass of this type is made by the decorator below and by
        nothing else, so this runs on the line that declares an operation
        and the refusal arrives at the module's import.
        """
        super().__init_subclass__(**kwargs)
        for member in REQUIRED:
            if not any(member in step.__dict__ for step in cls.__mro__ if step is not Operation):
                raise TypeError(f"{cls.__name__} declares no {member} and is not an operation")
        if not isinstance(cls.name, str) or not cls.name:
            raise TypeError(f"{cls.__name__} declares a name that is not one")
        # Inherited from here unless the operation declared one, so an
        # operation that accepts nothing is spared a method whose body would
        # be empty and the member is there for the command either way.
        if not callable(getattr(cls, "arguments", None)):
            raise TypeError(f"{cls.__name__} declares arguments that are not a call on a parser")

    @classmethod  # noqa: B027 — a default, not a forgotten abstract
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Declare what a call to this operation may contain.

        An operation that takes none leaves this as it is.
        """

    @classmethod
    @abc.abstractmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Perform the operation over the parsed call and return an Answer."""


def operation(cls: type) -> type:
    """Give a plain class the published type as its ancestor.

    The word above the class is the whole declaration, and a module writes
    no base list: there is nothing to forget, to reorder or to edit into
    something else, and nothing in a module becomes an operation because it
    happened to inherit something. What comes back is a class built from the
    one written with the type behind it, so the validation the type carries
    runs as this line does, `issubclass` is what the loader asks, and a
    family's own base is a plain class nobody decorated (ADR-0086).

    The class written stands in the ancestry under its own name, which is
    what a reading of `__mro__` shows twice: `__bases__` cannot be assigned
    where the old base is `object` and the new one is not, so the ancestor
    is given by building rather than by mutating.
    """
    if not isinstance(cls, type):
        raise TypeError(f"{cls!r} is not a class and cannot be an operation")
    if issubclass(cls, Operation):
        raise TypeError(f"{cls.__name__} already inherits the published type; this decorator is the way in")
    return type(Operation)(
        cls.__name__,
        (cls, Operation),
        {"__module__": cls.__module__, "__qualname__": cls.__qualname__, "__doc__": cls.__doc__},
    )


# srs-end: IF-DB-030


# implements: FR-DB-020, IF-DB-010
# Whatever the manner, the two streams stay two: a checker that writes a page
# on one and what it made of the register on the other is kept apart by its own
# requirement, and merging them here put a report inside somebody's page.
def severity(code: int) -> int:
    """What an exit code is worth to a caller: the three numbers this command publishes.

    Published rather than private because an operation that runs a program of its own
    meets the same question: an installer an operation runs may end on a number past
    the last of the three, and the one that says the call did not get through is where
    it lands.
    """
    return 0 if not code else min(code, 2)


def reported(report: tuple[str, str, int]) -> Answer:
    """A reading that computed its report, as the command's answer.

    Every checker and every projection of the engine answers in that triple —
    what a caller redirects, what belongs beside it, and the number the run
    ends on, which is the same three numbers each of them publishes on its
    own. What an operation does with it is decide nothing: the text and the
    aside pass through as they are, and the code is read as one of the three
    this command publishes.

    Before the tools moved into this package the same conversion was the far
    end of reaching one by name; what is left of it is the conversion, and it
    is published because five plugins answer this way.
    """
    text, aside, code = report
    return Answer(text=text, aside=aside, severity=severity(code))


# srs-end: FR-DB-020, IF-DB-010
