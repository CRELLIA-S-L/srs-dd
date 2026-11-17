# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write a decision under the next free number the project has.

    srs-dd/spec decide --status accepted --about FR-CORE-020 <<'BLOCK'
    The matrix is generated rather than written by hand

    ## Context and problem statement

    Two readers of the same links disagree within a day of each other.

    ## Considered options

    1. Generate it from the records.
    2. Keep it by hand and check it.

    ## Decision outcome

    Generated: the second option pays a reader's attention for every edit.
    BLOCK

The title comes first, then the record. The head is not the caller's: a
decision written by this operation carries the heading it is found by, the
status the call gave, the day it was written and the requirements it is
about — which is the whole of what the head holds that nothing can compute.
The identifier comes back, because nothing else knows it yet.

The status is asked for and never defaulted: the format fixes no set of
words for it and cites it as written, so a default would be an English word
in the records of a project that writes none.
"""

# file implements: FR-SPEC-260

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Said, Voice
from srs_cli.read import check
from srs_cli.read.view_model import Decisions

SAYS = Voice("decide")
# The number a decision is named by, which the format gives four digits.
DIGITS = 4
LIMIT = 10**DIGITS - 1
# What a title becomes in the name of its file: the apostrophes go, and every
# other run of what is no word becomes one hyphen. Word characters rather
# than letters of one alphabet, so a project writing in its own language
# gets its own words in the name rather than a number and nothing.
RE_HELD_APART = re.compile("['\u2019]")
RE_NO_WORD = re.compile(r"\W+", re.UNICODE)
# How much of the title the name carries. The file name is a convention and
# the number is the decision's name, so this is cut where a reader stops
# reading rather than where a filesystem stops accepting.
NAME_LIMIT = 70


class Named:
    """The file one decision lands in: the number it is named by, and its title as a name."""

    def __init__(self, directory: Path, identifier: str, title: str) -> None:
        """That directory, the identifier written, and the title it carries."""
        self.directory = directory
        self.identifier = identifier
        self.title = title

    def __repr__(self) -> str:
        """The file, which is what a failure in a lab is about."""
        return f"Named({self.path.name})"

    @property
    def path(self) -> Path:
        """Where the record goes: the identifier, and the title where it leaves a name at all."""
        slugged = self._slug()
        return self.directory / (f"{self.identifier}-{slugged}.md" if slugged else f"{self.identifier}.md")

    def _slug(self) -> str:
        """The title as a file name, cut at a word rather than inside one."""
        slugged = RE_NO_WORD.sub("-", RE_HELD_APART.sub("", self.title.lower())).strip("-")
        if len(slugged) <= NAME_LIMIT:
            return slugged
        held = slugged[:NAME_LIMIT].rpartition("-")[0]
        return held or slugged[:NAME_LIMIT]


class Decided:
    """One call: the decision a caller wrote, and the next free number of the log it goes into."""

    def __init__(self, text: str, status: str, about: str) -> None:
        """The text as it arrived on the standard input, the status the call gave, and what it is about."""
        self.said = Said(text)
        self.status = status.strip()
        self.about = about.strip()
        self.specification = check.Specification()
        self.decisions = Decisions(self.specification.configuration)
        self.today = datetime.date.today().isoformat()  # noqa: DTZ011 — the day of whoever writes it

    def __repr__(self) -> str:
        """The title, which is what a failure in a lab is about."""
        return f"Decided({self.said.title})"

    def answer(self) -> Answer:
        """The identifier written, or the reason nothing was."""
        refused = self._refusal()
        if refused is not None:
            return refused
        held = self._taken()
        number = max(held) + 1 if held else 1
        if number > LIMIT:
            return SAYS.refuses(
                f"the log holds ADR-{LIMIT}, which is the last number the format's "
                f"{DIGITS} digits hold: nothing was written"
            )
        identifier = f"ADR-{number:0{DIGITS}d}"
        where = Named(self.decisions.directory, identifier, self.said.title).path
        if where.exists():
            return SAYS.refuses(f"{where.name} is already there: nothing was written")
        where.parent.mkdir(parents=True, exist_ok=True)
        where.write_text("\n".join(self._record(identifier)).rstrip("\n") + "\n", encoding="utf-8")
        # implements: INV-SPEC-190
        # The identifier alone, as every other write of a record answers: the
        # file name is a convention, and the number is what the record is
        # named by everywhere a person or a tool reaches for it.
        return Answer(text=f"{identifier} written")
        # srs-end: INV-SPEC-190

    def _refusal(self) -> Answer | None:
        """What is wrong with the call before anything is written, or None."""
        if not self.said.title:
            return SAYS.refuses("nothing on the standard input: the title comes first, then the record")
        if not self.said.body:
            return SAYS.refuses(
                "nothing under the title: a decision that does not say what it answers, "
                "what else was considered and why this way is a heading"
            )
        if not self.status:
            return SAYS.refuses(
                "--status says nothing: a decision carries the status its project gives such a "
                "decision, in the project's own words, and nothing computes that word"
            )
        if "\n" in self.status:
            return SAYS.refuses("--status is one line: it stands beside the heading of the record")
        return self._about()

    # implements: FR-SPEC-130
    # The one field of this record a call fills with identifiers, judged by
    # the reading the checker judges it by — a record of this specification —
    # so that a decision this writes is one the next check reads without a
    # word. Whether the record named exists is the checker's: it reads the
    # whole specification, and this reads one directory.
    def _about(self) -> Answer | None:
        """What is wrong with the requirements the call says the decision is about, or None."""
        for named in self._named():
            if self.specification.configuration.in_text.fullmatch(named):
                continue
            return SAYS.refuses(
                f"--about names {named!r}, which is no record of this specification: "
                "a decision names the requirements it is about, and one is <TYPE>-<AREA>-<NNN>"
            )
        return None

    # srs-end: FR-SPEC-130

    def _named(self) -> list[str]:
        """The records the call says the decision is about, in the order it gave them."""
        return [item.strip() for item in self.about.split(",") if item.strip()]

    def _taken(self) -> set[int]:
        """Every number the decisions of the project carry, read as the citation reads them."""
        return {int(identifier.rpartition("-")[2]) for identifier in self.decisions.index()}

    def _record(self, identifier: str) -> list[str]:
        """The record as it goes into the file: the heading, the head this writes, and the body."""
        head = [
            f"# {identifier} — {self.said.title}",
            "",
            f"- **Status:** {self.status}",
            f"- **Date:** {self.today}",
        ]
        named = ", ".join(self._named())
        if named:
            head.append(f"- **Related requirements:** {named}")
        return [*head, "", *self.said.body]


# implements: FR-DB-020, FR-DB-040
# The ninth operation that writes a record, and the first whose record the
# specification's own checker does not parse as one: a decision is read by
# its head alone, and what stands under that is nobody's to judge but a
# reader's (ADR-0107).
@operation
class Decide:
    """Write a decision under the next free number the project has."""

    name = "decide"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The status and what it is about; the record itself arrives on the standard input."""
        parser_.add_argument("--status", metavar="WORD", required=True, help="the status the decision carries")
        parser_.add_argument(
            "--about", metavar="ID,ID", default="", help="the requirements it is about, comma-separated"
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write what the standard input carries, or say why it was not written."""
        try:
            return Decided(sys.stdin.read(), args.status, args.about).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
