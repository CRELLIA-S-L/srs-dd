# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture layer: its checker, its citations, its drivers, its plan, its price."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.ops.base import Page, Said, Voice
from srs_cli.read import arch, parse

SAYS = Voice("arch")
# What a record of each kind is: the word a refusal names it by, the file the
# layer keeps it in by convention, and the keys its block must carry — read
# from the layer's own declarations, never spelled a second time here.
KINDS = {
    "E": ("element", "00-elements.md", arch.REQUIRED_KEYS, arch.RE_ID),
    "M": ("move", "10-moves.md", arch.MOVE_KEYS, arch.RE_MOVE),
    "S": ("shape", "20-shapes.md", arch.SHAPE_REQUIRED, arch.RE_SHAPE),
}
# What a status may be, per kind and in the layer's own words: a move has a
# life of its own and the other two share the one every part has.
ALLOWED = {"E": arch.STATUSES, "M": arch.MOVE_STATUSES, "S": arch.STATUSES}


def pattern_of(kind: str) -> re.Pattern[str]:
    """The heading a record of that kind is found by, in the grammar every reading shares."""
    # implements: INV-SPEC-080
    # The number's grammar is read where it is declared rather than spelled
    # again here: a document that holds a record past the thousand is one
    # this has to recognise as holding one.
    return re.compile(rf"^###\s+{kind}-{parse.NUMBER}\b")
    # srs-end: INV-SPEC-080


# implements: FR-ARCH-1005
# The write beside the readings, on the layer's own noun: the layer is
# optional, and a project that declined it has neither this plugin nor the
# module it reads the records through.
class Drafted:
    """One call: the kind of record, the block and prose a caller wrote, and the layer it goes into."""

    def __init__(self, kind: str, text: str) -> None:
        """That kind, and the record as it arrived on the standard input."""
        self.kind = kind.strip().upper()
        self.said = Said(text)
        self.layer = arch.Layer()

    def __repr__(self) -> str:
        """The kind and the title, which is what a failure in a lab is about."""
        return f"Drafted({self.kind}, {self.said.title})"

    def answer(self) -> Answer:
        """The identifier written, or the reason nothing was."""
        refused = self._refusal()
        if refused is not None:
            return refused
        named, where, _, pattern = KINDS[self.kind]
        held = [record for record in self._records() if pattern.match(record.id)]
        numbers = sorted(int(record.id.rpartition("-")[2]) for record in held) or [0]
        identifier = f"{self.kind}-{numbers[-1] + arch.STEP:03d}"
        document = self._document(held, where)
        Page(document, pattern_of(self.kind)).written(self._block(identifier), opening=f"# The {named}s")
        # implements: INV-SPEC-190
        # The record, not the file of the layer it landed in.
        return Answer(text=f"{identifier} written")
        # srs-end: INV-SPEC-190

    def _refusal(self) -> Answer | None:
        """What is wrong with the call before anything is written, or None."""
        if self.kind not in KINDS:
            return SAYS.refuses(
                f"--add takes the kind of record to write and {self.kind!r} is none of them: "
                + ", ".join(f"{key} for {name}" for key, (name, *_) in sorted(KINDS.items()))
            )
        if not self.layer.arch.is_dir():
            return SAYS.refuses("this project keeps no architecture layer: there is no arch/ to write into")
        if not self.said.title:
            return SAYS.refuses("nothing on the standard input: the title comes first, then the record")
        fields, problem = self._fields()
        if problem is not None:
            return SAYS.refuses(problem)
        # implements: FR-ARCH-1005
        # The keys the layer declares for that kind, read where its checker
        # reads them: a record this writes is one the next check reads
        # without a word.
        lost = [key for key in KINDS[self.kind][2] if key not in fields]
        if lost:
            named = KINDS[self.kind][0]
            return SAYS.refuses(
                "{} {} carries {} and this block has no {}".format(
                    "an" if named[0] in "aeiou" else "a",
                    named,
                    ", ".join(KINDS[self.kind][2]),
                    ", ".join(lost),
                )
            )
        # srs-end: FR-ARCH-1005
        return self._status(fields)

    # implements: FR-SPEC-130
    # The one field of this record whose words the format fixes, refused here
    # rather than left to the check that runs after the write: a record
    # written with a status the layer does not allow leaves the layer failing
    # its own check, which is not what a call that was accepted should do.
    def _status(self, fields: dict) -> Answer | None:
        """What is wrong with the status the block carries, or nothing."""
        said = fields.get("status")
        allowed = ALLOWED[self.kind]
        if said is not None and said not in allowed:
            return SAYS.refuses(f"status {said!r} is not one a {KINDS[self.kind][0]} carries: {', '.join(allowed)}")
        return None

    # srs-end: FR-SPEC-130

    def _fields(self) -> tuple[dict, str | None]:
        """The block's keys as the one parser reads them, or what is wrong with the block."""
        body = self.said.body
        if not body or not parse.RE_FENCE_OPEN.match(body[0]):
            return {}, "the record opens with its metadata block, fenced as yaml, under the title"
        entries = parse.parse_entries(
            "\n".join([f"### {self.kind}-000 — {self.said.title}", "", *body]), "the call", [], arch.RE_HEADING
        )
        if not entries:
            return {}, "the metadata block is not one this layer can read"
        return entries[0].fields, None

    def _records(self) -> list:
        """Every record the layer holds, read as its checker reads them."""
        return arch.Records.read(self.layer).held

    def _document(self, held: list, named: str) -> Path:
        """The file the layer keeps that kind in: where they already are, or the conventional name."""
        for record in held:
            return self.layer.root / record.where.split(":")[0]
        return self.layer.arch / named

    def _block(self, identifier: str) -> list:
        """The record as it goes into the file: the heading this writes, and the body as it came."""
        return [f"### {identifier} — {self.said.title}", "", *self.said.body]


# srs-end: FR-ARCH-1005


# implements: FR-DB-020, FR-DB-040
# One verb for the layer's checker and the readings it answers beside the
# check, as the register is one verb: all of them are of the same optional
# layer, and a project without an `arch/` directory has none of them.
#
# What the layer is made of is `srs_cli.read.arch`, a module of the engine rather
# than of this plugin, imported at the top for the reason `ops/grounds.py`
# gives: the two travel together or neither travels (ADR-0093, ADR-0094).
@operation
class Arch:
    """Check the architecture layer, name its parts, or read what a cut would cost."""

    name = "arch"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The check, the three readings of a cut, and the citation."""
        parser.add_argument("--no-write", action="store_true", help="check only; the map is left as it is")
        parser.add_argument("--strict", action="store_true", help="a warning fails the check as an error does")
        parser.add_argument("--plan", action="store_true", help="what moving to the designed parts requires")
        parser.add_argument("--draft", action="store_true", help="a cut to argue with, from the files no part carries")
        parser.add_argument(
            "--price", choices=("parts", "areas", "proposed"), help="what a cut costs: links inside, out and in"
        )
        parser.add_argument(
            "--drivers",
            nargs="?",
            const="",
            metavar="E-NNN",
            help="the requirements that drive the cut, or the ones inside one part",
        )
        parser.add_argument("--cite", nargs="+", metavar="E-NNN", help="name these parts as a person is told them")
        # implements: FR-ARCH-1005
        # The one flag of this verb that writes, as the declaration of an
        # area is a flag on the verb that prints the areas: the record
        # arrives on the standard input, which is where a block and the
        # prose under it come from for every record this engine writes.
        parser.add_argument("--add", metavar="KIND", help="write a record of that kind: E, M or S")
        # srs-end: FR-ARCH-1005

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write the record the call carried, or answer the reading it asked for."""
        if args.add:
            return Drafted(args.add, sys.stdin.read()).answer()
        return cls._read(args)

    @classmethod
    def _read(cls, args: argparse.Namespace) -> Answer:
        """Ask the layer's checker for the reading the call asked for."""
        # In the order the tool itself read the flags in, so that a call
        # naming two readings answers with the same one it always did.
        layer = arch.Arch()
        if args.cite:
            return reported(layer.citations(args.cite))
        if args.drivers is not None:
            return reported(layer.drivers(args.drivers or None))
        if args.plan:
            return reported(layer.plan())
        if args.price:
            return reported(layer.price(args.price))
        if args.draft:
            return reported(layer.draft())
        return reported(layer.report(write=not args.no_write, strict=args.strict))


# srs-end: FR-DB-020, FR-DB-040
