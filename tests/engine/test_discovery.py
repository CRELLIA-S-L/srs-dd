# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""What the directory of operations holds, and what it does with a bad module.

# file verifies: FR-DB-040, FR-DB-050, FR-DB-060
"""

from __future__ import annotations

import sys
from pathlib import Path

from srs_cli.registry import Loader, OPS_PACKAGE, Registry
from srs_cli.tools import TOOLS


def test_the_directory_read_is_the_package_s_own() -> None:
    assert Loader().DIRECTORY == TOOLS / "srs_cli" / "ops"
    assert OPS_PACKAGE == "srs_cli.ops"


def test_the_operations_shipped_are_discovered_without_a_list() -> None:
    registry = Registry()
    Loader().discover(registry)

    assert registry.problems == []
    assert sorted(registry.operations) == [
        "arch",
        "arch-doc",
        "areas",
        "baseline",
        "check",
        "cite",
        "coverage",
        "dates",
        "diff",
        "gate",
        "graph",
        "grounds",
        "list",
        "model",
        "page",
        "show",
        "summary",
        "upgrade",
        "vocabulary",
    ]
    for name, where in registry.sources.items():
        # A module is named for the operation it declares, and a hyphen in
        # the verb is an underscore in the file, which is what an import of
        # it needs.
        assert where == f"{name.replace('-', '_')}.py"


def test_every_module_in_the_directory_is_a_file_nobody_listed() -> None:
    files = sorted(path.name for path in Path(Loader().DIRECTORY).glob("*.py"))

    assert files == [
        "__init__.py",
        "arch.py",
        "arch_doc.py",
        "areas.py",
        "baseline.py",
        "check.py",
        "cite.py",
        "coverage.py",
        "dates.py",
        "diff.py",
        "gate.py",
        "graph.py",
        "grounds.py",
        "list.py",
        "model.py",
        "page.py",
        "show.py",
        "summary.py",
        "upgrade.py",
        "vocabulary.py",
    ]


def test_a_module_whose_operation_cannot_be_built_is_reported_and_not_fatal(tmp_path: Path) -> None:
    """Building the operation is part of loading the module, not of the call."""
    registry = Registry()

    class Greedy(Loader):
        DIRECTORY = tmp_path

        def _import(self, path: Path) -> object:  # noqa: ARG002
            class Needy:
                name = "needy"

                def __init__(self, needed: object) -> None:
                    self.needed = needed

                def run(self, args: object) -> None: ...

            setattr(Needy, "__srs_operation__", True)  # noqa: B010 — the decorator's mark, placed by hand
            return type("module", (), {"Needy": Needy})

    (tmp_path / "needy.py").write_text("", encoding="utf-8")
    Greedy().discover(registry)

    assert registry.operations == {}
    assert len(registry.problems) == 1
    said = registry.problems[0]
    assert said.startswith("needy.py was not loaded:")
    assert "missing 1 required positional argument: 'needed'" in said


def test_the_finder_does_not_stay_behind_after_a_tool_is_loaded() -> None:
    """Left in place it would answer for every top-level name the host imports."""
    from srs_cli.tools import ShippedTools, tool

    tool("srs_check")

    assert not [finder for finder in sys.meta_path if isinstance(finder, ShippedTools)]


def test_an_import_of_a_tool_writes_no_bytecode_and_puts_the_switch_back() -> None:
    """The command may not write into the repository it was run in."""
    from srs_cli.tools import quietly

    sys.dont_write_bytecode = False
    with quietly():
        assert sys.dont_write_bytecode is True
    assert sys.dont_write_bytecode is False
