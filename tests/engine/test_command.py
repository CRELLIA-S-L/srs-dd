# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""One call, its answer and its exit code, without a shell in the way.

# file verifies: FR-DB-010, IF-DB-010, IF-DB-020, FR-DB-030
"""

from __future__ import annotations

import io
import json

from srs_cli import Command
from srs_cli.output import Output

REFUSED = 2


def test_an_operation_named_is_performed() -> None:
    answer = Command().perform(["cite", "FR-DB-010"])

    assert answer.severity == 0
    assert "FR-DB-010 — One command" in answer.text


def test_an_empty_call_is_refused_and_names_the_operations() -> None:
    answer = Command().perform([])

    assert answer.severity == REFUSED
    assert "cite" in answer.text
    assert "vocabulary" in answer.text


def test_an_unknown_operation_is_refused() -> None:
    answer = Command().perform(["nosuchthing"])

    assert answer.severity == REFUSED
    assert "nosuchthing" in answer.text


def test_an_operation_missing_what_it_requires_is_refused_by_its_own_usage() -> None:
    answer = Command().perform(["cite"])

    assert answer.severity == REFUSED
    assert "spec cite" in answer.text
    assert "ID" in answer.text


def test_what_a_delegated_tool_reports_is_the_answer_and_the_code() -> None:
    answer = Command().perform(["cite", "FR-NOPE-999"])

    assert answer.severity == 1
    # On the stream the tool wrote it to, which the answer keeps apart from
    # the answer proper: a citation nobody can print is not a citation.
    assert "FR-NOPE-999" in answer.aside
    assert answer.text == ""


def test_the_machine_readable_form_is_asked_for_after_the_operation() -> None:
    answer = Command().perform(["vocabulary", "--json"])

    assert any("modal verbs" in line for line in json.loads(answer.text)["lines"])


def test_a_refusal_is_written_where_a_shell_looks_for_one() -> None:
    out, err = io.StringIO(), io.StringIO()

    code = Command().run([], Output(out, err))

    assert code == REFUSED
    assert out.getvalue() == ""
    assert "cite" in err.getvalue()


def test_an_answer_is_written_to_the_stream_an_answer_goes_on() -> None:
    out, err = io.StringIO(), io.StringIO()

    code = Command().run(["cite", "FR-DB-010"], Output(out, err))

    assert code == 0
    assert "FR-DB-010" in out.getvalue()
    assert err.getvalue() == ""
