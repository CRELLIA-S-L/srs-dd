# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Where this installation sits, and the one switch every import of it is made under.

`Shipped` is the tooling directory this package was installed into: where the
project itself begins, which is what an operation naming a path relative to it
asks for, and which of the two optional layers' own modules travelled with it,
which is what the gate asks before it runs a layer's checker.

A layer's module is asked for rather than imported, and only here: a project
that declined a layer carries neither its operation nor the module that
operation reads through (ADR-0093), while the gate is a plugin every project
has. Everything else in the engine imports what it needs at the top.

This file used to resolve the names of the tools shipped beside the package,
by a finder that knew one directory, because an operation that still answered
through one of them could not import it by name: a file called `srs_grounds.py`
in whatever directory a caller happened to stand in would win an ordinary
import — measured, and it answered a citation with a stranger's module. There
are no such tools left; every answer is computed in this package (ADR-0094).
"""

from __future__ import annotations

import importlib
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType

# implements: FR-DB-010
# Where this package is installed, and so where the project it was installed
# into begins: read off this file and never off whatever directory a caller
# happened to stand in. Three doors up — out of `base`, out of the engine's
# package, and the tooling directory is where it lands — and that count is
# the one thing here a redrawn package changes.
TOOLS = Path(__file__).resolve().parent.parent.parent


class Shipped:
    """The tooling one project was installed with: where the project begins, and which layers travelled.

    One object because every question is about one directory, which is its
    state. Those were a module constant, a free call and three wrappers in
    three plugins, and two of them asked the same question in different words
    — the surface asked whether a tool was there to compose a refusal, a
    plugin asked whether to skip a layer.
    """

    def __init__(self, directory: Path) -> None:
        """The tooling in that directory."""
        self.directory = directory

    def __repr__(self) -> str:
        """The directory, so a failure in a lab says which tooling was being read."""
        return f"Shipped({self.directory})"

    @property
    def project(self) -> Path:
        """The project these tools were installed into: the directory `srs-dd/` sits in."""
        return self.directory.parent.parent

    @property
    def readings(self) -> Path:
        """The engine's readings, which is where a layer's own module would be."""
        return self.directory / "srs_cli" / "read"

    # implements: FR-DB-070
    def layer(self, name: str) -> ModuleType | None:
        """The engine's module of that optional layer, or nothing where this project has none.

        Keyed on the module's own path before anything is imported, because
        that is the fact being asked about: the installer copies a layer's
        module only where the project keeps the layer, and a configuration
        that says the project keeps one with no module of it among the
        readings is a half install rather than a finding of anybody's, so
        the caller is told nothing is there and says so itself.

        Bytecode is off for the import: the command may not write into the
        repository it was run in, and this is one of the imports that happen
        after the executable's own switch has been put back.
        """
        if not (self.readings / f"{name}.py").is_file():
            return None
        try:
            with quietly():
                return importlib.import_module(f"srs_cli.read.{name}")
        except ImportError:
            return None

    # srs-end: FR-DB-070


# The tooling of the project this package was installed into. One instance,
# because there is one such directory per installation and every caller means
# that one.
SHIPPED = Shipped(TOOLS)


# implements: FR-DB-070
@contextmanager
def quietly() -> Iterator[None]:
    """Run without leaving bytecode in the repository this was run in.

    The window is the call and not the import alone: a reading reaches
    another module of the engine while it works, and a switch set for one
    import would have been put back by then.
    """
    writing = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        yield
    finally:
        sys.dont_write_bytecode = writing


# srs-end: FR-DB-070
# srs-end: FR-DB-010
