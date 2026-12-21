# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The three checkers behind the command, and the layer's document.

Every case asks for `--no-write`: a checker regenerates the file it owns, and
a suite that lets it do so is a suite that writes into the tree it was run in
(`PY-010` of this repository's working rules is the incident behind that).

What these cases assert is that the reading arrived and the tool answered,
not what the tool made of this repository on the day they ran: a plan over a
layer with nothing proposed in it says so, and that sentence is the layer's
state rather than this engine's behaviour.

# file verifies: FR-DB-020
"""

from __future__ import annotations

from srs_cli import Command


def test_the_checker_reads_the_specification_and_writes_nothing() -> None:
    answer = Command().perform(["check", "--no-write"])

    assert answer.severity == 0
    assert "Files scanned" in answer.text
    assert "rewritten" not in answer.text


def test_the_registers_checker_is_a_verb_of_its_own() -> None:
    answer = Command().perform(["grounds", "--no-write"])

    assert answer.severity == 0
    assert "Records:" in answer.text


def test_the_register_names_a_record_and_says_what_a_file_stands_on() -> None:
    cited = Command().perform(["grounds", "--cite", "H-050"])
    staked = Command().perform(["grounds", "--blast", "srs-dd/tools/srs_cli/ops/show.py"])

    assert "H-050 — The lookups a run makes are largely redundant" in cited.text
    assert "B-320" in staked.text


def test_the_registers_dashboard_is_printed_as_a_page() -> None:
    answer = Command().perform(["grounds", "--html"])

    assert "<!doctype html>" in answer.text


def test_the_layers_checker_is_a_verb_of_its_own() -> None:
    answer = Command().perform(["arch", "--no-write"])

    assert answer.severity == 0
    assert "Elements:" in answer.text


def test_the_layer_names_an_element_and_answers_its_four_readings() -> None:
    cited = Command().perform(["arch", "--cite", "E-140"])
    drivers = Command().perform(["arch", "--drivers"])
    priced = Command().perform(["arch", "--price", "parts"])
    plan = Command().perform(["arch", "--plan"])
    draft = Command().perform(["arch", "--draft"])

    assert "E-140 — The command" in cited.text
    assert "Architectural drivers" in drivers.text
    assert "The parts the layer holds" in priced.text
    # Both of these answer about the state of the layer, which is why the
    # assertion is that they answered at all.
    assert plan.severity == 0
    assert plan.text
    assert draft.severity == 0
    assert draft.text


def test_the_drivers_of_one_part_are_asked_for_by_naming_it() -> None:
    answer = Command().perform(["arch", "--drivers", "E-140"])

    assert "E-140" in answer.text


def test_the_layer_is_printed_as_a_document_and_as_a_page() -> None:
    document = Command().perform(["arch-doc"])
    page = Command().perform(["arch-doc", "--html", "--link", "index.html"])

    assert document.severity == 0
    assert document.text.startswith("# Architecture")
    assert "<!doctype html>" in page.text
    assert "index.html" in page.text
