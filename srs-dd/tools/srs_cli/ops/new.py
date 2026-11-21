# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write a requirement under the next free number of its type and area.

    srs-dd/spec new --area CORE --type FR <<'BLOCK'
    The title of the requirement
    ```yaml
    status: deferred
    verification: T
    ```
    The system **shall** do the thing.

    **Rationale.** Why this way.
    BLOCK

The title comes first, then the block as it stands in the file; a draft with
no block under its title is refused rather than written, since what has none
is not a record anything can read back. What the
caller does not write is what it would otherwise have to look up: the number
the type is up to in that area, the file of that number's thousand — opened
here, and the area's own file moved into a directory of ranges where that is
the shape it was still in — the first file of a type the project keeps none of,
opened here as well, and the date. The identifier comes back, because
nothing else knows it yet.
"""

# file implements: FR-SPEC-090

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check, parse

SAYS = Voice("new")
STEP = 10
# <TYPE>-<AREA>-<NNN>: what a neighbour's identifier is read apart into.
ID_SEGMENTS = 3

# implements: FR-SPEC-090
# Where a type's requirements live when none of them live anywhere yet — the
# map of the standard, which calls these names a convention, so they are a
# fallback behind what the specification already does and never ahead of it.
# `tests/new-smoke.sh` holds this copy against the standard's own table.
MAP = {
    "FR": "10-fr-{area}.md",
    "IF": "20-interfaces.md",
    "NFR": "30-nfr.md",
    "INV": "40-invariants.md",
    "CON": "40-invariants.md",
}
# srs-end: FR-SPEC-090

# implements: FR-SPEC-180
# What stands between the words for a type and the name of the area in the
# heading of a file the install writes, and so in the heading of one opened
# beside it afterwards.
AREA_MARK = " — "
# srs-end: FR-SPEC-180


class Draft:
    """The text a caller wrote: its title, its body, and the date it carries or lacks."""

    def __init__(self, text: str, today: str) -> None:
        """That text, as it arrived on the standard input, and the day it is being written on."""
        self.lines = text.replace("\r\n", "\n").split("\n")
        self.today = today

    def title(self) -> str:
        """The first line that says anything, which is the requirement's title."""
        for line in self.lines:
            if line.strip():
                return line.strip()
        return ""

    def body(self) -> list[str]:
        """Everything under the title, as it was written."""
        for index, line in enumerate(self.lines):
            if line.strip():
                return self.lines[index + 1 :]
        return []

    def opens_a_block(self) -> bool:
        """Whether a metadata block stands under the title, by the rule the parser opens one by.

        A title with nothing under it is written as readily as a record and
        leaves a file the checker refuses, so the rule asked here is the
        parser's own rather than a second spelling of it.
        """
        return any(parse.RE_FENCE_OPEN.match(line) for line in self.body())

    def dated(self) -> list[str]:
        """The body with `created` in its metadata block, where the caller left it out.

        The standard requires the date of every requirement, and the day meant
        is the day of writing, so a caller who left it out gets today rather
        than a refusal.
        """
        body = self.body()
        if any(line.startswith("created:") for line in body):
            return body
        for index, line in enumerate(body):
            if line.strip() == "```" and index:
                return [*body[:index], f"created: {self.today}", *body[index:]]
        return body

    def fields(self) -> dict[str, str]:
        """The metadata of the record this draft would become, keyed by field name.

        Read off the dated body rather than the text as it arrived, so a key the
        operation supplies is present here exactly as it will be in the file.
        The block ends where the parser ends it; a line that is no `key: value`
        is nothing this reads, and the checker has the rules for it.
        """
        written: dict[str, str] = {}
        opened = False
        for line in self.dated():
            if parse.RE_FENCE_OPEN.match(line) and not opened:
                opened = True
                continue
            if opened and parse.RE_FENCE_CLOSE.match(line):
                break
            if opened and ":" in line:
                key, value = line.split(":", 1)
                written[key.strip()] = value.strip()
        return written


class Placing:
    """Where the next requirement of a type and area goes: its number, and its file."""

    def __init__(self, specification: check.Specification, kind: str, area: str) -> None:
        """The specification to read, and the type and area the new record belongs to."""
        self.specification = specification
        self.kind = kind
        self.area = area
        self.files = specification.files()
        self.at: dict[int, int] = {}

    def taken(self) -> dict[int, str]:
        """Every number this type already holds in this area, with the file holding it.

        The line each of them opens at is kept as well: a record written
        beside one goes where that one ends, and nothing else knows where
        that is.
        """
        held: dict[int, str] = {}
        for full, rel in self.files:
            for record in self.specification.parse_file(full, rel, []):
                kind, area, number = record.id.split("-", 2)
                if kind == self.kind and area == self.area:
                    held[int(number)] = full
                    self.at[int(number)] = record.line
        return held

    def number(self, held: dict[int, str]) -> int:
        """The next free number, in the steps the standard keeps."""
        return max(held) + STEP if held else STEP

    # implements: FR-SPEC-100
    def between(self, neighbour: int, held: dict[int, str]) -> int | None:
        """A free number between that one and the next its type holds, or None where there is no room.

        The midpoint where it is whole and free, which is what a sequence in
        tens leaves room for; two records already a step apart leave none,
        and that is a refusal rather than the next ten.
        """
        after = sorted(number for number in held if number > neighbour)
        ceiling = after[0] if after else neighbour + STEP
        room = [number for number in range(neighbour + 1, ceiling) if number not in held]
        if not room:
            return None
        return room[len(room) // 2]

    # srs-end: FR-SPEC-100

    def file_for(self, number: int, held: dict[int, str]) -> str | None:
        """The file whose range holds that number, out of the files the area already uses.

        Read off the rule the checker reports a number outside its file by,
        rather than guessed: a file under `specs/` holds 000-999, and a file
        in a directory holds the range its name states. None where the area
        has outgrown every file it holds, which is what `opened` is for.
        """
        for where in dict.fromkeys(held.values()):
            low, high, kind = check.file_range_of(self._rel(Path(where)))
            if kind and low is not None and high is not None and low <= number <= high:
                return where
        return self._by_map(number)

    def _by_map(self, number: int) -> str | None:
        """The file the standard's map names for this type, opened where the project keeps none of it.

        Only for a first requirement of its type: the names are a convention
        the project may have cut another way, so what the project already uses
        is read first and this stands behind it.
        """
        template = MAP.get(self.kind, "")
        if not template:
            return None
        named = template.format(area=self.area.lower())
        low, high, kind = check.file_range_of(f"{self.specification.project.specs.name}/{named}")
        if not kind or low is None or high is None or not low <= number <= high:
            return None
        candidate = self.specification.project.specs / named
        if candidate.exists():
            return str(candidate)
        return self._opened_first(candidate, template)

    # implements: FR-SPEC-180
    def _opened_first(self, candidate: Path, template: str) -> str | None:
        """That file opened, with the heading a file of this type carries elsewhere in the project.

        An area is declared whenever the project needs one and holds no file
        until something writes into it, so the first requirement of a type
        there is what opens the file; opening it by hand is the one step of
        writing a requirement that was left to the caller.
        """
        heading = self._words(template)
        if not heading:
            return None
        candidate.write_text(heading, encoding="utf-8")
        return str(candidate)

    def _words(self, template: str) -> str:
        """The heading for a new file of this type, in the words the project gives that type.

        Copied from a file the project already keeps requirements of this type
        in, because a heading worded here would be the framework's English in
        a specification that is written in whatever language the project
        chose. Where the map names one file for the whole type that heading is
        the whole of it; where it names one file per area, the name of the
        area follows it as the install wrote the first of them. Nothing of
        this type anywhere means nothing to copy, and the caller is told that
        the file is theirs to open.
        """
        for full, rel in self.files:
            if not any(record.id.startswith(f"{self.kind}-") for record in self._records(full, rel)):
                continue
            heading = self._heading(Path(full)).strip()
            if not heading:
                continue
            if "{area}" not in template:
                return heading + "\n"
            return f"{heading.split(AREA_MARK)[0]}{AREA_MARK}{self.area.lower()}\n"
        return ""

    def _records(self, full: str, rel: str) -> list[check.Requirement]:
        """What that file holds, read through the checker's own parser."""
        return self.specification.parse_file(full, rel, [])

    # srs-end: FR-SPEC-180

    # implements: FR-SPEC-110, FR-SPEC-120
    def opened(self, number: int, held: dict[int, str]) -> str | None:
        """The file that number's range needs, made where the area has outgrown the ones it has.

        The two shapes an area is ever in, and nothing else: one file, which
        becomes a directory holding the range it held, or a directory of
        ranges, which gains the next one. An area cut some other way — several
        files by subject, which the growth rule permits — is left to the
        project, because the name of the next file is computed and there is no
        computing which of several files the next range follows.
        """
        if not held:
            return None
        source = Path(held[max(held)])
        low, high, kind = check.file_range_of(self._rel(source))
        if kind == "plain":
            if len(set(held.values())) > 1 or low is None or high is None:
                return None
            source = self._split(source, low, high)
        elif kind != "named":
            return None
        thousand = number - number % check.THOUSAND
        target = source.parent / f"{thousand:03d}-{thousand + check.THOUSAND - 1:03d}.md"
        if not target.exists():
            target.write_text(self._heading(source), encoding="utf-8")
        return str(target)

    def _split(self, source: Path, low: int, high: int) -> Path:
        """That file moved whole into a directory of its own name, under the range it held.

        Nothing inside it changes, so the checker reads the same requirements
        out of it afterwards and git sees the move for what it is.
        """
        directory = source.parent / source.stem
        directory.mkdir()
        moved = directory / f"{low:03d}-{high:03d}.md"
        source.rename(moved)
        return moved

    @staticmethod
    def _heading(source: Path) -> str:
        """What a file of this area opens with, taken from the one the area already wrote.

        The area's own heading rather than one worded here: a file of a
        project's own says what the project calls that area, and the ranges
        after the first are the same area under another name of file.
        """
        for line in source.read_text(encoding="utf-8").split("\n"):
            if line.startswith("# "):
                return line + "\n"
        return ""

    def _rel(self, where: Path) -> str:
        """That file as the rule about ranges reads a path — from the directory holding `specs/`."""
        return str(where.relative_to(self.specification.project.specs.parent))

    # srs-end: FR-SPEC-110, FR-SPEC-120

    def nowhere(self, number: int, held: dict[int, str]) -> str:
        """Why that number has no file, in the words of whichever of the two reasons it is.

        An area holding none of this type yet has no heading anywhere to copy
        where the project words that type nowhere; an area already holding
        some of it is cut into files of the project's own, and which of them
        the next range follows is not for this to compute. Both end in the
        same act, and a caller told the wrong reason takes the wrong one.
        """
        identifier = f"{self.kind}-{self.area}-{number:03d}"
        if not held:
            return (
                f"{identifier} is the first {self.kind} in {self.area}, and no file of this project "
                f"holds {self.kind} to take a heading from: the file the map names is not opened "
                "without one, and the words of a heading are the project's. "
                "A file of a project's own is a project's to open"
            )
        return (
            f"{identifier} belongs in no file this project keeps — {self.area} is cut into files of its "
            "own rather than into the ranges that grow by themselves, and which of them the next range "
            "follows is not for this to compute. A file of a project's own is a project's to open"
        )


# implements: FR-SPEC-100
class Page:
    """The file a record is written into, and the place in it that record takes."""

    def __init__(self, where: str) -> None:
        """That file, read as the lines it holds."""
        self.path = Path(where)
        self.lines = self.path.read_text(encoding="utf-8").rstrip("\n").split("\n")

    def ends(self, opened: int) -> int:
        """The line the record opening at that 1-based line ends before.

        The walk is the parser's own — its heading and its way past a fenced
        block — so a heading written inside an example is no heading here
        either, and the end of the file ends the last record.
        """
        index = opened
        while index < len(self.lines):
            if parse.RE_FENCE.match(self.lines[index]):
                index = parse.skip_fence(self.lines, index)
                continue
            if parse.RE_ANY_HEADING.match(self.lines[index]):
                return index
            index += 1
        return len(self.lines)

    @staticmethod
    def _apart(lines: list[str]) -> list[str]:
        """Those lines with the blank ones at their end taken off.

        One blank line stands between two records, and it is this write that
        puts it there: an end that already carried one and a record that
        arrived carrying one would otherwise add up to two.
        """
        kept = list(lines)
        while kept and not kept[-1].strip():
            kept.pop()
        return kept

    def written(self, block: list[str], after: int = 0) -> None:
        """That block put in after the record opening at that line, or at the end of the file where none.

        A number between tens is for a record that belongs beside another, and
        a record appended to the end of the file is beside nothing a reader
        can see.
        """
        at = self.ends(after) if after else len(self.lines)
        tail = self.lines[at:]
        body = [*self._apart(self.lines[:at]), "", *self._apart(block)]
        if tail:
            body += ["", *tail]
        self.path.write_text("\n".join(body).rstrip("\n") + "\n", encoding="utf-8")


# srs-end: FR-SPEC-100
class Written:
    """One call: the draft, where it goes, and what the answer says."""

    def __init__(self, kind: str, area: str, text: str, beside: str = "") -> None:
        """That type and area — or the neighbour both are read off — carrying the text the caller wrote."""
        self.beside = beside
        self.kind = kind
        self.area = area
        self.neighbour: int | None = None
        segments = beside.split("-", ID_SEGMENTS - 1)
        if len(segments) == ID_SEGMENTS and segments[2].isdigit():
            self.kind, self.area, number = segments
            self.neighbour = int(number)
        self.draft = Draft(text, datetime.date.today().isoformat())  # noqa: DTZ011 — the day of whoever writes it
        self.specification = check.Specification()

    def _refused(self) -> Answer | None:
        """What is wrong with the call before anything is placed, or None."""
        configuration = self.specification.configuration
        if self.beside and self.neighbour is None:
            return SAYS.refuses(f"{self.beside} is no identifier: --beside takes one of the form FR-AREA-010")
        if self.area not in configuration.areas:
            known = ", ".join(configuration.areas)
            return SAYS.refuses(f"no area {self.area} — the project declares {known}")
        if self.kind not in check.TYPES:
            known = ", ".join(check.TYPES)
            return SAYS.refuses(f"no type {self.kind} — the format declares {known}")
        if not self.draft.title():
            return SAYS.refuses("nothing on the standard input: the title comes first, then the block")
        if not self.draft.opens_a_block():
            return SAYS.refuses("no metadata block under the title: what has none is not a record the checker can read")
        return self._block(configuration)

    def _block(self, configuration: check.Configuration) -> Answer | None:
        """What is wrong with the record the draft would become, or None.

        Both rules are the format's own, read where the checker reads them: a
        record this refuses is one the next check would have refused, and the
        caller hears it before a file is opened rather than a call later.
        """
        written = self.draft.fields()
        # implements: FR-SPEC-140
        absent = [key for key in check.REQUIRED_FIELDS if key not in written]
        if absent:
            return SAYS.refuses(
                f"the block carries no {', '.join(absent)} — the format requires "
                f"{', '.join(check.REQUIRED_FIELDS)} of every requirement",
            )
        # srs-end: FR-SPEC-140
        # implements: FR-SPEC-130
        permitted = check.Permitted(configuration)
        for name, value in written.items():
            refusal = permitted.refusal(name, value)
            if refusal is not None:
                return SAYS.refuses(refusal)
        # srs-end: FR-SPEC-130
        return None

    def answer(self) -> Answer:
        """The identifier written, or the reason nothing was."""
        refused = self._refused()
        if refused is not None:
            return refused
        placing = Placing(self.specification, self.kind, self.area)
        held = placing.taken()
        if self.neighbour is not None:
            # implements: FR-SPEC-100
            neighbour = self.neighbour
            if neighbour not in held:
                return SAYS.refuses(f"no requirement {self.beside} to write beside")
            room = placing.between(neighbour, held)
            if room is None:
                return SAYS.refuses(
                    f"no number between {self.beside} and the next one its area holds — "
                    "a record beside it has nowhere to go, and the next ten is not beside anything",
                )
            number, where = room, held[neighbour]
            # srs-end: FR-SPEC-100
        else:
            number = placing.number(held)
            where = placing.file_for(number, held) or placing.opened(number, held)
        if where is None:
            return SAYS.refuses(placing.nowhere(number, held))
        identifier = f"{self.kind}-{self.area}-{number:03d}"
        body = self.draft.dated()
        if body and body[0].strip():
            body = ["", *body]
        block = [f"### {identifier} — {self.draft.title()}", *body]
        follows = placing.at[self.neighbour] if self.neighbour is not None else 0
        Page(where).written(block, after=follows)
        # implements: INV-SPEC-190
        # The identifier alone, which is the one thing about this record nothing
        # else knows yet; where it landed is the tooling's business.
        return Answer(text=f"{identifier} written")
        # srs-end: INV-SPEC-190


# implements: FR-DB-020, FR-DB-040
# The third operation that writes requirement blocks, and the one a caller
# reaches for most: a new requirement is the commonest write a specification
# takes, and the two lookups before it — the number and the file — are what
# this computes (ADR-0009).
@operation
class New:
    """Write a requirement under the next free number of its type and area."""

    name = "new"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The type and the area; the text itself arrives on the standard input."""
        where = parser_.add_mutually_exclusive_group(required=True)
        where.add_argument("--area", metavar="AREA", help="an area the project declares; needs --type")
        # implements: FR-SPEC-100
        where.add_argument(
            "--beside", metavar="ID", default="", help="a requirement to write beside, which gives the type and area"
        )
        # srs-end: FR-SPEC-100
        parser_.add_argument("--type", dest="kind", default="", metavar="TYPE", help="FR, NFR, IF, INV or CON")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write what the standard input carries, or say why it was not written."""
        try:
            if args.area and not args.kind:
                return SAYS.refuses("--area needs --type: a number runs per type within an area")
            return Written(args.kind, args.area, sys.stdin.read(), beside=args.beside).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
