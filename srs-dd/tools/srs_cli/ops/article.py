# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write an article into the constitution a project keeps, with the amendment it owes.

    srs-dd/spec article --reason "so that a refusal is read once" <<'BLOCK'
    A refusal says what it refused

    A call that writes nothing says which call it was and what in it was
    refused, in one sentence and in the words the caller used.
    BLOCK

The title comes first, then what the article obliges. The number is the
project's — `SRS-DD-ART-130` has a project number its own articles — so it
is read off the file rather than carried here, and so are the shape of the
heading an article stands under and the label the amendment line takes: a
project writing in its own language wrote both, and this copies them.

The amendment is written by the same call. A constitution carrying a new
article and no record of the amendment is a file in breach of itself, so
half of the act is a damaged file rather than a smaller result. What stays
a person's is the ratification, which is the commit.
"""

# file implements: FR-SPEC-300

from __future__ import annotations

import argparse
import datetime
import re
import sys

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Said, Voice
from srs_cli.read import check, parse

SAYS = Voice("article")
# The step a sequence of articles keeps, as the requirements keep it: the
# room a later article needs between two already written is the project's to
# use, and a number is renumbered by the project rather than by this.
STEP = 10
# implements: INV-SPEC-080
# What an article is named by is the method's, not this operation's:
# `SRS-DD-ART-130` has a project's own articles stand under `ART-NNN`, and
# the number's grammar is read where this specification declares it.
RE_ARTICLE = re.compile(rf"^(#{{1,6}})(\s+)(ART-{parse.NUMBER})(\s*[\u2014\u2013:-]?\s*)(.*)$")
# srs-end: INV-SPEC-080
# The line that carries the version of the file: a list item ending in three
# numbers and nothing else. The lines that record what happened under a
# version carry a date first and the version inside the sentence, so none of
# them is read as this one, whatever word the project labels them with.
RE_VERSION = re.compile(r"^(\s*-\s+.*?\s)(\d+)\.(\d+)\.(\d+)\s*$")
# A line of the journal that leads a constitution: a list item whose label is
# followed by a day. The label is the project's word — `Amended` here, its
# own elsewhere — so the line this writes copies it rather than naming it.
RE_DATED = re.compile(r"^(\s*-\s+.*?)(\d{4}-\d{2}-\d{2})")


class Heading:
    """One line of a constitution, as the line an article stands under."""

    def __init__(self, line: str) -> None:
        """That line, as the file holds it."""
        self.line = line
        self.marked = RE_ARTICLE.match(line)

    def __repr__(self) -> str:
        """The identifier the line carries, which is what an article is addressed by."""
        return f"Heading({self.identifier})"

    @property
    def identifier(self) -> str:
        """The identifier of the article standing here, or nothing where no article does."""
        return self.marked.group(3) if self.marked is not None else ""

    @property
    def number(self) -> int:
        """The number that identifier carries, or zero where the line is no article's."""
        return int(self.identifier.rpartition("-")[2]) if self.marked else 0

    def like(self, identifier: str, title: str) -> str:
        """Another article's heading in the shape of this one: its depth and its separator."""
        if self.marked is None:
            return f"## {identifier} — {title}"
        depth, after, _, between, _ = self.marked.groups()
        return f"{depth}{after}{identifier}{between}{title}"


class Journal:
    """The list that leads a constitution: the version it carries, and where an amendment goes."""

    def __init__(self, lines: list[str]) -> None:
        """The file as it stands."""
        self.lines = lines
        self.dated = [index for index, line in enumerate(lines) if RE_DATED.match(line)]

    def __repr__(self) -> str:
        """The version, which is the one fact of the file this reads to write."""
        return f"Journal({self.version})"

    @property
    def at(self) -> int | None:
        """Where the version stands, or None where this file keeps none."""
        return next((index for index, line in enumerate(self.lines) if RE_VERSION.match(line)), None)

    @property
    def version(self) -> str:
        """The version the file carries, or nothing where it keeps none."""
        if self.at is None:
            return ""
        marked = RE_VERSION.match(self.lines[self.at])
        return ".".join(marked.groups()[1:]) if marked is not None else ""

    @property
    def bumped(self) -> str:
        """The version an added article takes it to: a minor one, as the amendment rule reads."""
        major, minor, _ = (int(part) for part in self.version.split("."))
        return f"{major}.{minor + 1}.0"

    def amended(self, today: str, reason: str) -> list[str]:
        """The file with the version raised and the amendment recorded, in the shape it already keeps."""
        held = list(self.lines)
        marked = RE_VERSION.match(held[self.at])
        held[self.at] = f"{marked.group(1)}{self.bumped}"
        held.insert(self._beside(), f"{self._label()}{today} — v{self.bumped}: {reason}")
        return held

    def _label(self) -> str:
        """The words the project's own journal opens a line with, down to the day it carries."""
        newest = self._newest()
        if newest is None:
            return "- "
        marked = RE_DATED.match(self.lines[newest])
        return marked.group(1) if marked is not None else "- "

    def _beside(self) -> int:
        """Where the new line goes: the place of the newest line there, or under the only one.

        A journal of several lines is ordered, and the newest of them is
        where the next one belongs. A journal of one line is a ratification
        with nothing amended yet, and an amendment written above it would
        stand before the day the file was ratified.
        """
        newest = self._newest()
        if newest is None:
            return self.at + 1
        return newest if len(self.dated) > 1 else newest + 1

    def _newest(self) -> int | None:
        """Which line of the journal carries the latest day, or None where it has none."""
        if not self.dated:
            return None
        return max(self.dated, key=lambda index: RE_DATED.match(self.lines[index]).group(2))


# implements: FR-SPEC-300
class Constitution:
    """The articles a project keeps, and the one a call adds to them."""

    def __init__(self, text: str, reason: str, project: check.Project) -> None:
        """What the call carried, why it was made, and the project whose constitution it is."""
        self.said = Said(text)
        self.reason = reason.strip()
        self.path = project.constitution
        self.today = datetime.date.today().isoformat()  # noqa: DTZ011 — the day of whoever writes it

    def __repr__(self) -> str:
        """The title, which is what a failure in a lab is about."""
        return f"Constitution({self.said.title})"

    def answer(self) -> Answer:
        """The identifier written, or the reason nothing was."""
        wrong = self._refusal()
        if wrong is not None:
            return SAYS.refuses(wrong)
        lines = self.path.read_text(encoding="utf-8").split("\n")
        journal = Journal(lines)
        if journal.at is None:
            return SAYS.refuses(
                f"{self.path.name} carries no version to raise — an article is added by an amendment, "
                "and an amendment is a version the file states"
            )
        articles = [heading for heading in (Heading(line) for line in lines) if heading.marked is not None]
        identifier = f"ART-{self._number(articles):03d}"
        last = articles[-1] if articles else Heading("")
        standing = self._trimmed(journal.amended(self.today, self.reason))
        written = [*standing, "", last.like(identifier, self.said.title), "", *self.said.body]
        self.path.write_text("\n".join(written).rstrip("\n") + "\n", encoding="utf-8")
        # implements: INV-SPEC-190
        # The identifier alone, as every other write of a record answers: the
        # file is the project's one constitution and the number is what the
        # article is named by in every plan and every review that cites it.
        return Answer(text=f"{identifier} written")
        # srs-end: INV-SPEC-190

    def _number(self, articles: list[Heading]) -> int:
        """The next free number no article of this constitution carries."""
        return max(heading.number for heading in articles) + STEP if articles else STEP

    def _refusal(self) -> str | None:
        """What is wrong with the call before the file is read, or None."""
        if not self.path.is_file():
            return (
                f"this project keeps no {self.path.name} — the framework ships none, and a project "
                "writes one where it has principles of its own"
            )
        if not self.said.title:
            return "nothing on the standard input: the title comes first, then what the article obliges"
        if not self.said.body:
            return "nothing under the title: an article that obliges nothing is a heading"
        if not self.reason:
            return (
                "--reason says nothing: the amendment this records says why the article was added, "
                "and nothing computes that sentence"
            )
        if "\n" in self.reason:
            return "--reason is one line: it stands in the journal of the file"
        return None

    @staticmethod
    def _trimmed(lines: list[str]) -> list[str]:
        """The file without the empty lines at its end, so one blank opens the article."""
        held = list(lines)
        while held and not held[-1].strip():
            held.pop()
        return held


# srs-end: FR-SPEC-300


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a part of the operation that rewrites prose:
# an article is a record with a number and a journal behind it, and the one
# call that replaced a section of a document would have written neither.
@operation
class Article:
    """Write an article into the constitution a project keeps."""

    name = "article"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """Why the article is added; the article itself arrives on the standard input."""
        parser_.add_argument(
            "--reason", metavar="TEXT", required=True, help="why it is added, in one line, for the journal"
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write the article, or say why it was not written."""
        try:
            return Constitution(sys.stdin.read(), args.reason, check.Specification().project).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
