# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Give a record no commit of the project carries another number.

    srs-dd/spec renumber FR-CORE-040 --to 015

The record moves whole — its block and its prose with it — into the file the
new number belongs in, and out of where it stood. Renumbering a published
record is refused for the reason deleting one is: an identifier is immutable
once anybody could have written it down.
"""

# file implements: FR-SPEC-250

from __future__ import annotations

import argparse
import re
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Published, Span, Voice
from srs_cli.read import check, parse

SAYS = Voice("renumber")
# <TYPE>-<AREA>-<NNN>: what a requirement's identifier is read apart into
# where the file a number belongs in is being worked out, which is the one
# question that is about a requirement's type and area rather than about a
# record.
ID_SEGMENTS = 3


# implements: FR-SPEC-250
class Renumbered:
    """One call: the record, the number it is given, and the file that number belongs in."""

    def __init__(self, identifier: str, number: str) -> None:
        """The record named, and the number the call carried."""
        self.identifier = identifier
        self.number = number.strip()
        self.specification = check.Specification()

    def __repr__(self) -> str:
        """The record and the number it would take."""
        return f"Renumbered({self.identifier} -> {self.number})"

    def answer(self) -> Answer:
        """The record renumbered, or the reason it was not."""
        addressed = Addressed(self.identifier, self.specification)
        unaddressed = self._unaddressed(addressed)
        if unaddressed is not None:
            return SAYS.refuses(unaddressed)
        wanted = self._wanted()
        if wanted is None:
            return SAYS.refuses(f"{self.number} is no number of a record: one is three digits or more, as in 015")
        held = Held(self.specification, addressed)
        if wanted in held.taken():
            return SAYS.refuses(f"{wanted} is taken, and an identifier is never reused")
        immutable = self._immutable()
        if immutable is not None:
            return SAYS.refuses(immutable)
        return self._moved(addressed, wanted, held)

    def _unaddressed(self, addressed: Addressed) -> str | None:
        """Why the record the call named can take no other number at all, or None where it can."""
        if not addressed.find():
            return f"no record {self.identifier}"
        # A decision's number is the log's and carries neither type nor area
        # (ADR-0120), so there is no file this could move it into and nothing
        # to read a new identifier off.
        if addressed.kind is check.DECISION:
            return (
                f"{self.identifier} is a decision, and a decision's number belongs to the log rather "
                "than to a type and an area: this operation has no file to move it into"
            )
        return None

    def _immutable(self) -> str | None:
        """Why a published identifier keeps its number, or None where no commit of the project carries it."""
        published = Published(self.specification.project).holds(self.identifier)
        if published is None:
            return (
                f"git could not say whether {self.identifier} was ever committed, and a published "
                "record keeps its number — nothing was written"
            )
        if not published:
            return None
        return (
            f"{self.identifier} is in the history of this project, and a published identifier is "
            "immutable: write the record anew under the number it should have had and cancel this "
            "one, so the old number keeps leading to the same place"
        )

    def _wanted(self) -> str | None:
        """The identifier the record would take: everything of its own but the number.

        The number is taken off the end rather than the identifier read apart
        into three: a requirement carries a type and an area before it and a
        question carries one segment, and what changes is the same part of
        both.
        """
        head, found, _ = self.identifier.rpartition("-")
        # implements: INV-SPEC-080
        # The grammar of a number is the parser's, so a number this writes
        # into an identifier is one every reading of the specification can
        # read back: three digits or more, without a leading zero beyond the
        # third.
        if not found or not re.fullmatch(parse.NUMBER, self.number):
            return None
        # srs-end: INV-SPEC-080
        return f"{head}-{self.number}"

    def _moved(self, addressed: Addressed, wanted: str, held: Held) -> Answer:
        """The record taken out of where it stood and written where the new number belongs."""
        where = held.file_for(wanted)
        if where is None:
            return SAYS.refuses(
                f"{wanted} belongs in no file this project keeps, and a file of a project's own is a project's to open"
            )
        span = Span(addressed.path, self.identifier, addressed.heading)
        body = span.text()
        if body is None:
            return SAYS.refuses(f"{self.identifier} stands under no heading this engine can find")
        span.cut()
        Page(Path(where)).written([body[0].replace(self.identifier, wanted, 1), *body[1:]])
        # implements: INV-SPEC-190
        # The two identifiers, not the files they stand in: what the caller
        # asked for is the record under another number.
        return Answer(text=f"{self.identifier} renumbered to {wanted}")
        # srs-end: INV-SPEC-190


class Held:
    """What the numbers of one type and area are, and which file a number of them belongs in."""

    def __init__(self, specification: check.Specification, addressed: Addressed) -> None:
        """The specification to read, and the record whose type and area a new number keeps."""
        self.specification = specification
        self.addressed = addressed

    def __repr__(self) -> str:
        """The record whose neighbours are being counted."""
        return f"Held({self.addressed.identifier})"

    def taken(self) -> dict[str, str]:
        """Every identifier of this record's kind, with the file holding it.

        A question is one of a kind with one document, so the numbers it may
        not take are the ones that document and the archive hold; a
        requirement's are the ones its own type and area hold anywhere.
        """
        if self.addressed.kind is check.QUESTION:
            return self._questions()
        return self._requirements()

    def _requirements(self) -> dict[str, str]:
        """The identifiers the specification holds, read through the one parser."""
        found: dict[str, str] = {}
        for full, rel in self.specification.files():
            for record in self.specification.parse_file(full, rel, []):
                found[record.id] = full
        return found

    def _questions(self) -> dict[str, str]:
        """The identifiers the questions hold, the archived ones among them."""
        project = self.specification.project
        documents = [project.questions] if project.questions.is_file() else []
        if project.archive.is_dir():
            documents += sorted(project.archive.rglob("*.md"))
        found: dict[str, str] = {}
        for document in documents:
            rel = document.relative_to(project.root).as_posix()
            text = document.read_text(encoding="utf-8")
            for entry in parse.parse_entries(text, rel, [], check.RE_QUESTION_HEADING):
                found[entry.id] = str(document)
        return found

    def file_for(self, wanted: str) -> str | None:
        """The file that identifier belongs in: of its thousand for a requirement, the one document for a question.

        Read off the rule the checker reports a number outside its file by,
        and out of the files this project already uses, so a project that cut
        an area another way is not given a file of this engine's choosing.
        """
        if self.addressed.kind is check.QUESTION:
            return str(self.specification.project.questions)
        number = int(wanted.rsplit("-", 1)[1])
        kind, area, _ = wanted.split("-", ID_SEGMENTS - 1)
        for identifier, where in self.taken().items():
            if not identifier.startswith(f"{kind}-{area}-"):
                continue
            low, high, named = check.file_range_of(self._rel(Path(where)))
            if named and low is not None and high is not None and low <= number <= high:
                return where
        return None

    def _rel(self, where: Path) -> str:
        """That file as the rule about ranges reads a path — from the directory holding `specs/`."""
        return str(where.relative_to(self.specification.project.specs.parent))


class Page:
    """The file a renumbered record is written into, at the end of what it already holds."""

    def __init__(self, path: Path) -> None:
        """That file, read as the lines it holds."""
        self.path = path
        self.lines = path.read_text(encoding="utf-8").rstrip("\n").split("\n")

    def __repr__(self) -> str:
        """The file the record lands in."""
        return f"Page({self.path})"

    def written(self, block: list[str]) -> None:
        """That record appended, under whatever the file already holds.

        At the end rather than in the order of the numbers, because the
        records of a file are ordered by the readings and not by the file: the
        identifiers are sorted wherever they are printed, and a record moved
        into the middle of a file would move somebody else's lines.
        """
        kept = list(self.lines)
        while kept and not kept[-1].strip():
            kept.pop()
        self.path.write_text("\n".join([*kept, "", *block]).rstrip("\n") + "\n", encoding="utf-8")


# srs-end: FR-SPEC-250


# implements: FR-DB-020, FR-DB-040
# The eighth operation that writes a record of the specification, and the
# second that reads the history before it writes: a number given before
# anybody saw the record is a correction, and after that it is a forgery
# (ADR-0009).
@operation
class Renumber:
    """Give a record no commit of the project carries another number."""

    name = "renumber"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The record, and the number it is to carry."""
        parser_.add_argument("identifier", metavar="ID", help="a record, e.g. FR-CORE-040 or Q-020")
        parser_.add_argument("--to", dest="number", required=True, metavar="NNN", help="the number it is to carry")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Renumber it, or say why it was not renumbered."""
        try:
            return Renumbered(args.identifier, args.number).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
