# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The published type and its answer, at the level of the objects themselves.

# file verifies: IF-DB-020, IF-DB-030
"""

from __future__ import annotations

import json

import pytest
from srs_cli.surface import Answer, Operation, operation


def test_a_plain_class_becomes_an_operation_of_the_published_type() -> None:
    @operation
    class Plain:
        name = "plain"

        def run(self, args):  # noqa: ANN001, ANN202, ARG002
            return Answer(text="plain")

    assert isinstance(Plain(), Operation)
    assert Operation not in Plain.__mro__


def test_a_class_without_a_run_is_not_an_operation() -> None:
    with pytest.raises(TypeError, match="declares no run"):

        @operation
        class Halfway:
            name = "halfway"


def test_a_class_without_a_name_is_not_an_operation() -> None:
    with pytest.raises(TypeError, match="declares no name"):

        @operation
        class Nameless:
            def run(self, args):  # noqa: ANN001, ANN202, ARG002
                return Answer()


def test_arguments_that_are_not_a_call_are_refused() -> None:
    with pytest.raises(TypeError, match="not a call on a parser"):

        @operation
        class Declarative:
            name = "declarative"
            arguments = ("--flag",)

            def run(self, args):  # noqa: ANN001, ANN202, ARG002
                return Answer()


def test_an_operation_that_accepts_nothing_gets_the_published_default() -> None:
    @operation
    class Bare:
        name = "bare"

        def run(self, args):  # noqa: ANN001, ANN202, ARG002
            return Answer()

    assert Bare.arguments is Operation.arguments


def test_an_answer_carries_both_forms() -> None:
    answer = Answer(text="one\ntwo", severity=1)
    assert answer.to_text() == "one\ntwo"
    assert json.loads(answer.to_json()) == {"lines": ["one", "two"]}


def test_an_empty_answer_is_an_empty_list_of_lines() -> None:
    assert json.loads(Answer().to_json()) == {"lines": []}


def test_data_is_answered_as_it_was_given() -> None:
    answer = Answer(text="ignored", data={"requirement": "FR-DB-010"})
    assert json.loads(answer.to_json()) == {"requirement": "FR-DB-010"}
