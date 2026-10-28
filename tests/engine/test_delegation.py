# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""How an operation reaches a tool that still computes its answer.

Three ways, because the tools answer in three different manners. One returns
its report as a value, which is where each of them ends up: nothing has to
be held to collect it, and the call has a signature instead of a list of
words. The other two are what the migration started from — most tools write
their text through the streams this process holds, and two write it through
programs of their own or ask the person a question.

# file verifies: FR-DB-020, IF-DB-010
"""

from __future__ import annotations

import json
import sys

from srs_cli.surface import computed, delegate, spawn
from srs_cli.tools import tool

REFUSED = 2


def test_a_tool_whose_main_reads_the_process_arguments_is_called_with_the_call() -> None:
    answer = delegate("srs_check", ["--no-write"])

    assert answer.severity == 0
    assert "Files scanned" in answer.text
    # The flag arrived: a run that wrote would have named the file it wrote.
    assert "rewritten" not in answer.text


def test_the_process_arguments_are_put_back_after_the_call() -> None:
    before = list(sys.argv)

    delegate("srs_check", ["--no-write"])

    assert sys.argv == before


def test_a_tool_run_as_a_child_answers_with_what_it_printed_and_its_code() -> None:
    answer = spawn("srs_check", ["--no-write"])

    assert answer.severity == 0
    assert "Files scanned" in answer.text


def test_a_child_that_could_not_run_at_all_is_the_severity_it_exited_with() -> None:
    answer = spawn("srs_check", ["--nosuchflag"])

    assert answer.severity == REFUSED
    assert "unknown flag" in answer.aside


def test_a_tool_that_converses_keeps_the_terminal_and_answers_with_its_code() -> None:
    answer = spawn("srs_check", ["--nosuchflag"], converses=True)

    # Nothing of it is held: it wrote where the person was looking.
    assert answer.text == ""
    assert answer.severity == REFUSED
    assert json.loads(answer.to_json())["severity"] == REFUSED


def test_a_tool_that_computes_its_report_answers_with_what_it_returned(capsys) -> None:
    answer = computed("srs_dates", "report", dry_run=True)

    assert answer.severity == 0
    assert "requirement(s) would be dated" in answer.text
    # Nothing was written on the way: the text is what the call returned, so
    # no stream had to be held to collect it.
    assert capsys.readouterr().out == ""


def test_a_computing_tool_this_project_does_not_have_is_refused() -> None:
    answer = computed("srs_nosuchlayer", "report")

    assert answer.severity == REFUSED
    assert "is not in this project" in answer.text


def test_a_reading_is_what_that_readings_own_command_line_printed() -> None:
    called = computed("srs_view", "listing", area="DB", statements=True)
    spelled = delegate("srs_view", ["--list", "--area", "DB", "--statements"])

    # The equivalence a reading rests on, and the only form of it that can
    # fail: a call with a signature against the flags that used to spell it,
    # which is what every suite outside this package still holds the viewer
    # to. Comparing the call with itself through `computed` proves nothing,
    # because `computed` is the call. This case goes when the last tool
    # stops having a command line to compare against.
    assert (called.text, called.aside, called.severity) == (spelled.text, spelled.aside, spelled.severity)


def test_the_layers_check_is_what_its_own_command_line_printed() -> None:
    called = computed("srs_arch", "report", write=False)
    spelled = delegate("srs_arch", ["--no-write"])

    # The same equivalence for the layer, whose readings were split instead
    # of filled (ADR-0080): the findings, their order and the closing line
    # are what the flags produced.
    assert (called.text, called.aside, called.severity) == (spelled.text, spelled.aside, spelled.severity)


def test_a_tools_own_call_and_the_operation_answer_the_same() -> None:
    invented = "99.9.9"

    text, aside, code = tool("srs_baseline").report(invented, dry_run=True)
    answer = computed("srs_baseline", "report", version=invented, dry_run=True)

    # The equivalence the port rests on: what the tool computes is what the
    # command answers, stream for stream, so the suite that holds the tool
    # to its own output holds the operation to it too.
    assert (answer.text, answer.aside, answer.severity) == (text, aside, code)
