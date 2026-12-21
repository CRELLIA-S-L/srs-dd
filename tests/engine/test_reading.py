# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The readings of the specification the command performs.

One case per question the viewer answers, asked of the command instead: what the
operation does with the call is all these cases are about, because what comes
back is the viewer's own answer and the viewer's suite holds that.

# file verifies: FR-DB-020
"""

from __future__ import annotations

from srs_cli import Command

REFUSED = 2


def test_a_requirement_is_shown_in_full() -> None:
    answer = Command().perform(["show", "FR-DB-010"])

    assert answer.severity == 0
    assert "title: One command, and the first argument names the operation" in answer.text
    assert "status: implemented" in answer.text


def test_a_requirement_nobody_wrote_is_reported() -> None:
    answer = Command().perform(["show", "FR-NOPE-999"])

    assert answer.severity == 1
    assert "FR-NOPE-999" in answer.aside


def test_where_a_requirement_is_realized() -> None:
    answer = Command().perform(["show", "FR-DB-010", "--where"])

    assert "- file: srs-dd/spec" in answer.text
    assert "- file: tests/engine/test_command.py" in answer.text


def test_the_source_of_a_region_brings_its_places_with_it() -> None:
    answer = Command().perform(["show", "FR-DB-010", "--source"])

    # A line of the region's body, not of its annotation: the annotation is
    # what the checker reads as a claim, and a copy of one in this file would
    # be a claim this file does not make.
    assert "no console script" in answer.text
    assert "- file: srs-dd/spec" in answer.text


def test_what_derives_from_a_requirement() -> None:
    answer = Command().perform(["show", "INV-SPEC-170", "--tree"])

    assert "FR-SKILL-960" in answer.text


def test_the_tree_walks_to_the_ancestors_on_request() -> None:
    answer = Command().perform(["show", "FR-SKILL-960", "--tree", "--up"])

    assert "INV-SPEC-170" in answer.text


def test_a_reading_of_nothing_is_refused_by_its_own_usage() -> None:
    answer = Command().perform(["show"])

    assert answer.severity == REFUSED
    assert "spec show" in answer.text


def test_the_whole_specification_is_listed() -> None:
    answer = Command().perform(["list"])

    assert answer.severity == 0
    assert "FR-DB-010" in answer.text
    assert "FR-CI-010" in answer.text


def test_a_listing_is_narrowed_by_area() -> None:
    answer = Command().perform(["list", "--area", "DB"])

    assert "FR-DB-010" in answer.text
    assert "FR-CI-010" not in answer.text


def test_a_listing_can_carry_what_each_requirement_obliges() -> None:
    plain = Command().perform(["list", "--area", "DB"])
    obliged = Command().perform(["list", "--area", "DB", "--statements"])

    assert "**shall**" not in plain.text
    assert "**shall**" in obliged.text


def test_the_filters_narrow_together() -> None:
    answer = Command().perform(["list", "--area", "DB", "--type", "IF"])

    assert "IF-DB-010" in answer.text
    assert "FR-DB-010" not in answer.text


def test_a_listing_is_narrowed_by_status_and_by_method() -> None:
    # Neither filter is asked about a status or a method this work is moving:
    # a fixture that names one of those passes until the day the loop closes.
    built = Command().perform(["list", "--status", "implemented"])
    tested = Command().perform(["list", "--area", "DB", "--verification", "T"])
    inspected = Command().perform(["list", "--area", "DB", "--verification", "I"])

    assert "FR-DB-010" in built.text
    # The status field of every block, and nothing else: a title holding the
    # word — "A deferred requirement no shape is designed for is reported" —
    # makes a search over the whole answer agree with itself either way.
    assert {line for line in built.text.splitlines() if line.startswith("  status:")} == {"  status: implemented"}
    assert "FR-DB-010" in tested.text
    assert "nothing matches" in inspected.text


def test_a_listing_is_narrowed_by_a_word_and_by_a_file() -> None:
    word = Command().perform(["list", "--grep", "bytecode"])
    file = Command().perform(["list", "--code", "srs-dd/tools/srs_cli/base/registry.py"])

    assert "FR-CI-160" in word.text
    assert "FR-DB-040" in file.text


def test_the_working_tree_is_compared_against_a_revision() -> None:
    answer = Command().perform(["diff", "HEAD"])

    assert answer.severity == 0
    assert "Changes since HEAD" in answer.text
    # The three sections a comparison has, and not what stands in them: a
    # count is the state of the working tree, which this case does not own —
    # it went red the day a requirement was authored and not yet committed.
    assert {"added", "removed", "changed"} <= {
        line.split()[0] for line in answer.text.splitlines() if line.strip()
    }


def test_a_baseline_version_is_a_revision_too() -> None:
    answer = Command().perform(["diff", "0.25.0"])

    assert answer.severity == 0
    assert "Changes since 0.25.0" in answer.text


def test_a_revision_nobody_can_read_could_not_run_at_all() -> None:
    answer = Command().perform(["diff", "nosuchrev"])

    assert answer.severity == REFUSED
    assert "cannot read revision nosuchrev" in answer.aside


def test_a_comparison_against_nothing_is_refused_by_its_own_usage() -> None:
    answer = Command().perform(["diff"])

    assert answer.severity == REFUSED
    assert "spec diff" in answer.text


def test_the_summary_carries_the_counts_a_bare_listing_does_not() -> None:
    summary = Command().perform(["summary"])
    listing = Command().perform(["list"])

    assert summary.severity == 0
    assert "FR-DB-010" in summary.text
    # The counts line, named rather than searched for in the whole answer: a
    # listing holds the word `implemented` in every line of its own.
    assert "draft" in summary.text.splitlines()[0]
    assert "draft" not in listing.text.splitlines()[0]


def test_the_areas_are_a_reading_of_their_own() -> None:
    answer = Command().perform(["areas"])

    assert answer.severity == 0
    assert "DB" in answer.text
    # One line and nothing else: the summary carries the same line and a
    # thousand more, so the length is what tells the two readings apart.
    assert len(answer.text.splitlines()) == 1


def test_the_gaps_are_reported() -> None:
    answer = Command().perform(["coverage"])

    assert answer.severity == 0
    assert "Realized without listed tests" in answer.text
