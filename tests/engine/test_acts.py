# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The operations that act on the repository rather than read it.

Each case asks for the form of the act that writes nothing — a dry run, a row
computed and not recorded, an upgrade this repository refuses — because a
suite that freezes a baseline or fetches a framework is a suite nobody can
run twice. What is asserted is that the act arrived at its tool.

# file verifies: FR-DB-020
"""

from __future__ import annotations

import json
from pathlib import Path

from srs_cli import Command

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT / "specs" / "92-baselines.md"
REFUSED = 2
INVENTED = "99.9.9"


def test_the_dates_a_specification_is_missing_are_said_before_they_are_written() -> None:
    answer = Command().perform(["dates", "--dry-run"])

    assert answer.severity == 0
    assert "would be dated" in answer.text


def test_a_baseline_row_is_printed_and_the_log_is_left_alone() -> None:
    answer = Command().perform(["baseline", INVENTED, "--dry-run"])

    assert answer.severity == 0
    assert INVENTED in answer.text
    assert "nothing was written" in answer.text
    assert INVENTED not in BASELINES.read_text(encoding="utf-8")


def test_the_row_alone_is_computed_without_running_the_checker() -> None:
    answer = Command().perform(["baseline", INVENTED, "--row"])

    assert answer.severity == 0
    assert INVENTED in answer.text
    # The writer runs the checker before it writes; the row on its own is the
    # viewer's answer, and a specification that does not pass still has one.
    assert "Files scanned" not in answer.text


def test_an_upgrade_is_handed_the_terminal_and_answers_with_its_code() -> None:
    answer = Command().perform(["upgrade", "--yes"])

    # This repository is the framework, and the tool refuses it. Nothing of
    # that refusal is held here: it was written where the person was looking.
    assert answer.severity == REFUSED
    assert answer.text == ""
    assert json.loads(answer.to_json())["severity"] == REFUSED


def test_a_call_the_command_cannot_take_is_refused_in_words() -> None:
    answer = Command().perform(["upgrade", "--nosuchflag"])

    # The two refusals are told apart by whether the answer carries any: this
    # one is the parser's and is the answer, and the tool's own was written
    # to the terminal by the tool.
    assert answer.severity == REFUSED
    assert "--nosuchflag" in answer.text
