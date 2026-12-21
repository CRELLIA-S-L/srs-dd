# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""What the command renders: the page, the model and the drawing.

Each one writes a file, so each case gives it a path of its own under the
temporary directory pytest hands it: an operation that wrote into the
repository would be a suite that dirties the tree it is run in.

# file verifies: FR-DB-020
"""

from __future__ import annotations

import json
from pathlib import Path

from srs_cli import Command


def test_the_page_is_written_where_the_call_says(tmp_path: Path) -> None:
    page = tmp_path / "index.html"

    answer = Command().perform(["page", str(page)])

    assert answer.severity == 0
    assert "Page written" in answer.text
    assert "FR-DB-010" in page.read_text(encoding="utf-8")


def test_the_page_links_the_pages_beside_it(tmp_path: Path) -> None:
    page = tmp_path / "index.html"

    Command().perform(["page", str(page), "--link", "arch.html"])

    assert "arch.html" in page.read_text(encoding="utf-8")


def test_the_page_carries_a_comparison_when_one_is_asked_for(tmp_path: Path) -> None:
    page = tmp_path / "index.html"

    Command().perform(["page", str(page), "--diff", "HEAD"])

    assert "Changes since HEAD" in page.read_text(encoding="utf-8")


def test_the_model_comes_back_as_the_answer_itself() -> None:
    answer = Command().perform(["model"])

    assert answer.severity == 0
    assert "FR-DB-010" in {entry["id"] for entry in json.loads(answer.text)["requirements"]}


def test_the_model_is_written_to_a_path_when_one_is_given(tmp_path: Path) -> None:
    where = tmp_path / "model.json"

    answer = Command().perform(["model", str(where)])

    assert "JSON written" in answer.text
    assert json.loads(where.read_text(encoding="utf-8"))["requirements"]


def test_the_model_carries_a_comparison_when_one_is_asked_for() -> None:
    answer = Command().perform(["model", "--diff", "HEAD"])

    assert json.loads(answer.text)["diff"]["rev"] == "HEAD"


def test_the_drawing_is_narrowed_by_the_same_filters_as_a_listing(tmp_path: Path) -> None:
    narrow, widened = tmp_path / "narrow.svg", tmp_path / "widened.svg"

    answer = Command().perform(["graph", str(narrow), "--area", "DB"])
    Command().perform(["graph", str(widened), "--area", "DB", "--around"])

    assert answer.severity == 0
    assert "Graph written" in answer.text
    # One step out of the area reaches what the area's own requirements
    # derive from: NFR-DB-010 rests on NFR-SPEC-010, which is not of the area.
    assert "NFR-SPEC-010" not in narrow.read_text(encoding="utf-8")
    assert "NFR-SPEC-010" in widened.read_text(encoding="utf-8")


def test_a_page_an_operation_prints_is_a_page_alone() -> None:
    answer = Command().perform(["grounds", "--html"])

    # Redirected to a file this is the file; what the tool said beside it
    # travels in the answer and is written to the other stream, where the
    # tool itself writes it (`FR-GND-580`).
    assert answer.severity == 0
    assert answer.text.rstrip().endswith("</html>")
    assert "Page printed" in answer.aside
