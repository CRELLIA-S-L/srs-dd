# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The published type and its answer, at the level of the classes themselves.

# file verifies: IF-DB-020, IF-DB-030, FR-DB-100
"""

from __future__ import annotations

import json

import pytest
from srs_cli.base.surface import Answer, Operation, operation


def test_the_word_above_a_plain_class_gives_it_the_published_type() -> None:
    @operation
    class Plain:
        name = "plain"

        @classmethod
        def run(cls, args):  # noqa: ANN001, ANN206, ARG003
            return Answer(text="plain")

    # Real inheritance, not a registration beside the type: `issubclass` and
    # the order of resolution say the same thing, the module wrote no base
    # list, and the call is the class's own — nothing is constructed.
    assert Operation in Plain.__mro__
    assert issubclass(Plain, Operation)
    assert Plain.run(None).text == "plain"


def test_a_class_without_a_run_is_refused_where_it_is_written() -> None:
    with pytest.raises(TypeError, match="declares no run"):

        @operation
        class Halfway:
            name = "halfway"


def test_a_class_without_a_name_is_refused_where_it_is_written() -> None:
    with pytest.raises(TypeError, match="declares no name"):

        @operation
        class Nameless:
            @classmethod
            def run(cls, args):  # noqa: ANN001, ANN206, ARG003
                return Answer()


def test_a_name_that_is_not_one_is_refused() -> None:
    with pytest.raises(TypeError, match="declares a name that is not one"):

        @operation
        class Unnamed:
            name = ""

            @classmethod
            def run(cls, args):  # noqa: ANN001, ANN206, ARG003
                return Answer()


def test_arguments_that_are_not_a_call_are_refused() -> None:
    with pytest.raises(TypeError, match="not a call on a parser"):

        @operation
        class Declarative:
            name = "declarative"
            arguments = ("--flag",)

            @classmethod
            def run(cls, args):  # noqa: ANN001, ANN206, ARG003
                return Answer()


def test_an_operation_that_accepts_nothing_inherits_the_published_default() -> None:
    @operation
    class Bare:
        name = "bare"

        @classmethod
        def run(cls, args):  # noqa: ANN001, ANN206, ARG003
            return Answer()

    # Inherited rather than copied onto the class, which is what the base
    # class buys: the same call, bound to whichever operation reaches it.
    assert Bare.arguments.__func__ is Operation.arguments.__func__


def test_a_family_shares_a_reading_through_a_base_nobody_declared() -> None:
    class Family:
        @classmethod
        def arguments(cls, parser):  # noqa: ANN001, ANN206, ARG003
            return "shared"

    @operation
    class Leaf(Family):
        name = "leaf"

        @classmethod
        def run(cls, args):  # noqa: ANN001, ANN206, ARG003
            return Answer(text=cls.name)

    # The family's base is a plain class: nothing declared it, so it is no
    # subclass of the type, answers for none of the members and is refused
    # for none of them. The leaf inherits its reading, and the call binds to
    # the leaf rather than to the family.
    assert not issubclass(Family, Operation)
    assert Leaf.run(None).text == "leaf"
    assert Leaf.arguments(None) == "shared"


def test_a_class_that_already_inherits_the_type_is_refused() -> None:
    with pytest.raises(TypeError, match="already inherits the published type"):

        @operation
        class ByHand(Operation):
            name = "byhand"

            @classmethod
            def run(cls, args):  # noqa: ANN001, ANN206, ARG003
                return Answer()


def test_an_answer_carries_both_forms() -> None:
    answer = Answer(text="one\ntwo", severity=1)
    assert answer.to_text() == "one\ntwo"
    assert json.loads(answer.to_json()) == {"lines": ["one", "two"]}


def test_an_empty_answer_is_an_empty_list_of_lines() -> None:
    assert json.loads(Answer().to_json()) == {"lines": []}


def test_data_is_answered_as_it_was_given() -> None:
    answer = Answer(text="ignored", data={"requirement": "FR-DB-010"})
    assert json.loads(answer.to_json()) == {"requirement": "FR-DB-010"}
