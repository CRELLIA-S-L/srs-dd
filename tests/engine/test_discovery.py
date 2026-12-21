# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""What the directory of operations holds, and what it does with a bad module.

# file verifies: FR-DB-040, FR-DB-050, FR-DB-060, FR-DB-100
"""

from __future__ import annotations

import sys
from pathlib import Path

from srs_cli.base.registry import Loader, OPS_PACKAGE, Registry
from srs_cli.base.surface import operation
from srs_cli.base.tools import TOOLS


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
        "archive",
        "areas",
        "article",
        "ask",
        "baseline",
        "check",
        "checks",
        "cite",
        "coverage",
        "dates",
        "decide",
        "decisions",
        "define",
        "diff",
        "drop",
        "gate",
        "graph",
        "grounds",
        "list",
        "measured",
        "model",
        "new",
        "page",
        "questions",
        "renumber",
        "rewrite",
        "set",
        "setting",
        "show",
        "suite",
        "summary",
        "unmeasured",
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
        "archive.py",
        "areas.py",
        "article.py",
        "ask.py",
        "baseline.py",
        "check.py",
        "checks.py",
        "cite.py",
        "coverage.py",
        "dates.py",
        "decide.py",
        "decisions.py",
        "define.py",
        "diff.py",
        "drop.py",
        "gate.py",
        "graph.py",
        "grounds.py",
        "list.py",
        "measured.py",
        "model.py",
        "new.py",
        "page.py",
        "questions.py",
        "renumber.py",
        "rewrite.py",
        "set.py",
        "setting.py",
        "show.py",
        "suite.py",
        "summary.py",
        "unmeasured.py",
        "upgrade.py",
        "vocabulary.py",
    ]


def test_a_module_whose_class_is_refused_is_reported_and_not_fatal(tmp_path: Path) -> None:
    """The refusal belongs to reading the module, not to the call."""
    registry = Registry()

    class Reading(Loader):
        DIRECTORY = tmp_path

        def _import(self, path: Path) -> object:  # noqa: ARG002
            # What the import of such a module does: the class statement is
            # refused by the published type as it runs, so the class never
            # exists and the loader has a module that raised rather than one
            # that contributed nothing.
            @operation
            class Halfway:
                name = "halfway"

            return type("module", (), {"Halfway": Halfway})

    (tmp_path / "halfway.py").write_text("", encoding="utf-8")
    Reading().discover(registry)

    assert registry.operations == {}
    assert len(registry.problems) == 1
    said = registry.problems[0]
    assert said.startswith("halfway.py was not loaded:")
    assert "declares no run" in said


def test_an_import_of_a_tool_writes_no_bytecode_and_puts_the_switch_back() -> None:
    """The command may not write into the repository it was run in."""
    from srs_cli.base.tools import quietly

    # The case turns the switch off to see the window turn it on, and puts
    # back what it found whatever the assertions do. Every import after this
    # one is in the same process, so left off it is the page's module, which
    # a later case reaches lazily, that leaves its bytecode in the repository
    # the suite ran in.
    writing = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = False
        with quietly():
            assert sys.dont_write_bytecode is True
        assert sys.dont_write_bytecode is False
    finally:
        sys.dont_write_bytecode = writing
