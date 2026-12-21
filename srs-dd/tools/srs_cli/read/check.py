# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification's checker: what it reads, what it judges, and the matrix it writes.

    srs-dd/spec check             check and rewrite 90-traceability.md
    srs-dd/spec check --no-write  check only
    srs-dd/spec check --strict    treat warnings as errors (CI)

The rules are `srs-dd/standard.md`'s; this module only enforces them, and knows
no natural language — verbs, negations and markers come from
`specs/srs-config.json`.

A module of the engine rather than a plugin, because what it reads a
specification with is what the viewer, the model and the page are written
against as well; `srs_cli/ops/check.py` is the operation, and holds what
belongs to the call (ADR-0090).
"""

# file implements: NFR-SPEC-010, NFR-CHK-010, CON-SPEC-030

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import ClassVar, Protocol

# implements: IF-CI-020
# The record shape is the one module of this package the checker cannot do
# without, and a hand install copies files one at a time (docs/install.md).
# The sentence is raised rather than printed: a module of the engine says
# what it is missing, and what that costs the run — the third exit code, and
# the loader's own report of a plugin that would not load — belongs to
# whoever was called.
try:
    from srs_cli.read import parse
except ImportError as absent:
    raise ImportError(
        "srs-dd/tools/srs_cli/read/parse.py: missing — the checker reads the record shape "
        "through it, and the two travel together. Copy the engine's package "
        "from the framework clone, or re-run tools/srs_init.py to refresh "
        "the tooling."
    ) from absent
# srs-end: IF-CI-020

# Re-exported: the number lives in the record shape (ADR-0021), the one file
# every checker — this one, the grounds and the architecture — must have.
__version__ = parse.__version__

# The project this engine was installed into. Read off this file — four
# doors up from `srs-dd/tools/srs_cli/read/` — rather than asked of the
# tooling beside it: the reading of a specification is what every other
# reading in this package is written against, and it leans on nothing
# (ADR-0090).
ROOT = Path(__file__).resolve().parents[4]

# Files in specs/ that do not contain requirements.
SKIP_FILES = {
    "README.md",
    "00-glossary.md",
    "constitution.md",
    "90-traceability.md",
    "91-open-issues.md",
    "92-baselines.md",
}
SKIP_DIRS = {"archive", "adr"}

# Fallbacks used for keys absent from specs/srs-config.json. Edit the
# config, not these constants.
DEFAULTS = {
    "code_roots": ["src"],
    "test_roots": ["tests"],
    "code_extensions": [".py", ".ts", ".tsx", ".js", ".swift", ".kt", ".go", ".rs", ".java", ".c", ".cpp", ".h", ".m"],
    "modal_verbs": ["shall", "must", "should", "may"],
    "negation_words": ["not"],
    "rationale_markers": ["Rationale"],
    "decision_markers": ["Decision needed"],
}

# The areas a project that declares none is read as declaring, each with no
# settings of its own. Edit the config, not these constants.
DEFAULT_AREAS = {"CORE": {}, "UI": {}, "API": {}, "DATA": {}, "SEC": {}}

# Every key this format defines, in the order the standard's table lists
# them. A key the project wrote beside these is the project's own business:
# nothing here reads it and no reading hands it out.
FORMAT_KEYS = (
    "areas",
    "rules",
    "project_name",
    "line_width",
    "code_roots",
    "test_roots",
    "checks_at_once",
    "code_extensions",
    "framework_url",
    "repo_url",
    "modal_verbs",
    "negation_words",
    "rationale_markers",
    "decision_markers",
)

# implements: IF-SPEC-040
# The grammar every tool reads in an identifier's middle segment, so that
# an area the configuration accepts is one an annotation can name.
RE_AREA_NAME = re.compile(f"^{parse.AREA}$")
# srs-end: IF-SPEC-040

# Every rule short of an error carries a name the project prices, in `rules` or in
# a requirement's `exempt`. Adding a name is compatible, renaming is not (ADR-0009).
# implements: IF-SPEC-020
RULES = (
    "unknown-key",
    "draft-with-code",
    "rests-on-draft",
    "rests-on-withdrawn",
    "rests-on-superseded",
    "statement-link-unlisted",
    "test-missing",
    "unlinked",
    "annotation-unknown-area",
    "annotation-superseded",
    "annotation-unlisted",
    "annotation-unpaired",
    "annotation-absent",
    "baseline-without-row",
    "file-range",
    "annotation-end-unmatched",
    "annotation-unended",
    "annotation-empty",
    "decision-unknown-requirement",
    "question-key",
    "question-unknown-record",
    "measurement-asserted",
)
# srs-end: IF-SPEC-020

# What a rule costs unpriced: `warn`, except these. A rule added at `warn` fails `--strict`
# in every project on the upgrade that brings it, so one whose harm is in some cases and
# whose cure is a line in every file arrives at `report`.
DEFAULT_SEVERITY = {"annotation-unended": "report", "measurement-asserted": "report"}

# `warn` fails a --strict run, `report` is printed and fails nothing, `off`
# is not printed at all.
SEVERITIES = ("warn", "report", "off")

TYPES = ("FR", "NFR", "IF", "INV", "CON")

# Lifecycle order; also the row order of the status table in the matrix.
STATUSES = ("draft", "deferred", "partial", "implemented", "superseded", "withdrawn")
# implements: INV-SPEC-010
# The two terminal states: a cancelled requirement is kept, not deleted, so its
# number is never free again, and the rules have nothing to say about it.
CANCELLED = ("superseded", "withdrawn")
# srs-end: INV-SPEC-010
# The two statuses that say something is built: they differ by how much.
REALIZED = ("implemented", "partial")
VERIFICATIONS = ("T", "D", "I", "A")
# The one method of the four whose conformance a suite asserts rather than
# anybody recording what they measured. Named here because three readings ask
# which method it is, and the letter written out at each of them is three
# places for one fact; it is a member of the set above, and a format that
# stopped declaring it would be a different format.
TESTED = "T"

# What the format says a key's value may be: one word out of a set, with the name
# a message gives that key, or a form spelled the way a reader writes it. The
# checker's findings and the refusals of the operations that write a block are
# both read off these, so a value refused at the write is one the read would have
# refused too, and neither carries a list of its own.
SETS = {"status": (STATUSES, "status"), "verification": (VERIFICATIONS, "verification method")}
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FORMS = {"created": (RE_DATE, "YYYY-MM-DD")}

# implements: IF-SPEC-070
# The second kind of record this specification holds, declared rather than
# judged a second time: a question's statuses, the keys it must carry and the
# keys it knows, read by the same objects that read a requirement's (ADR-0106).
QUESTION_STATUSES = ("open", "settled", "withdrawn")
QUESTION_SETS = {"status": (QUESTION_STATUSES, "status")}
QUESTION_LINKS = ("about", "settled_by")
QUESTION_REQUIRED = ("status", "created")
QUESTION_FIELDS = set(QUESTION_LINKS) | {"status", "created"}
# srs-end: IF-SPEC-070

LINK_FIELDS = ("derives_from", "refines", "depends_on", "conflicts_with")
LIST_FIELDS = (*LINK_FIELDS, "code", "tests", "exempt")
# The fields whose value is an identifier of this project, and is held to its
# grammar. Declared per kind rather than read off this list by whoever is
# asking, because another store's record carries `depends_on` and
# `superseded_by` holding identifiers of its own: the layer that keeps it
# resolves those names itself, and judging them by this grammar refused a
# part that leans on a part.
IDENTIFIER_FIELDS = (*LINK_FIELDS, "superseded_by")
SCALAR_FIELDS = ("status", "verification", "superseded_by", "created")
KNOWN_FIELDS = set(LIST_FIELDS) | set(SCALAR_FIELDS)
# The one field a record carries outside its block: a heading names the record,
# and every reading prints that name as a field of it. Declared beside the keys a
# block may carry rather than among them, because inside a block it is a key the
# checker reports as unknown, and the write that sets it rewrites the heading.
NAMED_FIELD = "title"
# The three that say why a requirement exists or what it is meaningless
# without; `conflicts_with` is none of those and stands on nothing.
GROUND_FIELDS = ("derives_from", "depends_on", "refines")

# The keys a requirement must carry; one that is neither required nor optional is
# not an error, which is how a later version adds a key.
# implements: INV-SPEC-170
# The date is here rather than optional because nothing recovers it afterwards:
# the history holds the day the commit landed, which is a different day
# (ADR-0073).
REQUIRED_FIELDS = ("status", "verification", "created")
# srs-end: INV-SPEC-170

# Keys a later format renamed or withdrew, as {old: (replacement or None, version)}.
# Reported, never rewritten (ADR-0009).
RETIRED_FIELDS: dict[str, tuple[str | None, str]] = {}

CYCLE_FIELDS = ("derives_from", "refines")

# implements: FR-CHK-240
# Walked on its own: the pair above answers why a requirement exists, this answers
# what it is meaningless without, and a path alternating them is no circle.
DEPENDENCY_FIELDS = ("depends_on",)
# srs-end: FR-CHK-240

# Capture broadly, judge strictly: RE_HEADING takes anything ID-shaped, junk
# included, and the configuration's own pattern refuses it loudly — one is
# never skipped in silence.
# implements: IF-SPEC-040
RE_HEADING = re.compile(
    r"^###\s+([A-Za-z][A-Za-z0-9]*-[A-Za-z][A-Za-z0-9_]*-\d+"
    r"(?:-[A-Za-z0-9]+)*)\s*(?:[—–-]\s*)?(.*)$"  # noqa: RUF001 — a title is written off either dash
)
# srs-end: IF-SPEC-040

# Traceability annotations. The examples end in "srs-ignore": copied into a target,
# they would otherwise read as real annotations.
#   implements: FR-CORE-010          -> the `code` field    srs-ignore
#   verifies: FR-CORE-010, FR-UI-020 -> the `tests` field   srs-ignore
# A line containing "srs-ignore" is exempt from annotation checking.
ANNOTATED_ID = rf"[A-Z]+-{parse.AREA}-{parse.NUMBER}(?!\d)"  # implements: IF-SPEC-040
RE_ANNOTATION = re.compile(rf"\b(implements|verifies):\s*({ANNOTATED_ID}(?:\s*,\s*{ANNOTATED_ID})*)")
RE_END = re.compile(rf"\bsrs-end:\s*({ANNOTATED_ID}(?:\s*,\s*{ANNOTATED_ID})*)")
RE_FILE_SCOPE = re.compile(r"\bfile\s+(?:implements|verifies):")
RE_CODE_BEFORE = re.compile(r"[A-Za-z0-9]")
# How far a region no end marker ends runs at most: long enough for a long function,
# short enough that one annotation does not print a file whole.
REGION_BOUND = 60

RE_RANGE_NAME = re.compile(r"^(\d{3,})-(\d{3,})\.md$")
# The map's own names — `10-fr-<area>.md`, `40-invariants.md` — begin with
# two digits and a hyphen, which no range name does.
RE_MAP_NAME = re.compile(r"^\d{2}-.+\.md$")
# A file directly under specs/ is the area's own, whatever its name: the path
# is `specs/<name>.md`, which is two segments.
IN_SPECS = 2
# A thousand of numbers per file once an area has become a directory
# (ADR-0028), and the three segments an identifier is made of.
THOUSAND = 1000
ID_SEGMENTS = 3


class Project:
    """The project a reading is about: where it is, and the files of its specification.

    A reading of some other project than the one this engine was installed
    in is what the installer's adoption needs: it validates a specification
    that is not ours before it writes anything into that repository, and a
    root computed from this file would be ours (ADR-0090).
    """

    def __init__(self, root: Path | str | None = None) -> None:
        """The project at that root, or the one this command was installed in."""
        self.root = Path(root) if root is not None else ROOT

    def __repr__(self) -> str:
        """The root, so a failure in a lab says which project was read."""
        return f"Project({self.root})"

    @property
    def specs(self) -> Path:
        """Where its requirements are written."""
        return self.root / "specs"

    @property
    def config(self) -> Path:
        """Where it declares its lexicon, its areas and the price of every rule."""
        return self.specs / "srs-config.json"

    @property
    def matrix(self) -> Path:
        """Where the traceability matrix is generated."""
        return self.specs / "90-traceability.md"

    @property
    def decisions(self) -> Path:
        """Where its decisions are recorded."""
        return self.specs / "adr"

    @property
    def verification(self) -> Path:
        """Where it says how each of its requirements is verified."""
        return self.specs / "50-verification.md"

    @property
    def questions(self) -> Path:
        """Where it writes down what it has not settled yet."""
        return self.specs / "91-open-issues.md"

    @property
    def glossary(self) -> Path:
        """Where it writes down the words it uses, in its own terms."""
        return self.specs / "00-glossary.md"

    @property
    def constitution(self) -> Path:
        """Where it writes the principles it holds itself to, where it has any of its own."""
        return self.specs / "constitution.md"

    @property
    def archive(self) -> Path:
        """Where a document it has absorbed is kept for history, read for nothing."""
        return self.specs / "archive"


# The project this command was installed in, and its paths under the names
# the readings written against this module know them by: one fact each, so a
# reading of another project asks that project rather than joining a path of
# its own.
# implements: FR-SPEC-290, FR-SPEC-300
# The documents of the specification that are prose rather than records, by
# the name a caller addresses each by. Here because the format decides which
# files these are: the operation that replaces a section of one and the
# reading that says which a project lacks both read it from here, and a
# second spelling of the set is how one of them comes to know of a document
# the other does not.
#
# The constitution is not among them, and for both readers at once: its
# sections are articles, which are records with a number and a journal
# behind them, written by the operation that writes an article; and a
# project owes one only where it has principles of its own, since the
# framework ships none, so a project without one lacks nothing.
PROSE = {
    "glossary": "00-glossary.md",
    "introduction": "01-introduction.md",
    "overview": "02-overview.md",
    "verification": "50-verification.md",
}
# srs-end: FR-SPEC-290, FR-SPEC-300


# implements: FR-SPEC-310, FR-SPEC-330
# The table of recorded measurements, as the three readings of it find it. It
# is written by one operation, cleared by another and read by a rule, and the
# shape it is found by is one fact: a second spelling of it in any of the
# three is a reading that stops finding the table the day the other two still
# do. It lives beside the names of the documents above because what a
# document of the specification is, is the format's and not a caller's.
#
# The separator under the head of a table of exactly three columns, which is
# what this table is: the other tables of that document hold two, so the
# table is found by its shape and never by the words of the heading above it,
# which are the project's own sentence.
RE_THREE_COLUMNS = re.compile(r"^\|\s*:?-{3,}:?\s*\|\s*:?-{3,}:?\s*\|\s*:?-{3,}:?\s*\|\s*$")
# How many cells this table holds, which is what a reading of it asks a line
# for; the two other tables of the format hold two and say so themselves.
COLUMNS = 3
# srs-end: FR-SPEC-310, FR-SPEC-330


# implements: FR-SPEC-190, FR-SPEC-195, FR-SPEC-220, FR-SPEC-310, FR-SPEC-330
# A row of any of the format's tables, for the three the format has: the terms
# of a glossary and the files of checks hold two cells, the recorded
# measurements three. How a row is divided is one fact for all of them, and it
# lives here because an operation may import a reading while a reading may not
# import an operation.
#
# A cell carrying the character the table is made of writes it escaped, so a
# reading that divided at the raw character counted a cell that is not there:
# the row stopped being read as a row and the table ended above it. That is
# what a second spelling costs — the measurements were fixed where the defect
# was found and the glossary, written the same way, was not.
#
# The character the table is made of, where it divides two cells rather than
# standing inside one.
RE_BAR = re.compile(r"(?<!\\)\|")
# A cell that is one italicised phrase: how a table holding no record yet
# shows the shape of a row, in whatever language the project wrote it in. It
# is what the first record written takes the place of, and it is recognised by
# its shape because its words are the project's.
RE_PLACEHOLDER_CELL = re.compile(r"^\*[^*\s].*\*$")


def divided(line: str) -> list[str]:
    """The cells of one row, stripped, or nothing at all where the line is no row."""
    if not line.startswith("|"):
        return []
    return [cell.strip() for cell in RE_BAR.split(line)[1:-1]]


def escaped(text: str) -> str:
    """One cell's text with the character the table is made of left to the table."""
    return text.replace("|", "\\|")


class Row:
    """One line of a table of so many columns: whether it is a row at all, and its shape."""

    def __init__(self, line: str, columns: int = COLUMNS) -> None:
        """That line as the document holds it, and how many cells its table holds."""
        self.line = line
        self.columns = columns

    def __repr__(self) -> str:
        """The first cell, which is what the row is about."""
        return f"Row({self.named})"

    @property
    def cells(self) -> list[str]:
        """The line divided where the table divides it, which is at a character no cell escaped."""
        return divided(self.line)

    @property
    def is_row(self) -> bool:
        """Whether the line is a row of its table's columns rather than prose or another table's row."""
        return len(self.cells) == self.columns

    @property
    def named(self) -> str:
        """What stands in its first cell, which is what the row is addressed by."""
        return self.cells[0] if self.is_row else ""

    @property
    def shows_the_shape(self) -> bool:
        """Whether the row is the one a starter carries to show what a row looks like."""
        return self.is_row and all(RE_PLACEHOLDER_CELL.match(cell) for cell in self.cells)


# srs-end: FR-SPEC-190, FR-SPEC-195, FR-SPEC-220, FR-SPEC-310, FR-SPEC-330


# implements: FR-SPEC-310, FR-SPEC-330


class Recorded:
    """The recorded measurements a document holds: where the rows are, and which requirement each is of."""

    def __init__(self, lines: list[str]) -> None:
        """That document, as its lines, which is how each of the three readings holds it."""
        self.lines = lines

    def __repr__(self) -> str:
        """How many rows were found, which is what every caller asks first."""
        return f"Recorded({len(self.rows())} rows)"

    def head(self) -> int | None:
        """Where the head of the first table of three columns ends, or nothing where the document holds no such table.

        Asked apart from the rows, because a table holding no row is still
        the table: an operation that took the last row out leaves one, and a
        caller reading no rows as no table would refuse to write into a
        document it had just emptied itself.
        """
        return next((index for index, line in enumerate(self.lines) if RE_THREE_COLUMNS.match(line)), None)

    def rows(self) -> list[int]:
        """Where the rows of the first table of three columns stand, in the order the document keeps them.

        The table ends where its rows do: the prose a document carries under
        a table is not a row, and a row written after it would be read as
        prose by every renderer.
        """
        separator = self.head()
        if separator is None:
            return []
        held: list[int] = []
        for index in range(separator + 1, len(self.lines)):
            if not Row(self.lines[index]).is_row:
                break
            held.append(index)
        return held

    def of(self, named: str) -> list[int]:
        """Where the rows of that one requirement stand, newest first as the table keeps them."""
        return [index for index in self.rows() if Row(self.lines[index]).named == named]

    def counted(self) -> dict[str, int]:
        """How many rows the table holds for each requirement it names, in the order they first appear."""
        tally: dict[str, int] = {}
        for index in self.rows():
            named = Row(self.lines[index]).named
            tally[named] = tally.get(named, 0) + 1
        return tally


# srs-end: FR-SPEC-310, FR-SPEC-330

HERE = Project(ROOT)
SPECS = HERE.specs
TRACE = HERE.matrix
CONFIG = HERE.config


class ConfigurationError(Exception):
    """A configuration the checker cannot work with, naming the key that is wrong.

    Raised rather than exited on: this is a module five other readings are
    written against, and what a refusal costs — the stream it is written to
    and the code the process ends on — belongs to whoever was called.
    """

    def __init__(self, message: str) -> None:
        """The complaint, prefixed with the file it is about, as a reader sees it.

        The bare sentence is kept beside it: an operation that refuses a call
        before the file has been touched says what is wrong with the value it
        was given, and the file is not to blame for it yet.
        """
        super().__init__(f"specs/srs-config.json: {message}")
        self.complaint = message


# implements: IF-SPEC-060
# One area as the project declared it: the name is the key an identifier
# carries, and under it an object of that area's own settings, so a second
# thing an area says about itself is another key there rather than another
# list to hold level with the names.
class Area:
    """An area the project declared, validated by the name and by what it says of itself."""

    def __init__(self, name: str, settings: object) -> None:
        """Refuse a name no identifier could carry, and settings of a shape nothing reads."""
        wrong = self.refusal(name, settings)
        if wrong is not None:
            raise ConfigurationError(wrong)
        self.name = name
        self.settings = settings

    def __repr__(self) -> str:
        """The name, so a failure in a lab says which declaration was read."""
        return f"Area({self.name})"

    @property
    def description(self) -> str:
        """What this area holds, in the project's own sentence, or nothing where it wrote none."""
        return str(self.settings.get("description", ""))

    @staticmethod
    def refusal(name: str, settings: object) -> str | None:
        """What a declaration of that name and those settings is wrong about, or nothing.

        Returned rather than raised, because the same sentence answers two
        callers: a reading, where the file is the source and the complaint is
        prefixed with it, and a write, where the name came from whoever made
        the call and no file is to blame for it yet.
        """
        if not RE_AREA_NAME.match(name):
            return (
                f"area {name!r} must be uppercase letters and digits, beginning with a "
                "letter, its words joined by single underscores"
            )
        # implements: FR-CHK-300
        # An area grouped into a folder this checker skips would vanish whole.
        if name.lower() in SKIP_DIRS:
            return (
                f"area {name!r} is named like a directory the checker skips under specs/ — "
                f"specs/{name.lower()}/ — and grouped there it would vanish"
            )
        # srs-end: FR-CHK-300
        if not isinstance(settings, dict):
            return f"area {name!r} must be declared as an object of its settings"
        said = settings.get("description")
        if said is not None and not (isinstance(said, str) and said.strip()):
            return f"areas[{name!r}].description must be a non-empty string"
        return None


# srs-end: IF-SPEC-060


# implements: FR-CI-240
# How many of a project's checks run at the same time, where the word stands
# for as many as the machine can run at once and is what a project declaring
# nothing is read as declaring. The word is resolved in this reading rather
# than by whoever asks for the number, so that nothing downstream has to know
# a word was written; what the project wrote is still in `held`, which is what
# prints the settings back.
AT_ONCE = "checks_at_once"
MACHINE = "auto"


def machine_width() -> int:
    """How many checks the machine this runs on can run at the same time.

    Three readings, narrowest first: the processors this process may use,
    which the interpreter reports from Python 3.13 on; the affinity mask,
    where the operating system keeps one and the interpreter is older than
    that; and the processors the machine holds. One where a machine answers
    none of the three, because a width is not worth a traceback.

    A container's share of a processor is in none of the three — a quota of
    half a processor is reported as the whole host it runs on — so a run
    under one declares the number rather than the word.
    """
    counted = getattr(os, "process_cpu_count", None)
    if counted is not None:
        return counted() or 1
    affinity = getattr(os, "sched_getaffinity", None)
    if affinity is not None:
        return len(affinity(0)) or 1
    return os.cpu_count() or 1


# srs-end: FR-CI-240


# implements: FR-CHK-090, FR-CHK-100
# One object for what the project declared: the lexicon, the roots, the
# extensions and the price of every rule, with the patterns those decide
# built once beside them. Read once per run — `declared` below — because
# every reading of a specification asks for the same file, and a free call
# that reads it would parse the JSON per question.
class Configuration:
    """What `specs/srs-config.json` declares, validated, with the patterns it decides."""

    _declared: ClassVar[Configuration | None] = None

    def __init__(self, data: dict) -> None:
        """Validate what was read and build the patterns the lexicon decides."""
        self.held = data
        self.values = {key: self._listed(data, key, fallback) for key, fallback in DEFAULTS.items()}
        self.declarations = self._areas(data)
        self.at_once = self._width(data)  # implements: FR-CI-240
        for key in ("modal_verbs", "rationale_markers", "decision_markers"):
            if not self.values[key]:
                raise ConfigurationError(f"{key} must not be empty")
        if not self.declarations:
            raise ConfigurationError("areas must not be empty")
        self.rules = self._priced(data)
        self.identifier = re.compile(
            "^({})-({})-({})$".format("|".join(TYPES), "|".join(self.areas), parse.NUMBER)
        )  # implements: INV-SPEC-080
        # implements: FR-CHK-310
        # The same grammar found inside a line, for a field whose text is prose around
        # identifiers: the type is one of this format's five, so an element's `E-010` or
        # a hypothesis's `H-010` is not a requirement gone missing, and the area is the
        # grammar rather than the declared list, so a stale area is found and not skipped.
        self.in_text = re.compile(rf"\b(?:{'|'.join(TYPES)})-{parse.AREA}-{parse.NUMBER}(?!\d)")
        # srs-end: FR-CHK-310
        self.modal = re.compile(self._modal_pattern(), re.IGNORECASE)
        self.rationale = re.compile(rf"^\s*\*\*(?:{self._alternation(self.rationale_markers)})\.?\*\*")
        # implements: IF-SPEC-070
        # What a question has and a requirement does not: the paragraph saying
        # what has to be decided, marked by a word the project declares as a
        # rationale's is. Either punctuation inside the bold, because a
        # paragraph that opens a question reads as well with a colon as with a
        # full stop and both are in use.
        self.decision = re.compile(rf"^\s*\*\*(?:{self._alternation(self.decision_markers)})[.:]?\*\*")
        # srs-end: IF-SPEC-070

    def __repr__(self) -> str:
        """The areas, which is what a failure in a lab is usually about."""
        return f"Configuration(areas={self.areas})"

    @classmethod
    def declared(cls) -> Configuration:
        """What this project declared, read once for the length of a run."""
        if cls._declared is None:
            cls._declared = cls.load()
        return cls._declared

    @classmethod
    def load(cls, project: Project | None = None) -> Configuration:
        """Read that project's configuration file, or take the defaults where it wrote none."""
        config = (project or Project()).config
        data: dict = {}
        if config.exists():
            try:
                with config.open(encoding="utf-8") as handle:
                    data = json.load(handle)
            except ValueError as exc:
                raise ConfigurationError(f"invalid JSON — {exc}") from exc
            except OSError as exc:
                raise ConfigurationError(f"cannot read — {exc}") from exc
            if not isinstance(data, dict):
                raise ConfigurationError("the top level must be a JSON object")
        return cls(data)

    @staticmethod
    def _listed(data: dict, key: str, fallback: list[str]) -> list[str]:
        """One key's list of words, or a refusal naming the key."""
        value = data.get(key, fallback)
        if not isinstance(value, list) or not all(isinstance(word, str) and word for word in value):
            raise ConfigurationError(f"{key} must be a list of non-empty strings")
        return value

    # implements: FR-CI-240
    @staticmethod
    def _width(data: dict) -> int:
        """How many checks run at the same time, or a refusal naming the setting.

        A boolean is a whole number to Python and is not one here: a
        project that wrote `true` meant something no reading can act on,
        and the refusal is owed where the value is read rather than where
        something divides by it.
        """
        value = data.get(AT_ONCE, MACHINE)
        if value == MACHINE:
            return machine_width()
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ConfigurationError(f"{AT_ONCE} must be a whole number of one or more, or {MACHINE!r}")
        return value

    # srs-end: FR-CI-240

    @staticmethod
    def _areas(data: dict) -> list[Area]:
        """The areas this project declared, in the order it declared them."""
        value = data.get("areas", DEFAULT_AREAS)
        # implements: FR-SPEC-170
        # The refusal of the form this format used before is the one text an
        # agent in a project that has just upgraded is certain to see, and
        # the remedy is kept where the framework already writes what a
        # version expects of a project rather than spelled a second time
        # here.
        if isinstance(value, list):
            raise ConfigurationError(
                "areas is a list of names, the form before an area declared its own settings: "
                "the framework's upgrade notes say how to convert it"
            )
        # srs-end: FR-SPEC-170
        if not isinstance(value, dict):
            raise ConfigurationError("areas must be an object of area name to its settings")
        return [Area(name, settings) for name, settings in value.items()]

    @staticmethod
    def _priced(data: dict) -> dict[str, str]:
        """What the project priced each rule at, validated by name.

        By name, because a silently ignored typo looks like a rule that never
        fires.
        """
        rules = data.get("rules", {})
        if not isinstance(rules, dict):
            raise ConfigurationError("rules must be an object of rule name to severity")
        for name in sorted(rules):
            if name not in RULES:
                raise ConfigurationError(f"rules names an unknown rule {name!r}; the rules are {', '.join(RULES)}")
            if rules[name] not in SEVERITIES:
                raise ConfigurationError(f"rules[{name!r}] must be one of {'/'.join(SEVERITIES)}")
        return rules

    @staticmethod
    def _alternation(words: list[str]) -> str:
        """Those words as one alternation, each escaped."""
        return "|".join(re.escape(word) for word in words)

    def _modal_pattern(self) -> str:
        """One bolded modal verb, with a negation word either side of it inside the markers.

        Language-neutral: the bold markers are the word boundary, and the
        words themselves are the project's.
        """
        verbs = self._alternation(self.modal_verbs)
        if not self.negation_words:
            return rf"\*\*(?:{verbs})\*\*"
        negations = self._alternation(self.negation_words)
        return rf"\*\*(?:(?:{negations})\s+)?(?:{verbs})(?:\s+(?:{negations}))?\*\*"

    # implements: FR-VIEW-490
    # Keyed by what the format defines rather than by what the file holds: a
    # project may write anything into its configuration, and a reading that
    # walked the file would hand an agent whatever that is — a path of
    # somebody's machine, an address, a note to a colleague — along with the
    # areas it asked for.
    @property
    def settings(self) -> dict[str, object]:
        """What this project declared, by the keys this format defines and no others."""
        return {key: self.held[key] for key in FORMAT_KEYS if key in self.held}

    # srs-end: FR-VIEW-490

    @property
    def areas(self) -> list[str]:
        """The names of what it declared, which an identifier's middle segment is one of."""
        return [area.name for area in self.declarations]

    @property
    def code_roots(self) -> list[str]:
        """The directories the project keeps code under."""
        return self.values["code_roots"]

    @property
    def test_roots(self) -> list[str]:
        """The directories the project keeps its checks under."""
        return self.values["test_roots"]

    @property
    def code_extensions(self) -> list[str]:
        """The extensions of the files the checker reads annotations out of."""
        return self.values["code_extensions"]

    @property
    def modal_verbs(self) -> list[str]:
        """The verbs that bind a statement, in the project's own language."""
        return self.values["modal_verbs"]

    @property
    def negation_words(self) -> list[str]:
        """The words that negate one of those verbs."""
        return self.values["negation_words"]

    @property
    def rationale_markers(self) -> list[str]:
        """What marks the end of a statement and the beginning of its reasons."""
        return self.values["rationale_markers"]

    @property
    def decision_markers(self) -> list[str]:
        """What marks the paragraph of a question that says what has to be decided."""
        return self.values["decision_markers"]

    # implements: FR-CHK-160
    def severity_of(self, rule: str) -> str:
        """What this project decided that rule costs: its own price, else the format's."""
        return self.rules.get(rule, DEFAULT_SEVERITY.get(rule, "warn"))

    # srs-end: FR-CHK-160


# srs-end: FR-CHK-090, FR-CHK-100


# implements: IF-SPEC-070
class Kind:
    """One kind of record, as the format declares what its own fields may hold."""

    def __init__(self, name: str, declared: dict) -> None:
        """The kind, and the declaration of it: one mapping rather than a parameter per key.

        A kind is read from one place and is declared in one, so what it is
        made of grows by a key in that mapping rather than by an argument
        every caller of this has to be given.
        """
        self.name = name
        self.declared = declared
        self.sets = declared["sets"]
        self.required = declared["required"]
        self.known = declared["known"]
        self.lists = declared["lists"]
        self.parts = declared["parts"]
        self.named = declared["named"]
        self.inline = declared["inline"]
        self.identifiers = declared["identifiers"]

    def __repr__(self) -> str:
        """The kind, which is what a message about a field names."""
        return f"Kind({self.name})"


REQUIREMENT = Kind(
    "requirement",
    {
        "sets": SETS,
        "required": REQUIRED_FIELDS,
        "known": KNOWN_FIELDS,
        "lists": LIST_FIELDS,
        "parts": ("statement", "rationale"),
        "named": NAMED_FIELD,
        "inline": (),
        "identifiers": IDENTIFIER_FIELDS,
    },
)
QUESTION = Kind(
    "question",
    {
        "sets": QUESTION_SETS,
        "required": QUESTION_REQUIRED,
        "known": QUESTION_FIELDS,
        "lists": QUESTION_LINKS,
        "parts": ("statement", "decision"),
        "named": NAMED_FIELD,
        "inline": (),
        "identifiers": IDENTIFIER_FIELDS,
    },
)


# srs-end: IF-SPEC-070


# implements: FR-SPEC-080
# The fields a decision's head carries, as the format reads them: the two the
# reading of a head returns. A decision's date is not among them — nothing reads
# it, and a field nothing reads is not one this declares.
DECISION_FIELDS = tuple(parse.DECISION_LABELS)
DECISION_LISTS = ("related_requirements",)
# The third kind of record, and the first whose fields stand on lines of
# markdown rather than inside a block: what the format keeps on a line is
# declared beside what a block may carry, so one reading answers for both. No
# set of statuses, because a decision's is cited as written, in whatever
# language the project writes (*Workflow*, `srs-dd/standard.md`); and no part,
# because its prose is cut into sections the project words itself.
DECISION = Kind(
    "decision",
    {
        "sets": {},
        "required": (),
        "known": DECISION_FIELDS,
        "lists": DECISION_LISTS,
        "parts": (),
        "named": NAMED_FIELD,
        "inline": DECISION_FIELDS,
        "identifiers": IDENTIFIER_FIELDS,
    },
)


# srs-end: FR-SPEC-080


class Permitted:
    """What the format allows in a field, asked of the format rather than of a second list.

    One sentence per refusal, read by the checker over a block it parsed and by
    the operations that write one before they touch the file. A field the format
    says nothing about — a path — holds whatever it was given.
    """

    def __init__(self, configuration: Configuration, kind: Kind | None = None) -> None:
        """The project whose declared areas an identifier's middle segment is one of, and the kind of record asked about."""
        self.configuration = configuration
        self.kind = kind if kind is not None else REQUIREMENT

    def __repr__(self) -> str:
        """The project whose grammar it reads an identifier against, and the kind it is judging."""
        return f"Permitted({self.configuration!r}, {self.kind!r})"

    def refusal(self, name: str, value: str) -> str | None:
        """Why the format cannot hold that value in that field, or None where it can."""
        if name == self.kind.named:
            return self._of_name(name, value)
        if name in self.kind.inline:
            return self._of_line(name, value)
        text = value.strip()
        if name in self.kind.sets:
            return self._of_set(name, text)
        return self._of_spelling(name, value, text)

    def _of_spelling(self, name: str, value: str, text: str) -> str | None:
        """The value against the shapes the format spells out: a date, an identifier, a rule's name."""
        if name in FORMS:
            return self._of_form(name, text)
        # implements: FR-ARCH-1025
        # Asked of the kind rather than of this module's own list: a record of
        # the architecture layer carries `depends_on` holding an element and
        # `superseded_by` holding one too, and those names are that layer's
        # checker to resolve. A list is read as one and a scalar as itself,
        # which is the distinction the two branches here used to make by name.
        if name in self.kind.identifiers:
            return self._identifiers(name, self.listed(value) if name in self.kind.lists else [text])
        # srs-end: FR-ARCH-1025
        if name == "exempt":
            return self._rules(self.listed(value))
        return None

    @staticmethod
    def listed(value: str) -> list[str]:
        """The items of a list field, written inline as a block writes them or separated by commas as a call does.

        Only a matched pair of brackets is taken off, and only from the ends: a
        path that happens to begin with one is a path and not a list, and a
        value stripped character by character loses the end of it.
        """
        text = value.strip()
        if text.startswith("[") and text.endswith("]"):
            text = text[1:-1]
        return [item.strip() for item in text.split(",") if item.strip()]

    def unknown_rule(self, name: str) -> str:
        """What is wrong with a rule name no rule of the checker answers to."""
        return f"exempt names an unknown rule {name!r}; the rules are {', '.join(RULES)}"

    def _of_name(self, name: str, value: str) -> str | None:
        """The name a heading would carry: one line, and the record is read by it.

        Checked against the value as the call spelled it rather than against a
        stripped copy: what makes a heading unreadable is a line break inside
        it, which stripping the ends does not remove.
        """
        if not value.strip():
            return f"{name} would be empty, and the format reads a record by the name its heading carries"
        if "\n" in value or "\r" in value:
            return f"{name} {value!r} is not one line, and a heading is one line"
        return None

    def _of_line(self, name: str, value: str) -> str | None:
        """A field the format keeps on a line of its own: the line ends where the value does.

        Checked against the value as the call spelled it, for the same reason
        the name a heading carries is: a line break inside it is what stripping
        the ends does not remove, and it would end the record there. An empty
        value is refused whether the field holds a list or a scalar, which is
        where a line parts company with a block: a block writes `[]` and says
        something by it, while a label with nothing after it is read by no
        reading, and a record that names none carries no such line at all.
        """
        if "\n" in value or "\r" in value:
            return f"{name} {value!r} is not one line, and the format keeps it on one"
        if not value.strip():
            return (
                f"{name} would be empty, and the format keeps it on a line a reading reads: a label "
                "with nothing after it is read by nothing, and a record naming none carries no line"
            )
        return None

    def _of_set(self, name: str, text: str) -> str | None:
        """The value against the set the format declares for that key of this kind."""
        allowed, naming = self.kind.sets[name]
        if text in allowed:
            return None
        return f"{naming} {text!r} is not one of {'/'.join(allowed)}"

    def _of_form(self, name: str, text: str) -> str | None:
        """The value against the form the format states for that key."""
        shape, spelled = FORMS[name]
        if shape.match(text):
            return None
        return f"{name} {text!r} is not of the form {spelled}"

    def _identifiers(self, name: str, items: list[str]) -> str | None:
        """The first item that is no identifier of this project, said as a refusal."""
        for item in items:
            if not self.configuration.identifier.match(item):
                declared = ", ".join(self.configuration.areas)
                return (
                    f"{name} names {item!r}, which is no identifier of this project: "
                    f"one is <TYPE>-<AREA>-<NNN> with an area the project declares ({declared})"
                )
        return None

    def _rules(self, items: list[str]) -> str | None:
        """The first item that names no rule of the checker."""
        return next((self.unknown_rule(item) for item in items if item not in RULES), None)


# implements: FR-SPEC-230
class Part:
    """One part of a record's prose: the lines it stands in, and the marker opening it."""

    def __init__(self, name: str, kind: Kind, configuration: Configuration) -> None:
        """The part named, of that kind of record, in the words that configuration declares."""
        self.name = name
        self.kind = kind
        self.configuration = configuration

    def __repr__(self) -> str:
        """The part, of the kind it belongs to."""
        return f"Part({self.name} of a {self.kind.name})"

    @property
    def marker(self) -> re.Pattern[str] | None:
        """What opens this part, where it is a part a marker opens."""
        if self.name == "rationale":
            return self.configuration.rationale
        if self.name == "decision":
            return self.configuration.decision
        return None

    def opens(self, line: str) -> bool:
        """Whether that line opens this part."""
        marker = self.marker
        return marker is not None and marker.match(line) is not None

    def opens_another(self, line: str) -> bool:
        """Whether that line opens a part of this kind that is not this one."""
        return any(Part(name, self.kind, self.configuration).opens(line) for name in self.kind.parts)

    def written(self, text: str, standing: str) -> list[str]:
        """That text as the part's own lines, under the marker this part is opened by.

        The marker a record already carries is kept exactly as it was written:
        a project may open the paragraph with a full stop inside the bold or
        with a colon, and which of the two is the author's business rather
        than this operation's. Where the record carries no such part yet, the
        first marker the project declares is written with a full stop.
        """
        body = text.strip("\n").split("\n")
        if self.marker is None:
            return body
        if standing:
            opening = standing
        else:
            declared = (
                self.configuration.rationale_markers
                if self.name == "rationale"
                else self.configuration.decision_markers
            )
            opening = f"**{declared[0]}.**"
        return [f"{opening} {body[0]}".rstrip(), *body[1:]]


# srs-end: FR-SPEC-230


class Requirement:
    """One requirement block: where it is written, what it obliges, and what it names."""

    meta: dict

    def __init__(self, rid: str, title: str, path: str, line: int) -> None:
        """A requirement of that identifier and title, at that line of that file."""
        self.id = rid
        self.title = title
        self.path = path  # path relative to the repository root
        self.line = line  # 1-based line number of the heading
        self.meta = {}
        self.statement = ""
        # Captured for readers (the viewer and the page); the checker itself
        # judges the statement only.
        self.rationale = ""

    def __repr__(self) -> str:
        """The identifier and where it is written."""
        return f"Requirement({self.id} at {self.where})"

    def links(self, field: str) -> list[str]:
        """The requirements this one names in that field."""
        return self.meta.get(field, [])

    @property
    def where(self) -> str:
        """The file and line a finding about this requirement names."""
        return f"{self.path}:{self.line}"

    @property
    def status(self) -> str:
        """The status it carries, or nothing where it carries none."""
        return self.meta.get("status", "")

    @property
    def realized(self) -> bool:
        """Whether it says something is built."""
        return self.status in REALIZED

    # implements: FR-SPEC-320
    @property
    def asserted(self) -> bool:
        """Whether a suite is what says it holds, rather than a measurement anybody records.

        The method, read as the article about verification divides it: a
        requirement verified by test is flipped by the suite its `tests`
        field names, and verification by demonstration, inspection or
        analysis is carried out as the verification document describes. Two
        rules and one operation ask this question, so it is asked of the
        record rather than spelled out beside each of them.
        """
        return self.meta.get("verification") == TESTED

    # srs-end: FR-SPEC-320

    @property
    def cancelled(self) -> bool:
        """Whether it is kept for its number alone."""
        return self.status in CANCELLED

    @property
    def exempt(self) -> list[str]:
        """The rules this requirement is priced out of."""
        return self.meta.get("exempt") or []


# implements: FR-CHK-160
# The three lists a run fills, with the pricing beside them: a rule's finding
# goes to the warnings, to the notes or nowhere, and which of the three is
# what the project decided it costs. Written out as four parameters threaded
# through a dozen calls, that decision was made in one function and the
# lists were passed to every rule that might add to them.
class Findings:
    """What one run of the checker found: the errors, the warnings and the notes."""

    errors: list[str]
    warnings: list[str]
    reports: list[str]

    def __init__(self, configuration: Configuration) -> None:
        """A run reading the rules at the prices this configuration sets."""
        self.configuration = configuration
        self.errors = []
        self.warnings = []
        self.reports = []

    def __repr__(self) -> str:
        """How much of each, which is what a lab asserts on."""
        return f"Findings(errors={len(self.errors)}, warnings={len(self.warnings)}, notes={len(self.reports)})"

    def error(self, text: str) -> None:
        """A breach of a rule the format does not let a project price."""
        self.errors.append(text)

    def note(self, text: str) -> None:
        """Something said out loud that fails nothing."""
        self.reports.append(text)

    def rule(self, rule: str, text: str, req: Requirement | None = None) -> None:
        """One rule's finding, where the price the project set sends it.

        A requirement's own `exempt` comes first, then the project's `rules`,
        else a warning.
        """
        if req is not None and rule in req.exempt:
            return
        severity = self.configuration.severity_of(rule)
        if severity == "off":
            return
        (self.warnings if severity == "warn" else self.reports).append(text)


# srs-end: FR-CHK-160


# implements: IF-SPEC-010, FR-CHK-110, FR-CHK-250
# The specification as a set of files and the records in them. One object,
# because every question here is about one directory: which files hold
# requirements, what is written in them, and what a caller with a past
# revision in hand rather than a file reads it through.
class Specification:
    """The requirement blocks of one project: the files that hold them, and the parse."""

    def __init__(self, configuration: Configuration | None = None, project: Project | None = None) -> None:
        """A specification of that project, read in that lexicon or in the one it declared.

        The lexicon follows the project where none is given, so a reading of
        somebody else's specification is never judged in our words.
        """
        self.project = project if project is not None else Project()
        if configuration is None:
            configuration = Configuration.declared() if project is None else Configuration.load(self.project)
        self.configuration = configuration

    def __repr__(self) -> str:
        """The directory, so a failure in a lab says which specification was read."""
        return f"Specification({self.project.specs})"

    def files(self) -> list[tuple[str, str]]:
        """Every file under specs/ that may hold requirements, as (path, repository-relative path).

        Every markdown file at any depth, bar the decisions, the archive and
        the reserved names; one file or a directory of them read alike
        (ADR-0028).
        """
        found = []
        for current in sorted(self.project.specs.rglob("*.md")):
            parts = current.relative_to(self.project.specs).parts
            if any(part in SKIP_DIRS for part in parts[:-1]) or current.name in SKIP_FILES:
                continue
            found.append((str(current), current.relative_to(self.project.root).as_posix()))
        return sorted(found, key=lambda pair: pair[1])

    def parse_text(self, text: str, rel: str, errors: list[str]) -> list[Requirement]:
        """One specification file already held in memory, read through the same parser.

        So that a caller holding a past revision rather than a file reads it
        the way every other caller does.
        """
        requirements = []
        for entry in parse.parse_entries(text, rel, errors, RE_HEADING):
            req = Requirement(entry.id, entry.title, entry.path, entry.line)
            req.meta = entry.fields
            req.statement, req.rationale = self._split_body(entry.body)
            requirements.append(req)
        return requirements

    def parse_file(self, path: str, rel: str, errors: list[str]) -> list[Requirement]:
        """One specification file read off the disk."""
        with Path(path).open(encoding="utf-8") as handle:
            return self.parse_text(handle.read(), rel, errors)

    def read(self, findings: Findings) -> tuple[list[tuple[str, str]], list[Requirement]]:
        """Every requirement the specification holds, and the files they were read from.

        A file saved in some other encoding is a defect to report, not a
        stack trace to decipher.
        """
        requirements: list[Requirement] = []
        files = self.files()
        for full, rel in files:
            try:
                requirements.extend(self.parse_file(full, rel, findings.errors))
            except (OSError, UnicodeDecodeError) as exc:  # noqa: PERF203 — one unreadable file, the rest still read
                findings.error(f"{rel} — cannot read the file: {exc}")
        return files, requirements

    def _split_body(self, lines: list[str]) -> tuple[str, str]:
        """Statement and rationale, split at the first lexicon marker.

        A question about language rather than about shape. Fenced blocks are
        dropped from the statement and kept whole in the rationale.
        """
        statement = []
        index = 0
        total = len(lines)
        while index < total:
            if parse.RE_FENCE.match(lines[index]):
                index = parse.skip_fence(lines, index)
                continue
            if self.configuration.rationale.match(lines[index]):
                break
            statement.append(lines[index])
            index += 1
        rationale = lines[index:] if index < total else []
        return "\n".join(statement).strip(), "\n".join(rationale).strip()


# srs-end: IF-SPEC-010, FR-CHK-110, FR-CHK-250


# The files a project's own code and checks are kept in, which is where the
# annotations are read and what the matrix counts as covered or not. The
# roots and the extensions are the configuration's, so this is one object
# over them rather than two walks that each re-read it.
class Sources:
    """The code and test files of a project, as the configuration declares them."""

    def __init__(self, configuration: Configuration, project: Project | None = None) -> None:
        """The sources of that project, under the roots the configuration names."""
        self.configuration = configuration
        self.project = project if project is not None else Project()

    def __repr__(self) -> str:
        """The roots, which is what a surprising count is usually about."""
        return f"Sources(code={self.configuration.code_roots}, tests={self.configuration.test_roots})"

    def paths(self) -> list[str]:
        """Every source file under the code and test roots, repository-relative, each once.

        Deduplicated, because a project may keep its checks inside the
        directory it keeps its code in.
        """
        seen: list[str] = []
        for root in [*self.configuration.code_roots, *self.configuration.test_roots]:
            for rel in self._under(root):
                if rel not in seen:
                    seen.append(rel)
        return seen

    def code_paths(self) -> set[str]:
        """Every source file under the code roots alone, which is the set the matrix counts."""
        return {rel for root in self.configuration.code_roots for rel in self._under(root)}

    def _under(self, root: str) -> list[str]:
        """The source files of one root, sorted, with the dotted directories left out."""
        base = self.project.root / root
        if not base.is_dir():
            return []
        extensions = tuple(self.configuration.code_extensions)
        found = []
        for current in sorted(base.rglob("*")):
            if not current.name.endswith(extensions) or not current.is_file():
                continue
            relative = current.relative_to(self.project.root)
            if any(part.startswith(".") for part in relative.parts[:-1]):
                continue
            # Spec fields use forward slashes; normalize for comparison.
            found.append(relative.as_posix())
        return found


# implements: FR-CHK-080, FR-CHK-270, FR-CHK-280, FR-VIEW-380
# One object for one file's annotations, because every question here is about
# the same lines: what the file claims, and what each claim marks. The whole
# annotation grammar lives here, read by this module's rules and by the
# viewer; written twice it would one day be two grammars.
class Annotated:
    """One file, as the annotations in it are read: what it claims, and where each claim ends."""

    def __init__(self, path: Path | str) -> None:
        """The file at that path."""
        self.path = Path(path)

    def __repr__(self) -> str:
        """The path, which is what a finding about this file names."""
        return f"Annotated({self.path})"

    def lines(self) -> list[str]:
        """The file's lines, split on newlines alone, as the annotations are iterated.

        Not `str.splitlines()`, which also breaks on a form feed.
        """
        with self.path.open(encoding="utf-8", errors="replace") as handle:
            lines = handle.read().split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        return lines

    def annotations(self) -> list[tuple[int, str, str]]:
        """Every annotation this file carries, as (line number, keyword, id).

        Triples, because a finding has to say where.
        """
        found = []
        with self.path.open(encoding="utf-8", errors="replace") as handle:
            for lineno, line in enumerate(handle, 1):
                # A line that says so is exempt, which is what lets a file
                # document the grammar without claiming a requirement.
                if "srs-ignore" in line:
                    continue
                for match in RE_ANNOTATION.finditer(line):
                    found.extend((lineno, match.group(1), rid.strip()) for rid in match.group(2).split(","))
        return found

    def regions(self, bound: int = REGION_BOUND) -> tuple[list[dict], list[tuple[int, str, str]]]:
        """What each annotation in this file marks, and the end markers that end nothing.

        Nothing is parsed, so the reading holds in any language. Each mark is
        a dict:

            kind    "block", "line" or "file"
            lines   the lines carrying the annotation
            ids     the requirements it names
            first   the first line of the region, 1-based, inclusive
            last    the last line of the region, inclusive
            how     what ended it: "end", "next", "bound", "eof", "line", "file"
            stop    the line of the next block, where `how` is "next"
            empty   the region holds nothing but blank lines, annotations and end markers

        The second half is (line, id, why) per identifier an `srs-end:` names
        that no open block above it does, or that stands on a line with an
        annotation.
        """
        lines = self.lines()
        marks, ends, unmatched = self._scan(lines)
        self._match_ends(marks, ends, unmatched)
        self._fill(marks, lines, bound)
        return marks, unmatched

    def _scan(self, lines: list[str]) -> tuple[list[dict], list[tuple[int, list[str]]], list[tuple[int, str, str]]]:
        """One pass over the file: the marks, the end markers, and the markers that end nothing.

        A mark here carries `kind`, `lines`, `ids` and `end` (None); the
        region is filled later. Consecutive block annotations are one mark.
        """
        marks: list[dict] = []
        ends: list[tuple[int, list[str]]] = []
        unmatched: list[tuple[int, str, str]] = []
        for lineno, line in enumerate(lines, 1):
            if "srs-ignore" in line:
                continue
            found = list(RE_ANNOTATION.finditer(line))
            ending = RE_END.search(line)
            if found and ending:
                # An end marker shares no line with an annotation: the annotation stands and the
                # marker is reported as ending nothing.
                unmatched.extend(
                    (lineno, rid.strip(), "shares its line with an annotation") for rid in ending.group(1).split(",")
                )
            if found:
                self._mark(marks, lineno, line, found)
            elif ending:
                ends.append((lineno, [rid.strip() for rid in ending.group(1).split(",")]))
        return marks, ends, unmatched

    def _mark(self, marks: list[dict], lineno: int, line: str, found: list[re.Match]) -> None:
        """Hold one annotated line, joined to the block above it where it continues one."""
        ids: list[str] = []
        for match in found:
            ids += [rid.strip() for rid in match.group(2).split(",") if rid.strip() not in ids]
        kind = self._kind(line, found[0].start())
        last = marks[-1] if marks else None
        if kind == "block" and last and last["kind"] == "block" and last["lines"][-1] == lineno - 1:
            last["lines"].append(lineno)
            last["ids"] += [rid for rid in ids if rid not in last["ids"]]
            return
        marks.append({"kind": kind, "lines": [lineno], "ids": ids, "end": None})

    @staticmethod
    def _kind(line: str, at: str | int) -> str:
        """Which of the three an annotation is: the file's, a line's, or a block's."""
        if RE_FILE_SCOPE.search(line):
            return "file"
        return "line" if RE_CODE_BEFORE.search(line[: int(at)]) else "block"

    @staticmethod
    def _match_ends(
        marks: list[dict], ends: list[tuple[int, list[str]]], unmatched: list[tuple[int, str, str]]
    ) -> None:
        """Set `end` on each block its marker closes, top down, so a nested block closes first."""
        open_blocks: list[dict] = []
        events: list[tuple[int, int, object]] = sorted(
            [(mark["lines"][0], 0, mark) for mark in marks if mark["kind"] == "block"]
            + [(lineno, 1, ids) for lineno, ids in ends],
            key=lambda event: (event[0], event[1]),
        )
        for lineno, is_end, item in events:
            if not is_end:
                open_blocks.append(item)  # type: ignore[arg-type]
                continue
            closed: list[dict] = []
            for rid in item:  # type: ignore[union-attr]
                # One marker ends a block whole, so a number it spoke for never reaches a block
                # around it naming the same number.
                if any(rid in block["ids"] for block in closed):
                    continue
                block = next((block for block in reversed(open_blocks) if rid in block["ids"]), None)
                if block is None:
                    unmatched.append((lineno, rid, f"no block above it names {rid} and is still open"))
                    continue
                block["end"] = lineno
                open_blocks.remove(block)
                closed.append(block)

    def _fill(self, marks: list[dict], lines: list[str], bound: int) -> None:
        """Fill `first`, `last`, `how`, `stop` and `empty` on every mark."""
        total = len(lines)
        starts = sorted(mark["lines"][0] for mark in marks if mark["kind"] == "block")
        for mark in marks:
            start = mark["lines"][0]
            mark["stop"] = None
            if mark["kind"] == "line":
                mark.update(first=start, last=start, how="line")
            elif mark["kind"] == "file":
                mark.update(first=1, last=min(total, bound), how="file")
            elif mark["end"] is not None:
                mark.update(first=start, last=mark["end"], how="end")
            else:
                mark.update(first=start, **self._unended(mark, starts, total, bound))
        for mark in marks:
            mark["empty"] = mark["kind"] == "block" and not any(
                self._content(lines[number - 1]) for number in range(mark["first"], mark["last"] + 1)
            )

    @staticmethod
    def _unended(mark: dict, starts: list[int], total: int, bound: int) -> dict:
        """Where a region no marker ended runs to, and what stopped it."""
        start = mark["lines"][0]
        following = [number for number in starts if number > mark["lines"][-1]]
        limit = min(total, start + bound - 1)
        if following and following[0] - 1 <= limit:
            return {"last": following[0] - 1, "how": "next", "stop": following[0]}
        if limit < total:
            return {"last": limit, "how": "bound"}
        return {"last": total, "how": "eof"}

    @staticmethod
    def _content(line: str) -> bool:
        """Whether that line is something a region marks, rather than an annotation of it.

        A line marked `srs-ignore` is an example, not an annotation: a
        comment, and so content.
        """
        if "srs-ignore" in line:
            return True
        return bool(line.strip()) and not RE_ANNOTATION.search(line) and not RE_END.search(line)


# srs-end: FR-CHK-080, FR-CHK-270, FR-CHK-280, FR-VIEW-380


# implements: FR-CHK-040, FR-CHK-240
# One graph over the fields it is given, walked once: a cycle alternating two
# derivation fields is a cycle, and two walks would see neither half. The
# fields travel with the cycle so the message names them.
class Cycles:
    """The loops in one link graph of a specification."""

    def __init__(self, requirements: list[Requirement], fields: tuple[str, ...]) -> None:
        """The graph those requirements draw in those fields."""
        self.graph = {
            req.id: [(target, field) for field in fields for target in req.links(field)] for req in requirements
        }
        self.found: list[tuple[list[str], list[str]]] = []
        # 0 untouched, 1 in progress, 2 done
        self.state: dict[str, int] = {}
        self.stack: list[str] = []
        # via[i] joins stack[i] to stack[i + 1], so a cycle at `start` was drawn with
        # via[start:] and the back-edge that closed it.
        self.via: list[str] = []

    def __repr__(self) -> str:
        """How big the graph is, which is what a slow run is about."""
        return f"Cycles({len(self.graph)} requirements)"

    def all(self) -> list[tuple[list[str], list[str]]]:
        """Every cycle in the graph, as (the path round it, the fields it was drawn in)."""
        for rid in self.graph:
            if self.state.get(rid, 0) == 0:
                self._walk(rid)
        return self.found

    def _walk(self, node: str) -> None:
        """One depth-first step, holding the path that reached here."""
        self.state[node] = 1
        self.stack.append(node)
        for nxt, field in self.graph.get(node, []):
            if nxt not in self.graph:
                continue
            if self.state.get(nxt, 0) == 0:
                self.via.append(field)
                self._walk(nxt)
                self.via.pop()
            elif self.state.get(nxt) == 1:
                start = self.stack.index(nxt)
                self.found.append(([*self.stack[start:], nxt], sorted({*self.via[start:], field})))
        self.stack.pop()
        self.state[node] = 2


# srs-end: FR-CHK-040, FR-CHK-240


# implements: FR-CHK-260
def file_range_of(rel: str) -> tuple[int | None, int | None, str | None]:
    """The numbers a file's name holds, as (low, high, kind).

    000-999 ("plain") for a file under specs/ or named as the map names one,
    the stated range for `NNN-NNN.md` in a subdirectory, anything for the
    rest.
    """
    parts = rel.replace("\\", "/").split("/")
    if len(parts) == IN_SPECS:
        return 0, 999, "plain"
    match = RE_RANGE_NAME.match(parts[-1])
    if match:
        return int(match.group(1)), int(match.group(2)), "named"
    if RE_MAP_NAME.match(parts[-1]):
        return 0, 999, "plain"
    return None, None, None


# srs-end: FR-CHK-260


# Every rule the checker enforces over requirements already read, which is
# one object because all of them judge the same set against the same
# configuration and write into the same findings. Written out as one
# function, those were forty-nine branches over three lists passed to each
# of them.
#
# implements: INV-SPEC-200
# Every finding here opens with the identifier of the requirement it is
# about, never with the file and line that requirement stands at: a reader
# handed a place opens the file, and the next thing done to the record is an
# edit by hand, past every rule the operations hold. Four keep their place
# and the requirement's rationale names them — an identifier that is no
# identifier and one used twice, a number past the thousand its file holds
# and one outside the range its file's name states — because the file is
# what those are about. What holds the rule over a finding written later is
# `tests/finding-address.sh`, which reads the whole output rather than one
# message.
class Rules:
    """The judgement: every rule of the standard, over one specification."""

    def __init__(self, run: Run) -> None:
        """Judge what that run read, writing into what it found."""
        self.requirements = run.requirements
        self.configuration = run.configuration
        self.findings = run.findings
        self.project = run.project
        self.permitted = Permitted(run.configuration)
        self.by_id: dict[str, Requirement] = {}

    def __repr__(self) -> str:
        """How many requirements are being judged."""
        return f"Rules({len(self.requirements)} requirements)"

    def apply(self) -> dict[str, Requirement]:
        """Every rule, in order, and the requirements by identifier once they are judged."""
        for req in self.requirements:
            self._one(req)
        self._links()
        self._isolation()
        self._derivation_cycles()
        self._ranges()
        self._dependency_cycles()
        return self.by_id

    def _one(self, req: Requirement) -> None:
        """Every rule that reads one requirement alone."""
        self._normalize(req)
        self._identity(req)
        self._keys(req)
        self._statement(req)
        self._statement_links(req)
        self._realization(req)

    def _normalize(self, req: Requirement) -> None:
        """Coerce the fields, so later rules neither iterate a string nor crash on a list."""
        for field in LIST_FIELDS:
            value = req.meta.get(field)
            if value is not None and not isinstance(value, list):
                self.findings.error(f"{req.id} — {field} must be a bracketed list, e.g. {self._example(field)}")
                req.meta[field] = []
        for field in SCALAR_FIELDS:
            value = req.meta.get(field)
            if isinstance(value, list):
                self.findings.error(f"{req.id} — {field} must be a single value, not a list")
                req.meta[field] = value[0] if value else ""

    @staticmethod
    def _example(field: str) -> str:
        """What a bracketed list of that field looks like, for the refusal to show."""
        if field in ("code", "tests"):
            return "[src/app.py]"
        if field == "exempt":
            return f"[{RULES[0]}]"
        return "[FR-CORE-010]"

    def _identity(self, req: Requirement) -> None:
        """The identifier is well formed, unused, and the requirement has a title."""
        # implements: FR-CHK-010
        if req.id in self.by_id:
            self.findings.error(f"{req.where} — identifier {req.id} is already used at {self.by_id[req.id].where}")
        else:
            self.by_id[req.id] = req
        # srs-end: FR-CHK-010
        if not self.configuration.identifier.match(req.id):
            self.findings.error(f"{req.where} — identifier does not match <TYPE>-<AREA>-<NNN>")
        if not req.title:
            self.findings.error(f"{req.id} — requirement has no title")

    def _keys(self, req: Requirement) -> None:
        """The keys a block carries: retired, unknown, exempt by name, and the required ones."""
        for key in req.meta:
            # implements: FR-CHK-180
            if key in RETIRED_FIELDS:
                replacement, version = RETIRED_FIELDS[key]
                became = f"renamed to {replacement!r}" if replacement else "withdrawn"
                self.findings.error(f"{req.id} — key {key!r} was {became} in {version}")
            # implements: IF-SPEC-010
            # A key the format declares neither required nor optional is
            # tolerated, which is what lets a later version add one.
            elif key not in KNOWN_FIELDS:
                self.findings.rule("unknown-key", f"{req.id} — unknown field {key!r}", req)
            # srs-end: IF-SPEC-010
            # srs-end: FR-CHK-180
        for name in req.exempt:
            if name not in RULES:
                self.findings.error(f"{req.id} — {self.permitted.unknown_rule(name)}")
        # A key absent is named absent: the value check would describe the symptom.
        # implements: FR-CHK-170
        missing = {key for key in REQUIRED_FIELDS if key not in req.meta}
        for key in sorted(missing):
            self.findings.error(f"{req.id} — required key {key!r} is missing")
        # srs-end: FR-CHK-170
        self._values(req, missing)

    # implements: FR-CHK-340, FR-CHK-350
    # Only the keys that are there: one that is absent is named absent by the
    # rule above, so that the reader is not sent looking for a typo in a value
    # nobody wrote. What a key may hold is the declaration at the top of this
    # module, which the operations that write a block refuse against as well.
    # The finding names the record and not the file it is written in: the
    # identifier is what a reading of the specification is asked for, and the
    # file is a thing the tools know and a reader need not.
    def _values(self, req: Requirement, missing: set[str]) -> None:
        """Each key whose value the format declares a set or a form for."""
        for key in (*SETS, *FORMS):
            if key in missing:
                continue
            refusal = self.permitted.refusal(key, req.meta.get(key, ""))
            if refusal is not None:
                self.findings.error(f"{req.id} — {refusal}")

    # srs-end: FR-CHK-340, FR-CHK-350

    def _statement(self, req: Requirement) -> None:
        """The statement is there, and binds with exactly one verb of the lexicon."""
        if not req.statement:
            self.findings.error(f"{req.id} — no statement")
            return
        # implements: FR-CHK-020
        # The mechanical half of the rule against a compound statement; one verb carrying a
        # list of objects is as compound and out of reach here, so the invariant is inspected.
        found = len(self.configuration.modal.findall(req.statement))
        if found == 0:
            verbs = " / ".join(self.configuration.modal_verbs)
            self.findings.error(f"{req.id} — no bolded modal verb from the lexicon ({verbs})")
        elif found > 1:
            self.findings.error(f"{req.id} — {found} modal verbs, expected one: this is two requirements, split them")
        # srs-end: FR-CHK-020

    # implements: FR-CHK-330
    # The first paragraph alone, because the statement is one: anything written under it
    # and above the rationale marker is prose, and prose names what it likes.
    def _statement_links(self, req: Requirement) -> None:
        """An identifier the statement names that no link field of that requirement carries."""
        if req.cancelled or not req.statement:
            return
        carried = {target for field in LINK_FIELDS for target in req.links(field)}
        sentence = req.statement.split("\n\n")[0]
        for rid in dict.fromkeys(self.configuration.in_text.findall(sentence)):
            # A number the specification does not carry is not another requirement:
            # the advice below would turn this warning into a dangling-link error.
            if rid == req.id or rid in carried or rid not in self.by_id:
                continue
            self.findings.rule(
                "statement-link-unlisted",
                f"{req.id} names {rid} in its statement and no link field carries it: "
                "add it to derives_from, depends_on or refines",
                req,
            )

    # srs-end: FR-CHK-330

    def _realization(self, req: Requirement) -> None:
        """What a status obliges: the code field, the paths it names, and a replacement."""
        # Both realized statuses oblige the code field: they differ by how much is built.
        # implements: FR-CHK-050
        code = req.meta.get("code", [])
        if req.realized and not code:
            self.findings.error(f"{req.id} — status {req.status} but the code field is empty")
        # srs-end: FR-CHK-050
        # Implementation ahead of approval.
        # implements: FR-CHK-070
        if req.status == "draft" and code:
            self.findings.rule(
                "draft-with-code",
                f"{req.id} is draft but the code field is not empty: implementation ahead of approval",
                req,
            )
        # srs-end: FR-CHK-070
        # implements: FR-CHK-055
        for field in ("code", "tests"):
            for rel in req.meta.get(field, []):
                if not (self.project.root / rel).exists():
                    self.findings.error(f"{req.id} — {field} points to a nonexistent path {rel}")
        # srs-end: FR-CHK-055
        # Replacement for superseded requirements.
        # implements: FR-CHK-060, INV-SPEC-050
        replacement = req.meta.get("superseded_by", "")
        if req.status == "superseded" and not replacement:
            self.findings.error(f"{req.id} — status superseded without superseded_by")
        if replacement and req.status != "superseded":
            self.findings.error(f"{req.id} — superseded_by present but status is {req.status!r}")
        # srs-end: FR-CHK-060, INV-SPEC-050

    # implements: FR-CHK-030, FR-CHK-075, FR-CHK-190
    # Dangling links; approved-or-better requirements resting on drafts.
    def _links(self) -> None:
        """Every link resolves, and what a live requirement is allowed to rest on."""
        for req in self.requirements:
            for field in LINK_FIELDS:
                for target in req.links(field):
                    self._link(req, field, target)
            self._tests(req)
            self._replacement(req)

    def _link(self, req: Requirement, field: str, target: str) -> None:
        """One link of one requirement, and what the status at each end makes of it."""
        if target not in self.by_id:
            self.findings.error(f"{req.id} — link to nonexistent requirement {target}")
        elif target == req.id:
            self.findings.error(f"{req.id} — requirement links to itself")
        elif req.realized and field in GROUND_FIELDS and self.by_id[target].status == "draft":
            self.findings.rule(
                "rests-on-draft",
                f"{req.id} is {req.status} and rests on draft {target} ({field}): approve or revisit it",
                req,
            )
        elif not req.cancelled and field in GROUND_FIELDS and self.by_id[target].status == "withdrawn":
            self.findings.rule(
                "rests-on-withdrawn",
                f"{req.id} is {req.status} and rests on withdrawn {target} ({field}): "
                "re-point it, promote it, or withdraw it too",
                req,
            )
        elif not req.cancelled and field in GROUND_FIELDS and self.by_id[target].status == "superseded":
            # implements: FR-CHK-320
            # The successor is in the message because it makes the fix mechanical, which is
            # the whole difference from a withdrawal, where the resolution is a decision.
            successor = self.by_id[target].meta.get("superseded_by", "") or "its successor"
            self.findings.rule(
                "rests-on-superseded",
                f"{req.id} is {req.status} and rests on superseded {target} ({field}): re-point it at {successor}",
                req,
            )
            # srs-end: FR-CHK-320
        # Every live status: a deferred requirement whose ground was withdrawn is approved
        # work with nothing under it. `conflicts_with` is out — it stood on nothing.

    def _tests(self, req: Requirement) -> None:
        """A requirement verified by testing says which test."""
        # Only where the method is `T`, and read from this requirement.
        # implements: FR-CHK-140
        if req.realized and req.asserted and not req.meta.get("tests"):
            self.findings.rule("test-missing", f"{req.id} says verification T and lists no test", req)
        # srs-end: FR-CHK-140

    def _replacement(self, req: Requirement) -> None:
        """The successor a superseded requirement names resolves, and is not itself."""
        replacement = req.meta.get("superseded_by", "")
        if not replacement:
            return
        if replacement not in self.by_id:
            self.findings.error(f"{req.id} — link to nonexistent requirement {replacement}")
        elif replacement == req.id:
            self.findings.error(f"{req.id} — requirement links to itself")

    # srs-end: FR-CHK-030, FR-CHK-075, FR-CHK-190

    # Total isolation is the one case a missing link shows: what is written can be proved
    # to resolve, never to be complete.
    # implements: FR-CHK-150
    def _isolation(self) -> None:
        """A live requirement nothing links to and that links to nothing."""
        touched: set[str] = set()
        for req in self.requirements:
            for field in LINK_FIELDS:
                for target in req.links(field):
                    touched.add(req.id)
                    touched.add(target)
            replacement = req.meta.get("superseded_by", "")
            if replacement:
                touched.add(req.id)
                touched.add(replacement)
        for req in self.requirements:
            if req.cancelled or req.id in touched:
                continue
            self.findings.rule("unlinked", f"{req.id} is linked to nothing, and nothing links to it", req)

    # srs-end: FR-CHK-150

    def _derivation_cycles(self) -> None:
        """A loop in the links that say why a requirement exists."""
        self._cycles(CYCLE_FIELDS)

    # implements: FR-CHK-240
    # A separate walk, so a path alternating the two graphs is reported by neither; the
    # message names the field it was drawn in.
    def _dependency_cycles(self) -> None:
        """A loop in the links that say what a requirement is meaningless without."""
        self._cycles(DEPENDENCY_FIELDS)

    # srs-end: FR-CHK-240

    def _cycles(self, fields: tuple[str, ...]) -> None:
        """Every loop in one graph, each named with the fields it was drawn in."""
        for cycle, drawn in Cycles(self.requirements, fields).all():
            self.findings.error(f"cycle in {'/'.join(drawn)} links: {' → '.join(cycle)}")

    # implements: FR-CHK-260
    # A number filed in the wrong file is a name that lies to whoever opens it by eye; the
    # warning carries the move, since past 999 the area becomes a directory (ADR-0028).
    def _ranges(self) -> None:
        """Every requirement is written in the file whose name holds its number."""
        for req in self.requirements:
            low, high, kind = file_range_of(req.path)
            if low is None or high is None:
                continue
            number = parse.id_key(req.id)[1]
            if low <= number <= high:
                continue
            thousand = number // THOUSAND * THOUSAND
            wanted = f"{thousand:04d}-{thousand + 999:04d}.md" if thousand else "000-999.md"
            if kind == "plain":
                area_dir = req.path[:-3]
                self.findings.rule(
                    "file-range",
                    f"{req.where} — {req.id} is past the thousand this file holds; move the file whole "
                    f"to {area_dir}/000-999.md and open {wanted} there",
                    req,
                )
            else:
                named = Path(req.path).name[:-3]
                self.findings.rule(
                    "file-range",
                    f"{req.where} — {req.id} is outside the range this file's name states ({named}); "
                    f"it belongs in {wanted} beside it",
                    req,
                )

    # srs-end: FR-CHK-260
    # srs-end: INV-SPEC-200


class Claims:
    """What the files of a project claim: the requirements each one names, by field."""

    code: dict[str, set[str]]
    tests: dict[str, set[str]]
    annotated: set[str]

    FIELD_BY_KEYWORD: ClassVar[dict[str, str]] = {"implements": "code", "verifies": "tests"}

    def __init__(self) -> None:
        """Nothing claimed yet."""
        self.code = {}
        self.tests = {}
        self.annotated = set()

    def __repr__(self) -> str:
        """How many files were read and how many claimed anything."""
        return f"Claims({len(self.code)} files, {len(self.annotated)} annotated)"

    def read(self, rel: str) -> None:
        """Hold a file that was read, whether or not it claims anything."""
        self.code.setdefault(rel, set())
        self.tests.setdefault(rel, set())

    def by_field(self, field: str) -> dict[str, set[str]]:
        """What is claimed in that field, per file."""
        return self.code if field == "code" else self.tests

    def claim(self, field: str, rel: str, rid: str) -> None:
        """Hold one claim a file makes in that field."""
        self.by_field(field)[rel].add(rid)


# implements: FR-CHK-080
# The annotations of a project's files against the specification, the fields
# being the truth and the annotation the mirror (ADR-0014). One object,
# because the three readings — what the files claim, what a requirement
# names without the file saying so, and what neither end claims — are the
# same two sets looked at from three sides.
class Mirror:
    """The annotations the files carry, against what the specification says about them."""

    def __init__(self, run: Run) -> None:
        """Read the sources of that run's project against what it read."""
        self.requirements = run.requirements
        self.by_id = run.by_id
        self.configuration = run.configuration
        self.findings = run.findings
        self.sources = run.sources
        self.project = run.project

    def __repr__(self) -> str:
        """How many requirements the mirror is read against."""
        return f"Mirror({len(self.requirements)} requirements)"

    def claims(self) -> Claims:
        """Every annotation of every source file, cross-checked as it is read.

        One naming a cancelled requirement claims nothing.
        """
        claims = Claims()
        for rel in self.sources.paths():
            claims.read(rel)
            annotated = Annotated(self.project.root / rel)
            for lineno, keyword, rid in annotated.annotations():
                self._annotation(claims, rel, lineno, keyword, rid)
            self._regions(rel, annotated)
        return claims

    def _annotation(self, claims: Claims, rel: str, lineno: int, keyword: str, rid: str) -> None:
        """One annotation: whether it names a requirement, and whether that requirement names it."""
        where = f"{rel}:{lineno}"
        claims.annotated.add(rel)
        req = self.by_id.get(rid)
        if req is None:
            self._unknown(where, rid)
            return
        if req.cancelled:
            self.findings.rule(
                "annotation-superseded", f"{where} — annotation points at {req.status} requirement {rid}", req
            )
            return
        field = Claims.FIELD_BY_KEYWORD[keyword]
        claims.claim(field, rel, rid)
        if rel not in req.meta.get(field, []):
            self.findings.rule(
                "annotation-unlisted",
                f"{where} — file carries `{keyword}: {rid}` but is not listed in that requirement's {field} field",
                req,
            )

    def _unknown(self, where: str, rid: str) -> None:
        """An annotation naming no requirement: a number gone missing, or an example."""
        parts = rid.split("-")
        if len(parts) == ID_SEGMENTS and parts[0] in TYPES and parts[1] in self.configuration.areas:
            self.findings.error(f"{where} — annotation references unknown requirement {rid}")
            return
        self.findings.rule(
            "annotation-unknown-area",
            f"{where} — annotation references {rid} with an unknown type or area "
            "(an example? add srs-ignore to the line if intended)",
        )

    def _regions(self, rel: str, annotated: Annotated) -> None:
        """What each annotation of one file marks, and the markers that end nothing."""
        marks, unmatched = annotated.regions()
        for lineno, rid, why in unmatched:
            self.findings.rule("annotation-end-unmatched", f"{rel}:{lineno} — `srs-end: {rid}` ends nothing: {why}")
        for mark in marks:
            self._region(rel, mark)

    def _region(self, rel: str, mark: dict) -> None:
        """One region: whether it marks anything, and whether anything ended it."""
        named = ", ".join(mark["ids"])
        # implements: FR-CHK-290
        if mark["empty"] and not all(
            "annotation-empty" in (self.by_id[rid].exempt if rid in self.by_id else []) for rid in mark["ids"]
        ):
            self.findings.rule(
                "annotation-empty",
                f"{rel}:{mark['lines'][0]} — the block naming {named} marks nothing: its region, "
                f"lines {mark['first']}–{mark['last']}, "  # noqa: RUF001 — the en dash joins a range
                "holds only blank lines, annotations and end markers",
            )
        # srs-end: FR-CHK-290
        if mark["kind"] == "block" and mark["end"] is None:
            self.findings.rule(
                "annotation-unended",
                f"{rel}:{mark['lines'][0]} — no `srs-end:` ends the block naming {named}; a reader is "
                f"shown it down to line {mark['last']} and told it may be incomplete — end it "
                f"with `srs-end: {mark['ids'][0]}` where what it marks ends",
            )

    # implements: FR-CHK-200
    def pairing(self, claims: Claims) -> None:
        """Every file a requirement names says so.

        The half that decays, since only somebody at the file notices
        (ADR-0014). Silent for a file the checker does not read.
        """
        for req in self.requirements:
            if not req.realized:
                continue
            for keyword, field in (("implements", "code"), ("verifies", "tests")):
                for rel in req.meta.get(field, []):
                    held = claims.by_field(field)
                    if rel not in held or req.id in held[rel]:
                        continue
                    # implements: INV-SPEC-200
                    # The requirement is what this one is about; the three
                    # findings beside it are about a line of a file, which
                    # has no identifier to be addressed by.
                    self.findings.rule(
                        "annotation-unpaired",
                        f"{req.id} names {rel} in {field} and the file does not carry `{keyword}: {req.id}`",
                        req,
                    )
                    # srs-end: INV-SPEC-200

    # srs-end: FR-CHK-200

    # implements: FR-CHK-210
    def unclaimed(self, claims: Claims) -> None:
        """A file neither live end claims.

        Behaviour with no requirement behind it, or a helper that will never
        have one, and the project says which by pricing the rule. A cancelled
        requirement counts for neither side, or a withdrawal would take its
        files out of sight with it.
        """
        named: set[str] = set()
        for req in self.requirements:
            if req.cancelled:
                continue
            for field in ("code", "tests"):
                named.update(req.meta.get(field, []))
        for rel in sorted(claims.code):
            # What a file said about itself not resolving is already reported
            # with the line and the identifier by the annotation check.
            if rel in named or rel in claims.annotated:
                continue
            self.findings.rule("annotation-absent", f"{rel} — no requirement names this file and it claims none")

    # srs-end: FR-CHK-210


# srs-end: FR-CHK-080


class Tagged(Protocol):
    """A repository, as the baseline rule reads one: the tags it holds."""

    def tags(self, pattern: str) -> list[str] | None:
        """The tags matching that pattern, or nothing where git could not be asked."""


# implements: FR-CHK-130
class Baselines:
    """The baseline log of a project, against the tags that bookmark one."""

    LOG = "specs/92-baselines.md"

    def __init__(self, run: Run) -> None:
        """Read that run's repository tags against the log its project keeps."""
        self.repository = run.repository
        self.findings = run.findings
        self.project = run.project

    def __repr__(self) -> str:
        """The log, which is the file every finding here names."""
        return f"Baselines({self.LOG})"

    def check(self) -> None:
        """A `spec/v*` tag the log has no row for: a bookmark on nothing a reader can look up.

        Silent where there are no tags, loud where git could not be asked.
        """
        logged = self._logged()
        # implements: FR-CHK-220
        # No tags is a successful run returning nothing, no repository a failure; reporting
        # the second keeps a green run from meaning "checked".
        listed = self.repository.tags("spec/v*")
        if listed is None:
            # Inside 120 columns with the "note: " prefix: the installer runs
            # this checker and a suite holds its whole output to that width.
            self.findings.note(f"{self.LOG} — no readable history, so baseline tags went uncompared")
            return
        # srs-end: FR-CHK-220
        for tag in sorted(tag for tag in listed if tag not in logged):
            self.findings.rule(
                "baseline-without-row",
                f"{self.LOG} — no row for baseline tag {tag}; the tag freezes a state the log does not describe",
            )

    def _logged(self) -> set[str]:
        """The baselines the log describes."""
        try:
            with (self.project.root / self.LOG).open(encoding="utf-8") as handle:
                return set(re.findall(r"`(spec/v[^`]+)`", handle.read()))
        except OSError:
            # implements: FR-CHK-130
            # A log that is not there has a row for nothing — the most complete form of this
            # defect, once answered with silence.
            return set()
            # srs-end: FR-CHK-130


# srs-end: FR-CHK-130


# implements: FR-CHK-310
class Decisions:
    """The decisions a project recorded, as the specification reads the records they name."""

    def __init__(self, run: Run) -> None:
        """Read the decisions of that run's project against what it read."""
        self.by_id = run.by_id
        self.configuration = run.configuration
        self.findings = run.findings
        self.directory = run.project.decisions

    def __repr__(self) -> str:
        """The directory the decisions are read from."""
        return f"Decisions({self.directory})"

    def check(self) -> None:
        """An identifier a decision names that the specification does not carry.

        A reader sent to a number nobody holds. The field alone — the front
        matter's `related_requirements` key or the bullet under the heading,
        as *Workflow* in the standard describes the head — because a record's
        prose quotes identifiers as examples, and a record naming none names
        none.
        """
        if not self.directory.is_dir():
            return
        for record in sorted(self.directory.glob("*.md")):
            self._record(record)

    def _record(self, record: Path) -> None:
        """One decision: every requirement its own field names exists."""
        rel = f"specs/adr/{record.name}"
        try:
            with record.open(encoding="utf-8") as handle:
                lines = handle.read().splitlines()
        except (OSError, UnicodeDecodeError):
            # Said by the reader of the specification, not by a rule about decisions.
            return
        head = parse.decision_head(lines)
        if head is None or not head["related"]:
            return
        for rid in self.configuration.in_text.findall(head["related"]):
            if rid not in self.by_id:
                self.findings.rule(
                    "decision-unknown-requirement",
                    f"{rel} — {head['id']} names {rid}, which the specification does not carry",
                )


# srs-end: FR-CHK-310


# implements: FR-CHK-360
# The second kind of record, read through the one parser every record of this
# specification is read through: only the heading it is found by differs, and
# what its fields mean is judged here, as a decision's are. An entry of that
# document under a heading of its own is prose and matches nothing, so a
# project that has never written a question hears nothing from this.
RE_QUESTION_HEADING = re.compile(r"^## (Q-\d{3,}) — (.+?)\s*$")
# implements: INV-SPEC-080
# What an article is named by is the method's, not any one caller's:
# `SRS-DD-ART-130` has a project's own articles stand under `ART-NNN`, and
# the number's grammar is read where this specification declares it. Here
# rather than in the operation that writes one, because a reading of the
# articles is built on it too and a reading does not read the operations.
RE_ARTICLE = re.compile(rf"^(#{{1,6}})(\s+)(ART-{parse.NUMBER})(\s*[\u2014\u2013:-]?\s*)(.*)$")
RE_ARTICLE_ID = re.compile(rf"^ART-{parse.NUMBER}$")
# srs-end: INV-SPEC-080
RE_DECISION_ID = re.compile(r"^ADR-\d{4}$")
RE_QUESTION_ID = re.compile(r"^Q-\d{3,}$")

# implements: FR-VIEW-530, INV-SPEC-080, IF-SPEC-040
# The shapes the remaining kinds are written in: a requirement's three parts,
# and the one capital letter, dash and number every record of an optional
# layer carries, which a question's identifier shares and is told apart from
# by being asked about first. Here beside the other kinds rather than in a
# caller, because both a reading and an operation that writes ask the same
# question of a word somebody typed, and a caller carrying a shape of its own
# is how the second identifier of every kind but a requirement came to be
# refused as a word that names no record.
RE_REQUIREMENT_ID = re.compile(rf"^[A-Z]+-{parse.AREA}-{parse.NUMBER}$")
RE_LAYER_ID = re.compile(rf"^([A-Z])-{parse.NUMBER}$")
ID_SHAPES = (RE_REQUIREMENT_ID, RE_QUESTION_ID, RE_DECISION_ID, RE_ARTICLE_ID, RE_LAYER_ID)


def shaped(word: str) -> bool:
    """Whether a word is written in the shape of an identifier the project hands out.

    Asked of a word a caller typed, so that one naming no record of any kind
    is answered as the stray it is rather than looked for under that name.
    """
    return any(pattern.match(word) for pattern in ID_SHAPES)


# srs-end: FR-VIEW-530, INV-SPEC-080, IF-SPEC-040


class Questions:
    """The questions a project has not settled, read as records and judged as records."""

    def __init__(self, run: Run) -> None:
        """Read that run's questions against the requirements and decisions it found."""
        self.by_id = run.by_id
        self.configuration = run.configuration
        self.findings = run.findings
        self.project = run.project
        self.permitted = Permitted(run.configuration, QUESTION)
        # The log, read at the first question that names a decision and not before.
        self.numbers: set[str] | None = None

    def __repr__(self) -> str:
        """The document the questions are read from."""
        return f"Questions({self.project.questions})"

    def check(self) -> None:
        """Every question of the document, where the project keeps one."""
        document = self.project.questions
        if not document.is_file():
            return
        rel = document.relative_to(self.project.root).as_posix()
        try:
            text = document.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            self.findings.error(f"{rel} — cannot read the file: {exc}")
            return
        broken: list[str] = []
        for entry in parse.parse_entries(text, rel, broken, RE_QUESTION_HEADING):
            self._record(entry)
        for said in broken:
            self.findings.rule("question-key", said)

    def _record(self, entry: parse.Entry) -> None:
        """One question: the keys it carries, the values in them, and the records they name."""
        for key in QUESTION_REQUIRED:
            if key not in entry.fields:
                self.findings.rule("question-key", f"{entry.where} — {entry.id} carries no {key}")
        for key, value in entry.fields.items():
            self._field(entry, key, value)
        if entry.fields.get("status") == "settled" and not entry.fields.get("settled_by"):
            self.findings.rule(
                "question-key",
                f"{entry.where} — {entry.id} is settled and names nothing in settled_by",
            )

    def _field(self, entry: parse.Entry, key: str, value: str | list[str]) -> None:
        """One field of one question: known, permitted, and resolving where it names records."""
        if key not in QUESTION.known:
            self.findings.rule("unknown-key", f"{entry.where} — {entry.id} carries an unknown key {key!r}")
            return
        if isinstance(value, str):
            wrong = self.permitted.refusal(key, value)
            if wrong is not None:
                self.findings.rule("question-key", f"{entry.where} — {entry.id} {wrong}")
            return
        for named in value:
            self._names(entry, key, named)

    def _recorded(self) -> set[str]:
        """Every number the log records, read off the heading of each of its files.

        The heading is the record's name and the file name is a convention,
        so a log written across releases holds both shapes side by side and
        neither is resolved by globbing a name (ADR-0136). Read once and kept,
        since a document of settled questions names several.
        """
        if self.numbers is None:
            self.numbers = set()
            for record in sorted(self.project.decisions.glob("*.md")):
                try:
                    with record.open(encoding="utf-8") as handle:
                        lines = handle.read().splitlines()
                except (OSError, UnicodeDecodeError):
                    continue
                head = parse.decision_head(lines)
                if head is not None:
                    self.numbers.add(head["id"])
        return self.numbers

    def _names(self, entry: parse.Entry, key: str, named: str) -> None:
        """One record a question's field names, resolved where this checker can resolve it.

        A requirement and a decision are the two kinds it holds itself. An
        identifier of a layer beside the specification resolves nowhere here
        and is left alone, as a requirement's own prose leaves one.

        Requirement-shaped is read off the grammar and not off the declared
        areas, so a question naming an area this project never declared is
        reported rather than skipped for not looking like a requirement.
        """
        if self.configuration.in_text.fullmatch(named):
            if named not in self.by_id:
                self.findings.rule(
                    "question-unknown-record",
                    f"{entry.where} — {entry.id} names {named} in {key}, which the specification does not carry",
                )
            return
        if RE_DECISION_ID.match(named) and named not in self._recorded():
            self.findings.rule(
                "question-unknown-record",
                f"{entry.where} — {entry.id} names {named} in {key}, which this project records no decision under",
            )


# srs-end: FR-CHK-360


# implements: FR-CHK-370
# The one reader of the recorded measurements. The operation that writes a
# row resolves the requirement at the write for want of this — a number
# nobody wrote would otherwise stand in the table for good — and the article
# about verification divides the methods, so the pairing a row carries is
# checkable at both ends and this is the end a row already written is at.
#
# What is read is the pairing and never the sentence. Whether what a row
# says is the evidence a method asks for or the figure that settled a design
# is a judgement of prose, which nothing here makes; which requirement the
# row is of, and what method that requirement declares, are two fields.
class Evidence:
    """The recorded measurements a project keeps, read against the methods its requirements declare."""

    def __init__(self, run: Run) -> None:
        """Read that run's recorded measurements against the requirements it found."""
        self.by_id = run.by_id
        self.findings = run.findings
        self.document = run.project.verification

    def __repr__(self) -> str:
        """The document the rows are read from."""
        return f"Evidence({self.document})"

    def check(self) -> None:
        """A requirement a suite asserts that the table holds rows for.

        Nothing where the project keeps no such document or the document
        holds no such table: the words of its headings are the project's,
        and a table nobody wrote is not a finding. A row naming a number
        this specification does not carry is left alone — the write resolves
        that, and a row older than the write is another rule's to report.
        """
        if not self.document.is_file():
            return
        try:
            lines = self.document.read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeDecodeError):
            # Said by the reader of the specification, not by a rule about rows.
            return
        for named, rows in Recorded(lines).counted().items():
            found = self.by_id.get(named)
            if found is None or not found.asserted:
                continue
            said = "one row" if rows == 1 else f"{rows} rows"
            self.findings.rule(
                "measurement-asserted",
                f"{self.document.name} — {named} is verified by test and the recorded measurements hold "
                f"{said} of it: a suite is what asserts it, and a figure that settled a design belongs "
                "in the decision it settled",
                found,
            )


# srs-end: FR-CHK-370


# implements: CON-SPEC-010
# The matrix is compared byte-for-byte by the gate, so everything here stays
# deterministic: sorted files and ids, LINK_FIELDS in its fixed order.
class Matrix:
    """The traceability matrix: what the specification holds, as one generated document."""

    def __init__(self, requirements: list[Requirement], sources: Sources) -> None:
        """The matrix of those requirements, counting those sources as what is covered or not."""
        self.requirements = requirements
        self.sources = sources
        self.by_id = {req.id: req for req in requirements}

    def __repr__(self) -> str:
        """How many requirements the matrix describes."""
        return f"Matrix({len(self.requirements)} requirements)"

    def text(self) -> str:
        """The whole document, as it is written to disk."""
        lines = [
            "# Traceability matrix",
            "",
            "**Generated by `srs-dd/spec check`. Do not edit by hand —",
            "the next run will overwrite it.**",
            "",
            f"Total requirements: {len(self.requirements)}.",
            "",
        ]
        lines += self._statuses()
        lines += self._rows()
        lines += self._incoming()
        lines += self._untested()
        lines += self._orphans()
        return "\n".join(lines) + "\n"

    def _statuses(self) -> list[str]:
        """How many requirements hold each status, in the lifecycle's own order."""
        by_status: dict[str, list[Requirement]] = {}
        for req in self.requirements:
            by_status.setdefault(req.meta.get("status", "?"), []).append(req)
        lines = ["| Status | Requirements |", "|---|---|"]
        lines += [f"| `{status}` | {len(by_status.get(status, []))} |" for status in STATUSES]
        lines.append("")
        return lines

    def _rows(self) -> list[str]:
        """One row per requirement: what it says, what realizes it, and what verifies it."""
        lines = [
            "## Requirement → code → verification",
            "",
            "| Requirement | Status | Method | Code | Tests |",
            "|---|---|---|---|---|",
        ]
        # implements: INV-SPEC-090
        for req in self._ordered():
            code = "<br>".join(f"`{path}`" for path in req.meta.get("code", [])) or "—"
            tests = "<br>".join(f"`{path}`" for path in req.meta.get("tests", [])) or "—"
            lines.append(
                f"| **{req.id}** {escaped(req.title)} | `{req.meta.get('status', '?')}` "
                f"| {req.meta.get('verification', '?')} | {escaped(code)} | {escaped(tests)} |"
            )
        # srs-end: INV-SPEC-090
        lines.append("")
        return lines

    # implements: INV-SPEC-020
    # The reverse of every link is computed here and stored nowhere:
    # a specification records one direction, and this is the other.
    def _incoming(self) -> list[str]:
        """Who links to each requirement, computed from the one direction the records keep."""
        incoming: dict[str, list[tuple[str, str]]] = {}
        for req in self.requirements:
            for field in LINK_FIELDS:
                for target in req.links(field):
                    if target in self.by_id:
                        incoming.setdefault(target, []).append((field, req.id))
        lines = [
            "## Incoming links",
            "",
            "Who links to each requirement. Computed; not stored in the requirements themselves.",
            "",
        ]
        referenced = sorted(incoming.keys(), key=parse.id_key)
        if not referenced:
            lines += ["No links yet.", ""]
            return lines
        lines += ["| Requirement | Referenced by |", "|---|---|"]
        for rid in referenced:
            refs = ", ".join(
                f"{source} ({field})" for field, source in sorted(incoming[rid], key=lambda pair: parse.id_key(pair[1]))
            )
            lines.append(f"| **{rid}** | {refs} |")
        lines.append("")
        return lines

    # srs-end: INV-SPEC-020

    def _untested(self) -> list[str]:
        """The realized requirements that list no test, which a method other than T is."""
        lines = ["## Requirements without listed tests", ""]
        untested = [req for req in self._ordered() if not req.meta.get("tests") and req.realized]
        if not untested:
            lines += ["None.", ""]
            return lines
        lines += ["Verified by means other than testing — or the check has not been set up yet.", ""]
        lines += [
            f"- **{req.id}** (`{req.meta.get('status', '?')}`, method `{req.meta.get('verification', '?')}`) "
            f"— {req.title}"
            for req in untested
        ]
        lines.append("")
        return lines

    # implements: FR-CHK-230
    # A cancelled requirement's `code` records what it pointed at, not a claim now:
    # counted in, a withdrawal would be the quietest way to drop a file from this list.
    def _orphans(self) -> list[str]:
        """The code files no live requirement names."""
        covered: set[str] = set()
        for req in self.requirements:
            if req.cancelled:
                continue
            covered.update(req.meta.get("code", []))
        all_code = self.sources.code_paths()
        orphans = sorted(all_code - covered)
        lines = [
            "## Code files outside the specification",
            "",
            f"No requirement references them: {len(orphans)} of {len(all_code)}.",
            "",
        ]
        lines += [f"- `{path}`" for path in orphans]
        lines.append("")
        return lines

    # srs-end: FR-CHK-230

    def _ordered(self) -> list[Requirement]:
        """The requirements by their number, which is the order every tool here holds."""
        return sorted(self.requirements, key=lambda req: parse.id_key(req.id))


# srs-end: CON-SPEC-010


# implements: IF-CI-020, FR-CHK-120
# One run of the checker, which is what the operation, the gate and the
# baseline each ask for: what it read is its state, so the rules and the
# report are questions about that rather than six parameters handed between
# them. The report is returned rather than written, so the command's
# operation answers with a value and the gate reads a number it did not have
# to parse out of text.
class Run:
    """One pass over a project's specification: what was read, what was found, what is said."""

    by_id: dict[str, Requirement]

    def __init__(self, repository: Tagged, project: Project, configuration: Configuration) -> None:
        """Read that project's specification in that lexicon."""
        self.repository = repository
        self.project = project
        self.configuration = configuration
        self.findings = Findings(configuration)
        self.sources = Sources(configuration, project)
        self.by_id = {}
        self.files, self.requirements = Specification(configuration, project).read(self.findings)

    def __repr__(self) -> str:
        """How much was read, which is the first line of every report."""
        return f"Run({len(self.files)} files, {len(self.requirements)} requirements)"

    def judge(self) -> None:
        """Every rule of the standard over what was read."""
        self.by_id = Rules(self).apply()
        mirror = Mirror(self)
        claims = mirror.claims()
        mirror.pairing(claims)
        mirror.unclaimed(claims)
        Baselines(self).check()
        Decisions(self).check()
        Questions(self).check()
        Evidence(self).check()

    def said(self, *, write: bool, strict: bool) -> tuple[str, str, int]:
        """The report of this run, and the number its caller branches on."""
        lines = [f"warning: {text}" for text in self.findings.warnings]
        # Lowered rules are still said out loud; what they no longer do is fail
        # a --strict run, which is the whole difference the project asked for.
        lines += [f"note: {text}" for text in self.findings.reports]
        counted = f"Files scanned: {len(self.files)}. Requirements: {len(self.requirements)}."

        if self.findings.errors:
            lines.append("")
            lines += [f"error: {text}" for text in self.findings.errors]
            lines.append("")
            lines.append(f"{counted} Errors: {len(self.findings.errors)}. (srs_check {__version__})")
            return "\n".join(lines), "", 1

        if strict and self.findings.warnings:
            lines.append("")
            lines.append(
                f"strict mode: {len(self.findings.warnings)} warning(s) treated as errors. (srs_check {__version__})"
            )
            return "\n".join(lines), "", 1

        lines.append(f"{counted} No errors. (srs_check {__version__})")
        if write:
            self.write()
            matrix = self.project.matrix.relative_to(self.project.root).as_posix()
            lines.append(f"Traceability matrix rewritten: {matrix}")
        return "\n".join(lines), "", 0

    def write(self) -> None:
        """Rewrite the traceability matrix from what was read."""
        with self.project.matrix.open("w", encoding="utf-8") as handle:
            handle.write(Matrix(self.requirements, self.sources).text())


class Checker:
    """The checker as a caller asks for it: one report over this project's specification."""

    def __init__(self, repository: Tagged, project: Project | None = None) -> None:
        """A checker over that project, reading the baseline tags of that repository."""
        self.repository = repository
        self.project = project if project is not None else Project()

    def __repr__(self) -> str:
        """The specification being checked."""
        return f"Checker({self.project.specs})"

    def report(self, *, write: bool = True, strict: bool = False) -> tuple[str, str, int]:
        """What the check found, what belongs beside it, and the exit code of the run.

        A specification that is not there and a configuration the checker
        cannot work with are each a call that could not run rather than one
        that failed: a sentence where a shell looks for one, and the third of
        the published exit codes.
        """
        if not self.project.specs.is_dir():
            return "", f"specs/ directory not found: {self.project.specs}", 2
        try:
            configuration = Configuration.load(self.project)
        except ConfigurationError as exc:
            return "", str(exc), 2
        run = Run(self.repository, self.project, configuration)
        run.judge()
        return run.said(write=write, strict=strict)


# srs-end: IF-CI-020, FR-CHK-120
