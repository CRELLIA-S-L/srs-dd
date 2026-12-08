# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Replace one part of what a record says.

    srs-dd/spec rewrite FR-CORE-020 rationale <<'TEXT'
    Why it is built this way, in as many paragraphs as it takes.
    TEXT

The parts are named as a reading prints them: `statement` and `rationale` of
a requirement or of a record of the architecture layer, `statement` and
`decision` of a question. The marker opening a
rationale or a decision is this operation's and not the caller's — it is a
word the project declares, and a caller writing it back would be writing the
framework's English into a specification in another language.

A record whose format names no part of its prose is cut into sections by its
own headings, and the part is the heading as that record spells it; a heading
the record does not carry is answered with the ones it does.

Everything else of the record stays as it was: its other part, its metadata
block, its heading, and every record around it.
"""

# file implements: FR-SPEC-230

from __future__ import annotations

import argparse
import re
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Stream, Voice, article
from srs_cli.read import check, parse

SAYS = Voice("rewrite")


# implements: FR-SPEC-230
class Record:
    """One record in its file: where its prose stands, and the part of it a call replaces."""

    def __init__(self, path: Path, identifier: str, heading: re.Pattern[str]) -> None:
        """That file, the record inside it, and the heading it stands under."""
        self.path = path
        self.identifier = identifier
        self.heading = heading
        self.lines: list[str] = []

    def __repr__(self) -> str:
        """The record, which is what the call addressed."""
        return f"Record({self.identifier})"

    def replacing(self, part: check.Part, text: str) -> bool:
        """Replace that part with that text, and say whether the record's prose was found."""
        self.lines = self.path.read_text(encoding="utf-8").split("\n")
        opened = self._opens()
        if opened is None:
            return False
        prose = self._prose(opened)
        if prose is None:
            return False
        first, last = prose
        standing, held = self._part(part, first, last)
        body = part.written(text, standing)
        kept = [*self.lines[: held[0]], *body, *self.lines[held[1] :]]
        self.path.write_text("\n".join(kept), encoding="utf-8")
        return True

    def _opens(self) -> int | None:
        """The index of the record's heading, found by the parser's own walk over fences."""
        index = 0
        while index < len(self.lines):
            if parse.RE_FENCE.match(self.lines[index]):
                index = parse.skip_fence(self.lines, index)
                continue
            found = self.heading.match(self.lines[index])
            if found and found.group(1) == self.identifier:
                return index
            index += 1
        return None

    def _prose(self, opened: int) -> tuple[int, int] | None:
        """Where the record's prose begins and ends: under its metadata block, up to the next heading.

        A record with no metadata block has no prose this can place, because
        what stands under its heading is what the block would have been and
        the checker refuses the record anyway.
        """
        index = opened + 1
        begun = None
        while index < len(self.lines):
            line = self.lines[index]
            if parse.RE_ANY_HEADING.match(line):
                break
            if parse.RE_FENCE.match(line):
                end = parse.skip_fence(self.lines, index)
                if begun is None:
                    begun = end
                index = end
                continue
            index += 1
        return (begun, index) if begun is not None else None

    def _part(self, part: check.Part, first: int, last: int) -> tuple[str, tuple[int, int]]:
        """The marker that part already carries, and the lines it stands in.

        A part a marker opens runs from that marker to whatever opens another
        part of this kind or to the end of the prose; the part with no marker
        is what stands before the first of them. A part the record does not
        carry yet is an empty span where it belongs — after the part before
        it, which is where a reader expects to meet it.
        """
        openings = [index for index in range(first, last) if part.opens_another(self.lines[index])]
        mine = [index for index in range(first, last) if part.opens(self.lines[index])]
        if part.marker is None:
            ends = openings[0] if openings else last
            return "", (self._after(first), self._trimmed(ends))
        if not mine:
            return "", (last, last)
        begins = mine[0]
        after = [index for index in openings if index > begins]
        standing = part.marker.match(self.lines[begins])
        return standing.group(0), (begins, self._trimmed(after[0] if after else last))

    def _after(self, first: int) -> int:
        """The first line of the prose, past the blank lines under the metadata block."""
        index = first
        while index < len(self.lines) and not self.lines[index].strip():
            index += 1
        return index

    def _trimmed(self, end: int) -> int:
        """That end, with the blank lines before it left where they were."""
        index = end
        while index > 0 and not self.lines[index - 1].strip():
            index -= 1
        return index


# srs-end: FR-SPEC-230


class Rewritten:
    """One call: the record, the part of it, and the text that replaces the part."""

    def __init__(self, identifier: str, part: str, text: str) -> None:
        """The record named, the part named, and the text the call carried."""
        self.identifier = identifier
        self.part = part
        self.text = text.replace("\r\n", "\n")
        self.specification = check.Specification()

    def __repr__(self) -> str:
        """The record and the part, which is what the answer names."""
        return f"Rewritten({self.identifier} {self.part})"

    def answer(self) -> Answer:
        """The part rewritten, or the reason it was not."""
        # implements: FR-ARCH-1015
        # The layer beside the specification is addressed too, so that a part of
        # what a record of it says is replaced by the one verb that replaces a
        # part. Its two parts are named as the specification names its own, so
        # everything below this line is the same for it as for a requirement —
        # the marker included, which is read from the specification's own
        # configuration because the layer is written in the project's language.
        addressed = Addressed(self.identifier, self.specification, layers=True)
        # srs-end: FR-ARCH-1015
        if not addressed.find():
            return SAYS.refuses(f"no record {self.identifier}")
        # implements: FR-SPEC-230
        # The record whose format names no part of its prose is cut into
        # sections it words itself, so the heading is the part and the
        # sections are read off the record rather than off a list here.
        if not addressed.kind.parts:
            return Replaced(Document(self.identifier, addressed.path), self.part, self.text).answer()
        # srs-end: FR-SPEC-230
        if self.part not in addressed.kind.parts:
            known = ", ".join(addressed.kind.parts)
            named = addressed.kind.name
            return SAYS.refuses(f"no part {self.part} of {article(named)} {named} — the format declares {known}")
        if not self.text.strip():
            return SAYS.refuses(
                f"nothing on the standard input: a {self.part} of no characters is not a rewriting but a deletion"
            )
        part = check.Part(self.part, addressed.kind, self.specification.configuration)
        record = Record(addressed.path, self.identifier, addressed.heading)
        if not record.replacing(part, self.text):
            return SAYS.refuses(f"{self.identifier} carries no metadata block, so it has no prose to rewrite")
        # implements: INV-SPEC-190
        # The record and the part, not the file they stand in: the caller
        # addressed the rewriting by identifier.
        return Answer(text=f"{self.identifier} — {self.part} rewritten")
        # srs-end: INV-SPEC-190


# implements: FR-SPEC-290
# A heading of any depth: the body of a section runs to the next heading at
# its own depth or above, so a section carrying subsections carries them as
# its body and a subsection is addressed as a section of its own.
RE_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
# A fence, which is where a line that looks like a heading is not one.
RE_BLOCK = re.compile(r"^\s*```")
# What a body may not be replaced through: the tables of this format are each
# written by an operation of its own. A fence is not among them — it is an
# example a document gives, and a record is addressed by its identifier or
# stands in a document this operation does not accept.
RE_ROW = re.compile(r"^\s*\|")


class Section:
    """One section of a prose document: where its heading stands, and where its body ends."""

    def __init__(self, heading: str, at: int, depth: int) -> None:
        """The heading as the document spells it, the line it stands on, and its depth."""
        self.heading = heading
        self.at = at
        self.depth = depth
        # Where the body ends is known only when the next heading at this
        # depth or above turns up, and nothing is a sound stand-in for it:
        # the last section of a document ends at the end of the file, and a
        # section whose body is empty ends on the line after its heading.
        self.ends: int | None = None
        # And where the next heading of any depth stands, which is where this
        # section's own prose ends: a section standing above subsections has
        # prose of its own above them.
        self.closes: int | None = None

    def __repr__(self) -> str:
        """The heading, which is what a call addresses it by."""
        return f"Section({self.heading})"

    def body(self, held: int) -> slice:
        """The lines this section's body stands in, in a document of that many lines."""
        return slice(self.at + 1, self.ends if self.ends is not None else held)

    def prose(self, held: int) -> slice:
        """The lines of this section's own prose, which end wherever the next heading stands."""
        return slice(self.at + 1, self.closes if self.closes is not None else held)


class Document:
    """A file cut into sections by its own headings: a prose document of the specification, or a record whose format names no part.

    The two are the same thing to the sections: a heading, a body under it,
    and the project's own words in the heading. What differs is how a call
    reaches the file — a document by its name out of a closed list, a record
    by its identifier — and how a refusal names it, which `spoken` answers.
    """

    def __init__(self, named: str, path: Path) -> None:
        """The name a call addresses it by, and the file it stands in."""
        self.named = named
        self.path = path

    @classmethod
    def prose(cls, named: str, project: check.Project) -> Document:
        """One of the prose documents of the specification, by the name a call addresses it by."""
        return cls(named, project.specs / check.PROSE[named])

    def __repr__(self) -> str:
        """The name the call used, not the file, which is this operation's business."""
        return f"Document({self.named})"

    @property
    def spoken(self) -> str:
        """How a refusal names it: a document of the specification is `the glossary`, a record is its identifier."""
        return f"the {self.named}" if self.named in check.PROSE else self.named

    @property
    def lines(self) -> list[str]:
        """The document as it stands."""
        return self.path.read_text(encoding="utf-8").split("\n")

    def sections(self, lines: list[str]) -> list[Section]:
        """Every section of the document, each knowing where its body ends.

        A heading inside a fenced block is not a heading: a document showing
        a specification's own markdown shows headings in it.
        """
        found: list[Section] = []
        fenced = False
        for index, line in enumerate(lines):
            if RE_BLOCK.match(line):
                fenced = not fenced
            if fenced:
                continue
            marked = RE_HEADING.match(line)
            if marked is None:
                continue
            depth = len(marked.group(1))
            for section in found:
                if section.ends is None and section.depth >= depth:
                    section.ends = index
            if found:
                found[-1].closes = index
            found.append(Section(marked.group(2), index, depth))
        return found

    @property
    def is_record(self) -> bool:
        """Whether a call reaches this file by a record's identifier rather than by a document's name."""
        return self.named not in check.PROSE

    # implements: FR-SPEC-230
    def body(self, lines: list[str], section: Section) -> slice:
        """The lines this operation would replace for that section of this file.

        In a record it is that section's own prose: a record words its own
        sections, and one standing above subsections carries prose above them
        which is written while they stay where they stood, because they are
        other parts of the same record. The record of a choice is of that
        shape — what was decided, then how it works and what it costs under
        it — so refusing the section above them left the one section that
        says what was decided reachable by nothing.

        In a document the body runs to the next heading at this depth or
        above, and one made of sections is refused rather than replaced: the
        document's own first heading holds every section of it.
        """
        return section.prose(len(lines)) if self.is_record else section.body(len(lines))

    # srs-end: FR-SPEC-230

    def holds(self, lines: list[str], section: Section) -> str | None:
        """What an operation of its own writes in that body, or nothing."""
        body = lines[self.body(lines, section)]
        if any(RE_ROW.match(line) for line in body):
            return "a table, which the operation that writes its rows writes"
        return None


class Replaced:
    """One call: the prose document, the section of it, and the text that replaces the body."""

    def __init__(self, document: Document, heading: str, text: str) -> None:
        """The file cut into sections, the section named, and the text the call carried."""
        self.document = document
        self.heading = heading.strip()
        self.text = text.replace("\r\n", "\n").strip("\n")

    def __repr__(self) -> str:
        """The document and the section, which is what the answer names."""
        return f"Replaced({self.document.named} {self.heading})"

    def answer(self) -> Answer:
        """The section replaced, or the reason it was not."""
        if not self.text.strip():
            return SAYS.refuses(
                "nothing on the standard input: a section of no characters is not a rewriting but a deletion"
            )
        if not self.document.path.exists():
            return SAYS.refuses(f"this project carries no {self.document.named}")
        lines = self.document.lines
        held = self.document.sections(lines)
        wanted = [section for section in held if section.heading == self.heading]
        if not wanted:
            return SAYS.refuses(self._unknown(lines, held))
        section = wanted[0]
        refused = self._refused(lines, held, section)
        if refused is not None:
            return SAYS.refuses(f"{self.heading} of {self.document.spoken} {refused}")
        ends = self.document.body(lines, section).stop
        kept = [*lines[: section.at + 1], "", *self.text.split("\n"), ""]
        self.document.path.write_text("\n".join([*kept, *lines[ends:]]).rstrip("\n") + "\n", encoding="utf-8")
        # implements: INV-SPEC-190
        # The document and the section as the call named them, not the file
        # of the specification they stand in.
        return Answer(text=f"{self.document.named} — {self.heading} rewritten")
        # srs-end: INV-SPEC-190

    def _refused(self, lines: list[str], held: list[Section], section: Section) -> str | None:
        """Why this operation will not write that body, as a refusal says it, or None where it will.

        One spelling of what the operation refuses about a section, because
        the listing a wrong heading is answered with is this same question
        asked of every section the document carries.
        """
        # implements: FR-SPEC-230
        # The heading that names a record is no part of its prose: what stands
        # under it is the head written by the operation that wrote the record,
        # and the sections of its prose stand under that.
        if self.document.is_record and held and section is held[0]:
            return (
                "names the record itself: what stands under it is the head of the record "
                "rather than prose this operation writes"
            )
        # srs-end: FR-SPEC-230
        body = self.document.body(lines, section)
        inside = [other.heading for other in held if body.start <= other.at < body.stop]
        if inside:
            return (
                f"holds the sections {', '.join(inside)}: name one of them, because a body replaced "
                "here would take them with it"
            )
        carried = self.document.holds(lines, section)
        if carried is not None:
            return f"holds {carried}"
        return None

    def _unknown(self, lines: list[str], held: list[Section]) -> str:
        """Why that heading is no section of this document, in the words the document uses.

        The headings are the project's own — one project writes `Purpose`
        where the starter another receives writes `1.1 Purpose` — so a
        caller that guessed is told the spelling rather than left to open
        the file. Only the headings this operation would write are named: a
        document's own first heading holds every section under it and a
        table's holds the table, so naming either here would answer a guess
        with a name the next call refuses.
        """
        if not held:
            return f"{self.document.spoken} carries no sections"
        refusals = [(section, self._refused(lines, held, section)) for section in held]
        writable = [section.heading for section, why in refusals if why is None]
        if not writable:
            why = "; ".join(f"{section.heading} {why}" for section, why in refusals)
            return (
                f"no section {self.heading!r} of {self.document.spoken} — it carries no section "
                f"this operation writes: {why}"
            )
        return f"no section {self.heading!r} of {self.document.spoken} — it carries {', '.join(writable)}"


# srs-end: FR-SPEC-290


# implements: FR-DB-020, FR-DB-040
# The sixth operation that writes a record of the specification, and the one
# that writes what the record says rather than what it is: a statement
# reworded as the loop closes is a call somebody makes on purpose (ADR-0009).
@operation
class Rewrite:
    """Replace one part of what a record says."""

    name = "rewrite"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The record and the part; the text itself arrives on the standard input."""
        parser_.add_argument(
            "identifier",
            metavar="WHAT",
            help="a record, e.g. FR-CORE-020 or Q-010, or a prose document: " + ", ".join(check.PROSE),
        )
        parser_.add_argument(
            "part",
            metavar="PART",
            help=(
                "statement or rationale of a requirement, statement or decision of a question, "
                "or the heading of a section of that document"
            ),
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Rewrite it, or say why it was not rewritten."""
        try:
            return cls._read(args)
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))

    @classmethod
    def _read(cls, args: argparse.Namespace) -> Answer:
        """What the call addressed: a record of the specification, or a document of its prose."""
        said = Stream().taken()
        if args.identifier in check.PROSE:
            return Replaced(Document.prose(args.identifier, check.HERE), args.part, said).answer()
        # implements: IF-SPEC-040
        # Whether the call addressed a record at all is the grammar of an
        # identifier, asked of the reading that declares it for every kind
        # the project hands one out for: a word that is no identifier is a
        # document this specification does not carry, and saying so beats
        # looking for a record under that name. Spelled here once and it
        # refused an area with a digit that the grammar allows.
        if not check.shaped(args.identifier):
            named = ", ".join(check.PROSE)
            return SAYS.refuses(
                f"{args.identifier} is neither a record's identifier nor a prose document of this "
                f"specification ({named})"
            )
        # srs-end: IF-SPEC-040
        return Rewritten(args.identifier, args.part, said).answer()


# srs-end: FR-DB-020, FR-DB-040
