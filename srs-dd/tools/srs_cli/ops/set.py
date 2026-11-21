# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write one field of one requirement, addressed by its identifier.

    srs-dd/spec set FR-CORE-020 status=implemented
    srs-dd/spec set FR-CORE-020 code=src/app.py,src/other.py
    srs-dd/spec set FR-CORE-020 title=Autosave on loss of focus

Addressed by the identifier, which is unique, immutable and never reused, so
the call needs no search to find the block and cannot land in the neighbouring
record. Everything else in the file — every other field of that block, every
other requirement, every line of prose — is written back as it was read.
"""

# file implements: FR-SPEC-080

from __future__ import annotations

import argparse
import re
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Voice
from srs_cli.read import check, parse

SAYS = Voice("set")


class Field:
    """One field of one requirement, as the block spells it.

    A list field is written in the inline form the format uses — `[a, b]` —
    and an empty value is the empty list rather than a missing key, because
    the key's absence is a different fact from its having nothing in it.
    """

    def __init__(self, name: str, value: str, kind: check.Kind | None = None) -> None:
        """The field named, the value as the call spelled it, and the kind of record it belongs to."""
        self.name = name
        self.value = value
        self.kind = kind if kind is not None else check.REQUIREMENT

    def line(self) -> str:
        """The line this field occupies inside the metadata block."""
        if self.name not in self.kind.lists:
            return f"{self.name}: {self.value}"
        return f"{self.name}: [{', '.join(check.Permitted.listed(self.value))}]"


class Block:
    """The metadata block of one requirement, rewritten with one field set.

    The file is walked rather than searched: a fenced block anywhere is
    stepped over whole, as every checker steps over it, and the record is
    reached by its heading. Nothing outside its own block is rebuilt.
    """

    def __init__(self, path: Path, identifier: str, heading: re.Pattern[str] | None = None) -> None:
        """That file, the record inside it this write is addressed to, and the heading it stands under."""
        self.path = path
        self.identifier = identifier
        self.heading = heading if heading is not None else check.RE_HEADING
        self.lines: list[str] = []
        self.out: list[str] = []
        self.index = 0
        self.written = False

    def set(self, field: Field) -> bool:
        """Write that field into that record, and say whether the record was found."""
        self.lines = self.path.read_text(encoding="utf-8").split("\n")
        self.out, self.index, self.written = [], 0, False
        self._walk(field)
        if self.written:
            self.path.write_text("\n".join(self.out), encoding="utf-8")
        return self.written

    def _walk(self, field: Field) -> None:
        """The file from its first line, copying out until the record is reached."""
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if parse.RE_FENCE.match(line):
                end = parse.skip_fence(self.lines, self.index)
                self.out.extend(self.lines[self.index : end])
                self.index = end
                continue
            self.out.append(line)
            self.index += 1
            heading = self.heading.match(line)
            if heading and heading.group(1) == self.identifier:
                self._record(field)

    def _record(self, field: Field) -> None:
        """From under the heading to the end of the metadata block."""
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if parse.RE_ANY_HEADING.match(line):
                return  # no block under this heading; nothing to write into
            if parse.RE_FENCE_OPEN.match(line):
                self._fields(field)
                return
            if parse.RE_FENCE.match(line):
                end = parse.skip_fence(self.lines, self.index)
                self.out.extend(self.lines[self.index : end])
                self.index = end
                continue
            self.out.append(line)
            self.index += 1

    def _fields(self, field: Field) -> None:
        """The block itself: the field replaced where it stands, appended where it does not."""
        self.out.append(self.lines[self.index])
        self.index += 1
        replaced = False
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if parse.RE_FENCE_CLOSE.match(line):
                if not replaced:
                    self.out.append(field.line())
                self.out.append(line)
                self.index += 1
                self.written = True
                return
            if line.split(":", 1)[0].strip() == field.name:
                self.out.append(field.line())
                replaced = True
            else:
                self.out.append(line)
            self.index += 1


class Name:
    """The heading of one record, rewritten with another title under the same identifier.

    The line is rebuilt from where its own title starts, so the hashes, the
    spacing and the dash the record was written with are the ones it keeps: a
    write that composed the heading itself would quietly normalise a project's
    own spelling. A heading written with no separator at all is given the one
    the format shows, because there is nothing there to keep.
    """

    def __init__(self, path: Path, identifier: str, heading: re.Pattern[str] | None = None) -> None:
        """That file, the record whose heading this write is addressed to, and the heading it is found by."""
        self.path = path
        self.identifier = identifier
        self.heading = heading if heading is not None else check.RE_HEADING

    def __repr__(self) -> str:
        """The record, which is what a refusal about this write names."""
        return f"Name({self.identifier})"

    def set(self, title: str) -> bool:
        """Write that title into that record's heading, and say whether the heading was found."""
        lines = self.path.read_text(encoding="utf-8").split("\n")
        out: list[str] = []
        index, written = 0, False
        while index < len(lines):
            line = lines[index]
            if parse.RE_FENCE.match(line):
                end = parse.skip_fence(lines, index)
                out.extend(lines[index:end])
                index = end
                continue
            found = self.heading.match(line)
            if not written and found is not None and found.group(1) == self.identifier:
                out.append(self._line(line, found, title))
                written = True
            else:
                out.append(line)
            index += 1
        if written:
            self.path.write_text("\n".join(out), encoding="utf-8")
        return written

    @staticmethod
    def _line(line: str, found: re.Match[str], title: str) -> str:
        """The heading with its title replaced, and with the separator it already carried."""
        between = line[found.end(1) : found.start(2)]
        return line[: found.end(1)] + (between if between.strip() else " — ") + title


class Write:
    """One call of this operation: where the record is, and what the write says."""

    def __init__(self, identifier: str, assignment: str) -> None:
        """The record named, and the `field=value` the call carried."""
        self.identifier = identifier
        self.assignment = assignment
        self.specification = check.Specification()

    def answer(self) -> Answer:
        """The field written, or the reason it was not."""
        if "=" not in self.assignment:
            return SAYS.refuses(f"{self.assignment} is not field=value")
        name, value = self.assignment.split("=", 1)
        name = name.strip()
        addressed = Addressed(self.identifier, self.specification)
        if not addressed.find():
            return SAYS.refuses(f"no record {self.identifier}")
        if name != addressed.kind.named and name not in addressed.kind.known:
            known = ", ".join(sorted({*addressed.kind.known, addressed.kind.named}))
            return SAYS.refuses(f"no field {name} of a {addressed.kind.name} — the format declares {known}")
        where = addressed.path
        # implements: FR-SPEC-130
        # After the record is found and before its file is opened, in the
        # format's own words: what a field may hold is declared once where the
        # checker reads it, so the refusal here and the error a reading would
        # have raised are the same sentence. The address is answered first — a
        # call with the wrong identifier is told that, not told about a field of
        # a record nobody has.
        refusal = check.Permitted(self.specification.configuration, addressed.kind).refusal(name, value)
        if refusal is not None:
            return SAYS.refuses(refusal)
        # srs-end: FR-SPEC-130
        return self._written(where, addressed, name, value)

    def _written(self, where: Path, addressed: Addressed, name: str, value: str) -> Answer:
        """The write itself: into the heading where that is the field it carries, into the block otherwise."""
        if name == addressed.kind.named:
            if not Name(where, self.identifier, addressed.heading).set(value.strip()):
                return SAYS.refuses(f"{self.identifier} carries no heading to write into")
        elif not Block(where, self.identifier, addressed.heading).set(Field(name, value, addressed.kind)):
            return SAYS.refuses(f"{self.identifier} carries no metadata block to write into")
        # implements: INV-SPEC-190
        # The record, not the file it sits in: the caller addressed the write by
        # identifier and the file is the tooling's business — this answer named
        # it from the root of whatever machine ran the call.
        return Answer(text=f"{self.identifier} — {name} set")
        # srs-end: INV-SPEC-190


# implements: FR-DB-020, FR-DB-040
# The second operation that writes requirement blocks, and the first a caller
# runs more than once: what is kept out of a project's specification is the
# framework writing of its own accord — a gate, a hook, an upgrade — and not a
# call somebody makes on purpose (ADR-0009).
@operation
class Set:
    """Write one field of one record, addressed by its identifier."""

    name = "set"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The record, and the field=value to write into it."""
        parser_.add_argument("identifier", metavar="ID", help="a record, e.g. FR-CORE-020 or Q-010")
        parser_.add_argument("assignment", metavar="FIELD=VALUE", help="e.g. status=implemented")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write it, or say why it was not written.

        A configuration the checker cannot work with is a call that could not
        run, as it is for every operation that reads the specification.
        """
        try:
            return Write(args.identifier, args.assignment).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
