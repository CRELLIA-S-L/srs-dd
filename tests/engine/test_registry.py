# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The register and what it refuses.

# file verifies: FR-DB-030, FR-DB-080
"""

from __future__ import annotations

from srs_cli.base.surface import Answer, Operation, operation
from srs_cli.base.registry import Registry


def built(name: str) -> type[Operation]:
    """An operation of that name, declared the way a module would declare one."""
    return operation(
        type(
            "Made",
            (),
            {"name": name, "run": classmethod(lambda cls, args: Answer(text=name))},  # noqa: ARG005
        )
    )


def test_a_name_claimed_twice_keeps_the_first_and_names_both() -> None:
    registry = Registry()
    registry.register(built("show"), "first.py")
    registry.register(built("show"), "second.py")

    assert registry.sources["show"] == "first.py"
    assert registry.problems == ["second.py declares the operation show, which first.py declared first"]


def test_the_listing_is_by_name_and_not_by_the_order_given() -> None:
    registry = Registry()
    for name in ("where", "cite", "show"):
        registry.register(built(name), f"{name}.py")

    assert [op.name for op in registry.listing()] == ["cite", "show", "where"]


def test_a_name_nobody_declared_is_answered_with_nothing() -> None:
    assert Registry().lookup("absent") is None
