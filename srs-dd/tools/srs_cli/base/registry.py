# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Where operations are found and how they are held.

The forms here are `S-220` the register and `S-230` the operations
directory. Nothing in this file knows what a call looks like.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType

from srs_cli.base.surface import Operation
from srs_cli.base.tools import quietly

OPS_PACKAGE = "srs_cli.ops"
OPS_DIRECTORY = Path(__file__).resolve().parent.parent / "ops"


@dataclass
class Registry:
    """The set of operations the command performs."""

    operations: dict[str, type[Operation]] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)

    # implements: FR-DB-080
    # The first claim stands and the second is refused, because taking the
    # later one would hand the caller an operation chosen by whichever
    # module the directory happened to be read after.
    def register(self, op: type[Operation], where: str) -> None:
        """Hold the operation under its name, or refuse a name already claimed."""
        if op.name in self.operations:
            first = self.sources[op.name]
            self.problems.append(f"{where} declares the operation {op.name}, which {first} declared first")
            return
        self.operations[op.name] = op
        self.sources[op.name] = where

    # srs-end: FR-DB-080

    def lookup(self, name: str) -> type[Operation] | None:
        """The operation of that name, or nothing where no module declared it."""
        return self.operations.get(name)

    # implements: FR-DB-030
    # Sorted here rather than taken in the order the modules happened to be
    # imported: the directory decides the reading order and nothing else
    # should inherit it.
    def listing(self) -> list[type[Operation]]:
        """Every operation held, by name, in an order the directory cannot change."""
        return [self.operations[name] for name in sorted(self.operations)]

    # srs-end: FR-DB-030


# implements: FR-DB-040
# The directory is read in a fixed order and each module is imported as part
# of the `srs_cli.ops` package rather than by its file: a module is then
# free to reach the surface it writes against by a relative import, which is
# the first thing anybody writes inside a package, and the package's name
# keeps a project's own module of the same stem from being picked up.
# Nothing is registered by importing: a module declares a class and the
# loader collects what it finds, so the set belongs to the register that
# asked for it rather than to any module.
class Loader:
    """Where operations are found.

    Both constants are the module's; only the directory is also an attribute
    here, because it is the one anybody points elsewhere — a case redirecting
    the loader at a temporary tree subclasses this and sets it.
    """

    DIRECTORY = OPS_DIRECTORY

    def discover(self, registry: Registry) -> None:
        """Read the package's own directory and give the register what it declared."""
        if not self.DIRECTORY.is_dir():
            return
        for path in sorted(self.DIRECTORY.glob("*.py")):
            if path.name.startswith("_"):
                continue
            # implements: FR-DB-050, FR-DB-060
            # Caught per module, said out loud, and the loop goes on: the
            # operation somebody is running has nothing to do with the one
            # that broke, and a report nobody can read names no module.
            try:
                found = self._operations(self._import(path))
            except Exception as exc:  # noqa: BLE001 — one module may not take the rest down
                registry.problems.append(f"{path.name} was not loaded: {exc}")
                continue
            if not found:
                registry.problems.append(f"{path.name} declares no operation")
            for op in found:
                registry.register(op, path.name)
            # srs-end: FR-DB-050, FR-DB-060

    # implements: FR-DB-070
    def _import(self, path: Path) -> ModuleType:
        with quietly():
            return importlib.import_module(f"{OPS_PACKAGE}.{path.stem}")

    # srs-end: FR-DB-070

    def _operations(self, module: ModuleType) -> list[type[Operation]]:
        """The operations a module declared: the subclasses of the published type among its own names.

        The decorator is the only thing that makes one, so a subclass of the
        type is an operation somebody declared; the type itself is not, and a
        module imports it to reach that decorator. A family's own base is a
        plain class nobody decorated and is no subclass at all. Nothing is
        constructed — an operation answers as the class it is (ADR-0086).
        """
        return [
            value
            for value in vars(module).values()
            if isinstance(value, type) and issubclass(value, Operation) and value is not Operation
        ]


# srs-end: FR-DB-040
