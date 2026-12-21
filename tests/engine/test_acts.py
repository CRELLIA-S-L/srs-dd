# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The operations that act on the repository rather than read it.

Each case asks for the form of the act that writes nothing — a dry run, a row
computed and not recorded, an upgrade this repository refuses — because a
suite that freezes a baseline or fetches a framework is a suite nobody can
run twice. What is asserted is that the act arrived at its tool.

# file verifies: FR-DB-020
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from srs_cli import Command

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT / "specs" / "92-baselines.md"
REFUSED = 2
INVENTED = "99.9.9"
UNHELD = "nothing in git history holds it"


def the_log_is_committed() -> bool:
    """Whether the baseline log is as the last commit holds it.

    Between the write of a row and the commit that carries it, the newest
    baseline has no revision to compare from and the tool refuses the next
    one in its own words. That window is every release of this repository,
    and a case that owns neither the log nor the history asserts what the
    tool does on each side of it rather than the side it happened to be
    written on.
    """
    done = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "specs/92-baselines.md"], cwd=ROOT, check=False)
    return done.returncode == 0


def test_the_dates_a_specification_is_missing_are_said_before_they_are_written() -> None:
    answer = Command().perform(["dates", "--dry-run"])

    assert answer.severity == 0
    assert "would be dated" in answer.text


def test_a_baseline_row_is_printed_and_the_log_is_left_alone() -> None:
    answer = Command().perform(["baseline", INVENTED, "--dry-run"])

    assert INVENTED not in BASELINES.read_text(encoding="utf-8")
    if not the_log_is_committed():
        assert answer.severity == REFUSED
        assert UNHELD in answer.aside
        return
    assert answer.severity == 0
    assert INVENTED in answer.text
    assert "nothing was written" in answer.text


def test_the_row_alone_is_computed_without_running_the_checker() -> None:
    answer = Command().perform(["baseline", INVENTED, "--row"])

    if not the_log_is_committed():
        assert answer.severity == REFUSED
        assert UNHELD in answer.aside
        return
    assert answer.severity == 0
    assert INVENTED in answer.text
    # The writer runs the checker before it writes; the row on its own is the
    # viewer's answer, and a specification that does not pass still has one.
    assert "Files scanned" not in answer.text


def test_an_upgrade_of_the_framework_itself_is_refused_in_words() -> None:
    answer = Command().perform(["upgrade", "--yes"])

    # This repository is the framework, which upgrades with git. The reason
    # comes back beside an answer that is empty, because a refusal is about
    # the call and the upgrade's own words go where the person is looking.
    assert answer.severity == REFUSED
    assert answer.text == ""
    assert "framework repository itself" in answer.aside


def test_a_call_the_command_cannot_take_is_refused_in_words() -> None:
    answer = Command().perform(["upgrade", "--nosuchflag"])

    # The two refusals are told apart by which half of the answer carries
    # them: the parser's is the answer, and the operation's own is beside it.
    assert answer.severity == REFUSED
    assert "--nosuchflag" in answer.text
    assert answer.aside == ""
