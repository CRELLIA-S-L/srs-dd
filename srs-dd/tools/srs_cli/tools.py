# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The tools shipped beside this package, reached by their own paths.

An operation that still answers through one of the older tools does not
import it: the names of this repository's tools are plain top-level names,
and a file called `srs_view.py` in whatever directory a caller happened to
stand in would win an ordinary import — measured, and it answered a citation
with a stranger's module.

So the names are resolved here, by a finder that knows one directory and
answers for nothing else. It is consulted before `sys.path`, which is why
nothing on the path can shadow a tool, and it is narrow by construction: a
name it has no file for is not its business, and a dotted name never is.
Those tools import each other by name too, one level down, and the same
finder answers for them.

This file exists for as long as the migration does. When an operation's
answer is computed in this package rather than delegated, nothing here has a
caller left.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from importlib.abc import MetaPathFinder
from importlib.machinery import ModuleSpec
from pathlib import Path
from types import ModuleType

# implements: FR-DB-010
# How a call reaches an answer that an older tool still computes: by the
# directory this package ships in, never by whatever the path holds.
TOOLS = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent


def moved(name: str) -> Path:
    """Where a tool's code is once it is a module of this package.

    The name an operation asks for is the tool's own — `srs_dates` — and the
    module it becomes drops the prefix every file in that directory carried
    to tell them apart from a stranger's. Both layouts exist while the
    migration does, and this is the first of the two that is looked in.
    """
    return HERE / f"{name.removeprefix('srs_')}.py"


class ShippedTools(MetaPathFinder):
    """Finds this repository's own tools, in their own directory, and nothing else."""

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None = None,
        target: ModuleType | None = None,  # noqa: ARG002 — the signature is the finder protocol's
    ) -> ModuleSpec | None:
        """A spec for a tool of this repository, or nothing at all."""
        if path is not None or "." in fullname:
            return None
        file = TOOLS / f"{fullname}.py"
        if not file.is_file():
            return None
        return importlib.util.spec_from_file_location(fullname, file)


# implements: FR-DB-070
# Both switches are flipped for the window of one import and put back: the
# finder, so that it answers for no name a host imports afterwards, and
# bytecode, because an import writes `__pycache__` beside the file and the
# command may not write into the repository it was run in. The executable
# switches bytecode off before it imports anything, so a run through it
# writes none at all; a caller that imports this package instead has already
# written the package's own by the time any of this executes, and what is
# left to keep is everything the command imports afterwards — the operations
# and the older tools.
@contextmanager
def installed() -> Iterator[None]:
    """Put the finder ahead of every other, and stop bytecode, for one import."""
    finder = ShippedTools()
    writing = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.meta_path.insert(0, finder)
    try:
        yield
    finally:
        sys.meta_path.remove(finder)
        sys.dont_write_bytecode = writing


# srs-end: FR-DB-070


@contextmanager
def quietly() -> Iterator[None]:
    """Import without leaving bytecode in the repository this was run in."""
    writing = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        yield
    finally:
        sys.dont_write_bytecode = writing


def tool(name: str) -> ModuleType:
    """The tool of that name — a module of this package, or a file in the directory beside it.

    A tool that has moved is an ordinary import of this package and needs no
    finder: nothing on the path can shadow a dotted name.

    One that has not is loaded from this repository's own directory. What such
    a tool imports of its own, one level down, is imported inside the same
    window; what stays afterwards is the module in `sys.modules` under its
    plain name, which those tools' own imports require and which ends with the
    migration.
    """
    if moved(name).is_file():
        with quietly():
            return importlib.import_module(f"{__package__}.{moved(name).stem}")
    if name in sys.modules:
        return sys.modules[name]
    with installed():
        return importlib.import_module(name)


# srs-end: FR-DB-010
