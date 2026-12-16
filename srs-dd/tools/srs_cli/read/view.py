# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification as a terminal shows it: every reading, as lines of an answer.

A `Writing` is an answer while it is being made, and a `Terminal` is one
reading of the specification projected into it — the counts, the areas, a
requirement's card, where it is realized, the gaps, a comparison. Nothing
here writes to a stream and nothing reads the specification: the model comes
from `view_model`, and where the answer goes is the command's.

A module of the engine rather than a plugin, for the reason the model and the
page are ones: eleven operations project the same reading, and a plugin is
not something another module imports (ADR-0090).
"""

# file implements: NFR-SPEC-010, CON-SPEC-030

from __future__ import annotations

import json
import os
import pathlib
import re
import webbrowser
from pathlib import Path
from typing import TYPE_CHECKING

from srs_cli.base.surface import REFUSED, Answer
from srs_cli.base.tools import SHIPPED
from srs_cli.read import check, parse
from srs_cli.read.view_model import (
    INCOMING_LABEL,
    RE_ADR_ID,
    Baselines,
    Carried,
    Decisions,
    Difference,
    Model,
    Prose,
    Questions,
    Revision,
    ViewError,
    by_id,
    repo_relative,
)

if TYPE_CHECKING:
    from collections.abc import Callable

# The repository and its specification as the checker holds them, and the
# default output directory as the string a caller is handed back.
ROOT = check.ROOT
SPECS = check.SPECS
DEFAULT_SITE = str(ROOT / ".srs-site")

# What a banner shows of a broken specification before it stops listing.
PROBLEMS_SHOWN = 10

LINK_FIELDS = check.LINK_FIELDS
GROUND_FIELDS = check.GROUND_FIELDS
STATUSES = check.STATUSES

# implements: FR-VIEW-450
# One record is two spaces of indentation under its identifier, and a field
# inside one of its own sequences is two more.
INDENT = "  "
# What a field holds where the record holds nothing for it. One sign for
# every kind of value rather than the empty of each kind: `[]` has to be read
# against which kind of field it is, and a status or a date has no empty of
# its own. `N/A` rather than `none`, which a record's own text could hold.
ABSENT = "N/A"
# What an entry holds that is no field of the record: where it is kept, and
# which kind and area it belongs to, all of which the files answer for
# rather than the record. A reading that hands a value to a write offers the
# record's own fields and none of these five.
PLACE = ("id", "area", "type", "line", "path")
# The name a block prints an incoming link under: the label the model gives
# that direction, as one word rather than two.
INCOMING_FIELD = {field: label.replace(" ", "_") for field, label in INCOMING_LABEL.items()}
# The order a block keeps whichever reading prints it — what the record is,
# what it says, what it is tied to, what carries it out, when it was written,
# and where it is realized. A reading narrows this list; none reorders it, so
# a caller reading two answers reads the same shape twice.
BLOCK_ORDER = (
    "title",
    "status",
    "verification",
    "statement",
    "rationale",
    # implements: FR-VIEW-500
    # What a question has where a requirement has its reasons and its links:
    # the paragraph saying what must be decided, what it is a question about,
    # and what settled it. In the one order, so that a reader who has read a
    # requirement reads a question without learning a second shape.
    "decision",
    *LINK_FIELDS,
    "about",
    "superseded_by",
    "settled_by",
    # srs-end: FR-VIEW-500
    # implements: FR-VIEW-530
    # What a decision has where a requirement has its links: the requirements
    # its head names, under the name the format writes that field by, which is
    # the name the operation that writes a field is given.
    "related_requirements",
    # srs-end: FR-VIEW-530
    *(INCOMING_FIELD[field] for field in INCOMING_LABEL),
    "code",
    "tests",
    "exempt",
    "decisions",
    "created",
    "where",
    "note",
)
# What each reading prints of a record where the call named no fields of its
# own: the listing is what a reader chooses by, the card is the record whole,
# and the places are what the question about a path asked for.
LISTED = ("status", "title")
# The fields one kind of record has and the other has not: a requirement's
# card prints none of these and a question's prints nothing else, so neither
# kind is read with the other's shape where the call named no fields.
QUESTION_ONLY = ("decision", "about", "settled_by")
# implements: FR-VIEW-530
# The field a decision has and neither of the other two: a requirement's card
# and a question's print nothing of it, as neither prints the other's.
DECISION_ONLY = ("related_requirements",)
# srs-end: FR-VIEW-530
FULL = tuple(name for name in BLOCK_ORDER if name not in ("where", "note", *QUESTION_ONLY, *DECISION_ONLY))
# implements: FR-VIEW-500
# What a question is printed with where the call named no fields: its own,
# and not the thirteen a requirement has that it has none of — a record whose
# card is two thirds the one sign for fields of the other kind is a card
# nobody reads. A call that names fields is answered with those, this kind's
# or the other's, because a field asked for and carried by nothing is what
# `N/A` is for.
QUESTION_FULL = ("title", "status", "statement", "decision", "about", "settled_by", "created")
# srs-end: FR-VIEW-500
# implements: FR-VIEW-530
# What a decision is printed with where the call named no fields: the three it
# has. It carries no date the format reads and no prose the format cuts into
# parts, because its sections are the project's own words, so a card of it is
# its name, the status in those words, and what it is about.
DECISION_FULL = ("title", "status", *DECISION_ONLY)
# What an article is printed with: its name and what it obliges. It carries
# no status, no date and no links — the constitution's journal records when
# each was added, and that journal is the file's.
ARTICLE_FULL = ("title", "statement")
# srs-end: FR-VIEW-530
BARE = tuple(name for name in FULL if name != "rationale")
PLACES = ("where",)
REGIONS = ("where", "source")
# srs-end: FR-VIEW-450

# implements: FR-VIEW-460
# Every name a call may ask for: the fields a block prints, and `source`,
# which is the region under a place rather than a field of the record. `note`
# is not among them — a reading writes one where it has something to say and
# a caller has nothing to ask for.
FIELD_NAMES = (*(name for name in BLOCK_ORDER if name != "note"), "source")
# srs-end: FR-VIEW-460

# implements: FR-VIEW-280
# Past this the answer stops being read, and what is dropped is stated
# rather than silently cut — the same reading the page gives its graph.
PROSE_HIT_LIMIT = 40
# srs-end: FR-VIEW-280

# implements: FR-VIEW-480
# The project's own settings as this reading prints them: the key the
# configuration spells, and the label a reader sees under it. The order is
# the one a reader meets them in — what the specification is divided into,
# the words a statement is written in, where the code is, then the prices and
# the addresses — and a key this format gains that this table does not know
# falls at the end of the answer rather than out of it.
SETTING_ROWS = (
    ("areas", "areas"),
    ("modal_verbs", "modal verbs"),
    ("negation_words", "negations"),
    ("rationale_markers", "rationale"),
    ("decision_markers", "decision"),
    ("code_roots", "code roots"),
    ("test_roots", "test roots"),
    ("code_extensions", "extensions"),
    ("rules", "rules"),
    ("framework_url", "framework url"),
    ("repo_url", "repo url"),
    ("project_name", "project name"),
    ("line_width", "line width"),
    ("checks_at_once", "checks at once"),
)
SETTING_LABELS = dict(SETTING_ROWS)
SETTING_ORDER = tuple(key for key, _ in SETTING_ROWS)


def order_of(setting: tuple[str, object]) -> tuple[int, str]:
    """Where a setting stands in the answer, a key this reading does not know at the end."""
    key = setting[0]
    return (SETTING_ORDER.index(key) if key in SETTING_ORDER else len(SETTING_ORDER), key)


def printable(value: object) -> str:
    """One setting on one line: a list of words, a mapping of names to what each is set to, or a scalar.

    A setting of a layer may hold a list of groups — the architecture layer's
    declared order is one — or a list of objects, and each of those prints as
    its own parts with the next divided from it, because the language's own
    rendering of a list inside a list is not an answer anybody can act on.
    """
    if isinstance(value, dict):
        return " ".join(f"{name}={printable(value[name])}" for name in value)
    if isinstance(value, list):
        if any(isinstance(item, (dict, list)) for item in value):
            return " / ".join(printable(item) for item in value)
        return " ".join(str(word) for word in value)
    return str(value)


# srs-end: FR-VIEW-480


class Writing:
    """An answer as it is made: the lines of it, and the lines beside it.

    Every reading writes through one of these rather than to a stream, so
    that an operation hands back what it produced and nothing holds a
    stream open while a reading is computed.
    """

    def __init__(self) -> None:
        """An empty answer."""
        self.parts: list[str] = []
        self.besides: list[str] = []

    def __repr__(self) -> str:
        """How much has been written so far."""
        return f"Writing({len(self.parts)} parts, {len(self.besides)} beside)"

    def part(self, text: str) -> None:
        """Part of the answer, exactly as given."""
        self.parts.append(text)

    def line(self, text: str = "") -> None:
        """One line of the answer."""
        self.parts.append(text + "\n")

    def aside(self, text: str) -> None:
        """A line that belongs beside the answer rather than in it."""
        self.besides.append(text)

    def answer(self, severity: int = 0) -> Answer:
        """What was written, as the answer an operation hands back."""
        return Answer(
            text="".join(self.parts).rstrip("\n"), aside="".join(self.besides).rstrip("\n"), severity=severity
        )


def reading() -> Model:
    """The specification as it stands, or a refusal where there is none to read.

    The one guard every reading of it shares: a project without `specs/` is
    not a specification with nothing in it.
    """
    if not SPECS.is_dir():
        raise ViewError(f"specs/ directory not found: {SPECS}")
    return Model.current()


# implements: IF-DB-010
# What a configuration nothing can be read through raises: the specification's
# own refusal, and each layer's under the name that layer publishes, because
# this module may not import a layer at the top and the layers' readings
# import nothing of this package at all. Collected at the refusal rather than
# kept in a constant — which layers travelled is the install's answer, and
# asking costs one attribute each.
def misconfigured() -> tuple[type[BaseException], ...]:
    """Every refusal a configuration of this project can raise at a reading."""
    found: list[type[BaseException]] = [check.ConfigurationError]
    for name, _letters, _word in LAYERS:
        module = SHIPPED.layer(name)
        if module is not None:
            found.append(module.MISCONFIGURED)
    return tuple(found)


# srs-end: IF-DB-010


def answered(work: Callable[[Terminal], int | None], asked: str = "") -> Answer:
    """One reading of the specification, performed and answered for.

    The guard every reading shares: a specification that cannot be read at
    all is a refusal with the reason in it, in the one line and the code the
    tooling ends an unreadable specification on. What the reading wrote is
    the answer, and the code it returned is the answer's.
    """
    writing = Writing()
    try:
        code = work(Terminal(reading(), writing, asked))
    except (ViewError, *misconfigured()) as exc:
        writing.aside(f"{exc}\n")
        return writing.answer(REFUSED)
    return writing.answer(code or 0)


def produced(work: Callable[[Written], int | None]) -> Answer:
    """One reading written out as a file, performed and answered for.

    The same reading as any other, with the one failure only these have: a
    mistyped path deserves a sentence rather than a traceback.
    """
    writing = Writing()
    try:
        code = work(Written(reading(), writing))
    except (ViewError, *misconfigured()) as exc:
        writing.aside(f"{exc}\n")
        return writing.answer(REFUSED)
    except OSError as exc:
        writing.aside(f"cannot write the output: {exc}\n")
        return writing.answer(REFUSED)
    return writing.answer(code or 0)


def page_module() -> object:
    """The renderer, imported where it is needed.

    A terminal answer is owed nothing by the page, so only the readings that
    write a page or a drawing are stopped by its absence.
    """
    try:
        from srs_cli.read import view_page  # noqa: PLC0415 — a page nobody asked for costs nothing
    except ImportError as exc:
        raise ViewError(
            "srs-dd/tools/srs_cli/read/view_page.py is not in the engine's package; "
            "the page and the graph are rendered there"
        ) from exc
    return view_page


def compared(taken: Model, revision: str) -> dict:
    """What the working tree gained, lost and changed since that revision.

    A bare version names a baseline, which may have no tag: the log says
    which ones exist and git history says where they are.
    """
    named = revision
    if re.match(r"^\d+\.\d+\.\d+$", revision) and revision in Baselines().logged():
        named = Baselines().revision(revision)
        if named is None:
            # The row is written and the commit carrying it is not made yet, or the
            # history holding it is not in this checkout. Git's own message for the
            # bare version says none of that.
            raise ViewError(
                f"baseline {revision} is in the log and nothing in git history "
                "holds it — no tag, and no commit that added its row"
            )
    difference = Difference(Revision(named).model(), taken).data()
    difference["rev"] = revision
    return difference


# implements: IF-VIEW-010
# Where a requirement was read from, which the published model does not carry.
# It stays in the object the page renders — the page's own link to a record and
# its filter by file are drawn from it — and is taken out where the JSON is
# written: a record of this specification is reached by its identifier, and a
# caller handed its file reaches past every operation that holds the rules. A
# decision keeps its file, which is the file it is.
WITHHELD = ("path", "line")


def unlocated(entry: dict) -> dict:
    """That requirement as the published model carries it, with no location in it."""
    return {key: value for key, value in entry.items() if key not in WITHHELD}


def unlocated_difference(difference: dict) -> dict:
    """That comparison with no location in any requirement it carries.

    The comparison travels inside the published model, so what the model
    does not promise it does not promise here either: a record that moved
    from one file to another is a change this no longer reports.
    """
    taken = dict(difference)
    for key in ("added", "removed"):
        taken[key] = [unlocated(entry) for entry in difference[key]]
    taken["changed"] = [
        {
            **item,
            "entry": unlocated(item["entry"]),
            "fields": [pair for pair in item["fields"] if pair[0] not in WITHHELD],
        }
        for item in difference["changed"]
    ]
    return taken


# srs-end: IF-VIEW-010


def ensure_parent(target: str) -> str:
    """The directory an output goes in, made where it is not there yet."""
    # `absolute`, not `resolve`: a path a caller named is answered with as they
    # wrote it, and resolving would answer about /private/tmp for a /tmp page.
    out_dir = Path(target).absolute().parent
    if not out_dir.is_dir():
        out_dir.mkdir(parents=True)
    return str(out_dir)


def wrap(text: str, width: int = 76, indent: str = "  ") -> str:
    """That text broken at the width, paragraph by paragraph, every line indented."""
    lines = []
    for block in text.split("\n"):
        paragraph = block.strip()
        if not paragraph:
            lines.append("")
            continue
        current = indent
        for word in paragraph.split():
            if len(current) + len(word) + 1 > width and current.strip():
                lines.append(current.rstrip())
                current = indent
            current += word + " "
        lines.append(current.rstrip())
    return "\n".join(lines).strip("\n")


# implements: FR-VIEW-530
# The letters each optional layer numbers its records with, and the word each
# refuses in: the architecture layer says `no element E-404` whatever kind the
# number is, and the grounds register says `no record H-999`. Re-typed here
# because a refusal is composed where the project may keep neither layer, so
# neither module is there to be asked. The suites of both read the word, so a
# rename cannot leave them disagreeing.
LAYERS = (("arch", "EMS", "element"), ("grounds", "IFHBU", "record"))
LAYER_WORD = "element"
REGISTER_WORD = "record"


def kind_named(identifier: str) -> str:
    """The kind an identifier names, in the word a reading says it in.

    Assembled here and nowhere else: a refusal that spelled the word itself
    is how three readings came to call every identifier that was not a
    question a requirement.
    """
    if check.RE_QUESTION_ID.match(identifier):
        return "question"
    if RE_ADR_ID.match(identifier):
        return "decision"
    if check.RE_ARTICLE_ID.match(identifier):
        return "article"
    marked = check.RE_LAYER_ID.match(identifier)
    if marked is not None:
        return next((word for _, letters, word in LAYERS if marked.group(1) in letters), "requirement")
    return "requirement"


class Fenced:
    """Whether the line being read stands inside a fenced block, as the reading walks a file.

    The state is the run of backticks that opened the block, which is what
    says whether a later run closes it. Inside one, a line opening with the
    character a heading opens with is a comment somebody wrote.
    """

    def __init__(self) -> None:
        """Outside any block, which is where a file begins."""
        self.opened = 0

    def __repr__(self) -> str:
        """The run that opened the block, or nothing where the reading is outside one."""
        return f"Fenced({self.opened or 'outside'})"

    def carries(self, line: str) -> bool:
        """Whether that line belongs to a fenced block rather than to the prose around it."""
        run = parse.fence_len(line)
        if self.opened:
            if run >= self.opened and parse.RE_FENCE_BARE.match(line):
                self.opened = 0
            return True
        if run:
            self.opened = run
            return True
        return False


def article_records(wanted: list[str]) -> dict:
    """The articles of the constitution a call's identifiers name, where the project keeps one.

    An article carries no block of fields — a heading and prose is the whole
    of one — so what it obliges is read as the field a requirement calls its
    statement, and the journal that leads the file belongs to the file rather
    than to any article standing in it. A project that keeps no constitution
    holds no article, which is the same answer as an article nobody wrote.
    """
    document = check.Specification().project.constitution
    if not document.is_file():
        return {}
    held: dict[str, dict] = {}
    standing: dict | None = None
    fenced = Fenced()
    for line in document.read_text(encoding="utf-8").split("\n"):
        # A fenced block is carried whole, as the parser of a record carries
        # one, so that an article is not cut off at the first line of its
        # own example.
        if fenced.carries(line):
            if standing is not None:
                standing["body"].append(line)
            continue
        marked = check.RE_ARTICLE.match(line)
        if marked is not None:
            standing = {"id": marked.group(3), "title": marked.group(5).strip(), "body": []}
            held[standing["id"]] = standing
            continue
        # A heading that is no article closes the one standing: what follows
        # it is that section's and not the article's.
        if standing is not None and line.startswith("#"):
            standing = None
        elif standing is not None:
            standing["body"].append(line)
    return {
        identifier: {"id": identifier, "title": entry["title"], "statement": "\n".join(entry["body"]).strip("\n")}
        for identifier, entry in held.items()
        if identifier in wanted
    }


def register_fields(identifier: str) -> tuple:
    """What a record of the grounds register is printed with: its name, the keys its kind requires, and its prose.

    The keys are the register's own declaration, which is of what each kind
    requires rather than of everything one may carry — so a card of such a
    record prints what its kind is held to, as a requirement's card prints
    the fields its format declares and not every key a block might hold.
    """
    module = SHIPPED.layer("grounds")
    prefix = identifier.partition("-")[0]
    if module is None or prefix not in module.REQUIRED:
        return ()
    return ("title", *module.REQUIRED[prefix], *check.REQUIREMENT.parts)


def register_records(wanted: list[str]) -> dict:
    """The records of the grounds register a call's identifiers name, where the project keeps one.

    Read whole rather than one at a time, as the records of the architecture
    layer are: the register holds them in files of its own and the reading of
    them is one pass over those files.
    """
    module = SHIPPED.layer("grounds")
    if module is None:
        return {}
    register = module.Register(check.Specification().project.root)
    if not register.grounds.is_dir():
        return {}
    configuration = check.Configuration.declared()
    held = {}
    for identifier, record in module.Records.read(register).held.items():
        if identifier in wanted and identifier.partition("-")[0] in module.REQUIRED:
            prose = layer_prose(record.entry.body, configuration)
            held[identifier] = {"id": identifier, "title": record.title, **record.fields, **prose}
    return held


def layer_module() -> object | None:
    """The architecture layer's reading, where this project keeps the layer.

    Asked for rather than imported at the top of this file: every project has
    these readings and only some keep that layer, which is how the operation
    that writes a field of one asks the same question (ADR-0094).
    """
    return SHIPPED.layer("arch")


def layer_fields(identifier: str) -> tuple:
    """What a record of the layer is printed with: its name, what it obliges, and the keys its kind declares.

    The keys are the layer's own declaration rather than a list spelled again
    here, so a kind that gains one gains it in this reading too. The shape is
    a requirement's — what it is, where it stands, then what it names.

    Its prose among them, cut on the marker the project declares by the one
    component that knows where a record's parts begin, which the operation
    that rewrites a part reads too.
    """
    module = layer_module()
    prefix = identifier.partition("-")[0]
    if module is None or prefix not in module.WRITTEN:
        return ()
    declared = module.WRITTEN[prefix]
    return ("title", "status", *module.PROSE_PARTS, *(key for key in declared["keys"] if key != "status"))


def layer_records(wanted: list[str]) -> dict:
    """The records of the layer a call's identifiers name, where the project keeps one.

    Read whole rather than one at a time, as the questions and the decisions
    are: the layer holds its records in files of its own and the reading of
    them is one pass over those files.
    """
    module = layer_module()
    if module is None:
        return {}
    layer = module.Layer(check.Specification().project.root)
    if not layer.arch.is_dir():
        return {}
    configuration = check.Configuration.declared()
    held = {}
    for record in module.Records.read(layer).held:
        if record.id in wanted and record.id.partition("-")[0] in module.WRITTEN:
            prose = layer_prose(record.body, configuration)
            held.setdefault(record.id, {"id": record.id, "title": record.title, **record.fields, **prose})
    return held


def layer_prose(body: list[str], configuration: check.Configuration) -> dict:
    """What a record of the layer obliges and why, cut where the second of them opens.

    The marker is the project's own word and is asked of the one component
    that knows it, which the operation that rewrites a part asks too: a
    second reading of where a rationale begins is the copy that drifts. The
    marker itself is not printed, as it is not printed for a requirement.
    """
    opens = check.Part("rationale", check.REQUIREMENT, configuration)
    at = next((index for index, line in enumerate(body) if opens.opens(line)), None)
    if at is None:
        return {"statement": "\n".join(body).strip("\n")}
    marker = opens.marker
    first = marker.sub("", body[at], count=1).strip() if marker is not None else body[at]
    return {
        "statement": "\n".join(body[:at]).strip("\n"),
        "rationale": "\n".join([first, *body[at + 1 :]]).strip("\n"),
    }


def decision_record(entry: dict) -> dict:
    """A decision of the log as the reading prints one, under the names the format writes it by.

    The field the published model keys as `requirements` is the one the
    format labels and the operation that writes a field is given as
    `related_requirements`, and a field written by one name and read by
    another is the thing this reading exists to stop. The model's key is a
    published contract and is left as it stands. Where the record is kept is
    not among them: that is the store's business, as it is for a requirement.
    """
    return {
        "id": entry["id"],
        "title": entry["title"],
        "status": entry["status"],
        "related_requirements": entry["requirements"],
    }


# srs-end: FR-VIEW-530


# implements: FR-VIEW-240
def citation(entry: dict) -> str:
    """The form a requirement is named in outside the specification.

    Identifier, title, status — assembled here and nowhere else. No file and
    no line: the citation exists so that a person is told precisely which
    requirement is meant, and the identifier is its name inside `specs/`.
    """
    return "{} — {} ({})".format(entry["id"], entry["title"], entry["status"] or "?")


# implements: FR-VIEW-290
def path_hint(needle: str) -> str | None:
    """The text searched for, where it names a path the project carries.

    A path is not in what the search reads — it lives in the `code` and
    `tests` fields — so searching for one answers nothing while the mode
    beside it answers exactly.
    """
    candidate = needle.strip()
    if not candidate:
        return None
    # From the repository first, then from wherever the reader is standing
    # — and both translated the way the mode for paths translates them, so
    # what comes back is the path as the specification would write it.
    # Refused where it lands outside: a file in whatever directory the
    # reader happens to stand in, an absolute path anywhere on the machine,
    # or a climb through `..` is not a path this project carries, and the
    # mode named would answer nothing.
    for probe in (ROOT / candidate, Path(candidate)):
        if not probe.exists():
            continue
        inside = repo_relative(str(probe))
        if inside:
            return inside
    return None


# implements: FR-VIEW-370
def realized(entry: dict) -> list[tuple[str, int | None, str | None]]:
    """Every annotation naming the requirement, and every file its fields name that carries none.

    `[(path, line or None, keyword or None)]`, the annotated ones in file
    order and the unannotated files after them.

    Two sources, because the specification points at code on two levels:
    the fields name files, the annotations name lines, and a file the
    field claims that no line speaks for is part of the answer — it is
    the one the reader will have to open whole.
    """
    found = []
    seen = set()
    # implements: FR-VIEW-450
    # The two fields are a requirement's, and a record of another kind carries
    # neither: the places computed from them are then the field this reading
    # writes absent, not a refusal the caller pays a second call to find out
    # about. An answer with the asked-for field empty costs one call whatever
    # kind of identifier was in it.
    claimed = list(entry.get("code") or [])
    named = claimed + [p for p in (entry.get("tests") or []) if p not in claimed]
    # srs-end: FR-VIEW-450
    candidates = _candidates(named)
    annotated_files = set()
    for rel in candidates:
        full = ROOT / rel
        if rel in seen or not full.is_file():
            continue
        seen.add(rel)
        try:
            annotations = check.Annotated(full).annotations()
        except (OSError, UnicodeError):
            continue
        for lineno, keyword, rid in annotations:
            if rid == entry["id"]:
                found.append((rel, lineno, keyword))
                annotated_files.add(rel)
    for rel in named:
        full = ROOT / rel
        if (full.is_file() and rel not in annotated_files) or (
            full.is_dir() and not any(f.startswith(rel.rstrip("/") + "/") for f in annotated_files)
        ):
            found.append((rel, None, None))
    return found


def _candidates(named: list[str]) -> list[str]:
    """Every file worth reading for an annotation: what the fields name, then every source.

    A field naming a directory stands for the files under it, and the sources
    the project declares are read because an annotation may be anywhere.
    """
    candidates: list[str] = []
    for rel in named:
        full = ROOT / rel
        if full.is_dir():
            candidates.extend(_under(full))
        else:
            candidates.append(rel)
    for rel in check.Sources(check.Configuration.declared()).paths():
        if rel not in candidates:
            candidates.append(rel)
    return candidates


def _under(directory: Path) -> list[str]:
    """Every file under that directory, as the specification would write its path.

    A dotted directory is left out: what is inside one is nobody's code.
    """
    held = []
    for current, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        held.extend(Path(current, name).relative_to(ROOT).as_posix() for name in sorted(files))
    return held


# srs-end: FR-VIEW-370
# implements: FR-VIEW-380
def mark_at(rel: str, lineno: int) -> dict | None:
    """The mark whose annotation stands on `lineno` of `rel`.

    Read through the checker's grammar, so the region printed and the region
    a line is answered from are one.
    """
    marks, _unmatched = check.Annotated(ROOT / rel).regions()
    for mark in marks:
        if lineno in mark["lines"]:
            return mark
    return None


# srs-end: FR-VIEW-380
# implements: FR-VIEW-400
def region_caveat(mark: dict, total: int) -> str:
    """What is wrong with a region, or nothing where an `srs-end:` ended it.

    Its own sentence rather than part of the range, because a block names the
    range in a field and has nowhere to hide a caveat.
    """
    if mark["how"] == "next":
        return "no srs-end: stops at the next annotation, line {}; may be incomplete".format(mark["stop"])
    if mark["how"] == "bound":
        return f"no srs-end: cut at {check.REGION_BOUND} lines; may be incomplete"
    if mark["how"] == "eof":
        return "no srs-end: runs to the end of the file"
    if mark["how"] == "file":
        text = f"the whole file, {total} lines"
        return text + "; the first {} shown".format(mark["last"]) if mark["last"] < total else text
    return ""


def region_note(mark: dict, total: int) -> str:
    """What a reading says of a region: its lines, and where it stopped without an `srs-end:`.

    Never among the file's numbered lines.
    """
    caveat = region_caveat(mark, total)
    if mark["how"] == "file":
        return caveat
    text = "lines {}–{}".format(mark["first"], mark["last"])  # noqa: RUF001 — the en dash joins a range
    return f"{text} — {caveat}" if caveat else text


def children_of(model: dict, rid: str) -> list[tuple[str, str]]:
    """Down the tree is *incoming* `derives_from`/`refines`.

    Those links point from the specific requirement up to the general one.
    """
    result = []
    for field, source in model["incoming"].get(rid, []):
        if field in ("derives_from", "refines"):
            result.append((source, field))
    return result


def parents_of(entry: dict) -> list[tuple[str, str]]:
    """Up the tree: what this requirement derives from, and what it refines."""
    return [(target, field) for field in ("derives_from", "refines") for target in entry[field]]


# implements: FR-VIEW-460
class Projection:
    """Which fields of each record a reading prints: what the call asked for, over the reading's own.

    A reading has three parameters — which records it answers about, which of
    their fields it prints, and the encoding — and only the first was ever a
    caller's. This is the second. The names are the ones the output prints,
    so one answer teaches the next call: given on their own they replace what
    the reading prints by default, and given with `+` or `-` they widen or
    narrow it.
    """

    def __init__(self, asked: str = "") -> None:
        """The names a call wrote, as it wrote them."""
        self.asked = [word.strip() for word in (asked or "").split(",") if word.strip()]

    def __repr__(self) -> str:
        """What was asked for."""
        return "Projection({})".format(", ".join(self.asked) if self.asked else "the reading's own")

    def over(self, default: tuple) -> tuple:
        """Those names over that reading's own, in the one order a block keeps.

        A name nothing prints is a refusal naming what there is, which is the
        guard and not the way a caller is meant to learn them: the fields are
        written in the guide, and the names are the words the output already
        prints.
        """
        # implements: FR-VIEW-530
        # The names this module declares, and the ones the record being
        # printed declares beside them: a field a card prints and a call
        # cannot ask for is the one answer a caller cannot act on, and the
        # fields of a kind declared elsewhere are only known here through
        # that record's own default.
        known = (*FIELD_NAMES, *(name for name in default if name not in FIELD_NAMES))
        unknown = [name.lstrip("+-") for name in self.asked if name.lstrip("+-") not in known]
        if unknown:
            named = ", ".join(unknown)
            raise ViewError(f"no field {named} — a reading prints {', '.join(known)}")
        # srs-end: FR-VIEW-530
        signed = [name for name in self.asked if name[0] in "+-"]
        bare = [name for name in self.asked if name[0] not in "+-"]
        if signed and bare:
            refusal = (
                "--fields takes either the fields to print or changes to them, not both: "
                f"{', '.join(bare)} name fields and {', '.join(signed)} change the ones this reading prints"
            )
            raise ViewError(refusal)
        if not self.asked:
            return default

        if not signed:
            wanted = set(self.asked)
        else:
            wanted = set(default)
            wanted |= {name[1:] for name in signed if name.startswith("+")}
            wanted -= {name[1:] for name in signed if name.startswith("-")}
        # The region of an annotation is printed beneath that annotation, so a
        # call asking for the regions is asking for the places too: this is
        # where `--source` brought `--where` with it when both were flags.
        if "source" in wanted:
            wanted.add("where")
        # In the order a block keeps, whatever order the call named them in,
        # and `source` after the places it belongs to. A field of the kind
        # being printed and not of this module's own is kept, in the order
        # that kind declares it.
        return tuple(name for name in known if name in wanted)


# srs-end: FR-VIEW-460
# implements: FR-VIEW-450, FR-VIEW-470
class Block:
    """A record as every reading of it prints it: the identifier, then its fields.

    One form rather than one per reading, so that a reading differs from its
    neighbour by which fields it prints and by nothing else, and whoever has
    read one answer can read the next without learning a second shape. The
    writing it goes into, the index a link target's status is read from and
    the decisions nothing else indexes are the state every call repeats, so
    they are the object's.

    A value is written by what it is: a word on the line, a text as a block
    under its name, identifiers inline, and anything a field holds several of
    as a sequence of blocks of this same form.
    """

    def __init__(self, writing: Writing, known: dict, incoming: dict | None = None) -> None:
        """Into that answer, reading statuses from that index of the specification."""
        self.writing = writing
        self.known = known
        self.incoming = incoming if incoming is not None else {}
        self._decisions: dict | None = None
        self._marker: re.Pattern | None = None
        self._decision_marker: re.Pattern | None = None

    def __repr__(self) -> str:
        """What it can name a status for."""
        return f"Block({len(self.known)} records known)"

    def of(self, entry: dict, fields: tuple | list, *, extra: dict | None = None) -> None:
        """That record under its identifier: the key, then the fields this reading prints."""
        self.writing.line("{}:".format(entry["id"]))
        self.under(self.values(entry, fields, extra=extra), self.ordered(entry, fields), INDENT)

    # implements: FR-VIEW-530
    @staticmethod
    def ordered(entry: dict, fields: tuple | list) -> list:
        """Those names in the order the record's own kind is printed in.

        The one order for the kinds this module declares, which is what makes
        two readings of a requirement the same shape — one of them hands the
        two fields a listing prints in the other sequence, and the order is
        this module's rather than that caller's. A kind declared elsewhere is
        printed in the order its own declaration gives, because this module
        holds no order for fields it does not know.
        """
        if kind_named(entry["id"]) in (LAYER_WORD, REGISTER_WORD):
            return list(fields)
        return [name for name in BLOCK_ORDER if name in fields]

    # srs-end: FR-VIEW-530

    def moved(self, before: object, after: object) -> tuple:
        """A field that moved, as one value of it: what it held, then what it holds."""
        return ("scalar", f"{self.side(before)} -> {self.side(after)}")

    @staticmethod
    def side(value: object) -> str:
        """One side of a field that moved: a list in brackets, and a side carrying nothing as the one sign."""
        if isinstance(value, list):
            return "[{}]".format(", ".join(value)) if value else ABSENT
        return str(value) if value else ABSENT

    def under(self, values: dict, fields: tuple | list, indent: str) -> None:
        """Those values, in the one order, every field this reading prints whether it is carried or not.

        A field printed empty rather than left out: a name the reading was
        asked for and did not answer is indistinguishable from an answer cut
        short, and a name missing from a record is indistinguishable from a
        name this reading does not print.
        """
        # The order is the caller's, resolved by the kind of the record: the
        # method above is the one place that decides it.
        for name in fields:
            value = values.get(name)
            self.wrote(name, value if value is not None else ("scalar", ABSENT), indent)

    def wrote(self, name: str, value: tuple, indent: str) -> None:
        """One field: its name, and its value written the way that kind of value is written.

        The kinds are the ones below, each a method of its own name: a form
        with seven kinds of value in one branch is a form nobody can add an
        eighth to (PY-130).
        """
        kind, held = value
        getattr(self, f"_{kind}")(name, held, indent)

    def _scalar(self, name: str, held: str, indent: str) -> None:
        """A value that is one word or one sentence: on the line of its name."""
        self.writing.line(f"{indent}{name}: {held}")

    def _ids(self, name: str, held: list, indent: str) -> None:
        """Identifiers: inline, so that the whole of a link field is read at once."""
        self.writing.line(f"{indent}{name}: [{', '.join(held)}]{self.statuses(held)}")

    def _text(self, name: str, held: str, indent: str) -> None:
        """Prose: a block under its name, broken at the width and indented inside it."""
        self.writing.line(f"{indent}{name}: |")
        self.writing.line(wrap(held, indent=indent + INDENT))

    def _verbatim(self, name: str, held: list, indent: str) -> None:
        """Lines of a file: as the file holds them, indentation and all."""
        self.writing.line(f"{indent}{name}: |")
        for line in held:
            # An empty line of the source is written empty: indentation
            # carrying nothing is whitespace nobody put there.
            self.writing.line(f"{indent}{INDENT}{line}" if line.strip() else "")

    def _items(self, name: str, held: list, indent: str) -> None:
        """Things of one kind, one to a line under their name, each opened by a dash."""
        self.writing.line(f"{indent}{name}:")
        for item in held:
            self.writing.line(f"{indent}{INDENT}- {item}")

    def _map(self, name: str, held: list, indent: str) -> None:
        """Fields of their own under this one's name, which is the form again one level in."""
        self.writing.line(f"{indent}{name}:")
        for inner, value in held:
            self.wrote(inner, value, indent + INDENT)

    def _blocks(self, name: str, held: list, indent: str) -> None:
        """Several things of one kind, each a block of its own fields."""
        self.writing.line(f"{indent}{name}:")
        self.sequence(held, indent + INDENT)

    def sequence(self, blocks: list, indent: str) -> None:
        """Things of one kind a field holds several of, each a block opened by a dash.

        The dash carries what the identifier carries for a record: where one
        of them ends and the next begins.
        """
        for block in blocks:
            opening = indent + "- "
            for name, value in block:
                self.wrote(name, value, opening)
                opening = indent + INDENT

    def statuses(self, named: list) -> str:
        """What is worth saying about the targets of a link: the status of each one not realized.

        Beside the list rather than under it, and only for what a reader has
        to act on — a dependency still a draft, a target the specification
        does not hold — because the status of every target is the same word
        for all but a handful of them.
        """
        held = [(rid, self.status_of(rid)) for rid in named]
        notes = [f"{rid} {status}" for rid, status in held if status and status != "implemented"]
        return "  # {}".format(", ".join(notes)) if notes else ""

    def status_of(self, rid: str) -> str:
        """The status the specification holds for that identifier, or that it holds none, or nothing at all.

        Nothing at all for a name this reading keeps no status for. A field of
        another kind of record names a decision, a part of a layer or the
        symbols a part declares, and each of those is a store this reading
        does not open — so what it would say of one is what it says of a
        requirement number nobody ever wrote, and that is a sentence a reader
        acts on. Which names it does keep statuses for is the grammar the
        format declares for a requirement, asked of the module that declares
        it.
        """
        other = self.known.get(rid)
        if other:
            return other["status"] or "?"
        return "unknown" if check.Configuration.declared().in_text.fullmatch(rid) else ""

    def values(self, entry: dict, fields: tuple | list, *, extra: dict | None = None) -> dict:
        """Every field of that record this reading asked for, with how each is written.

        Computed for what was asked and nothing else: the decisions naming a
        requirement are a read of their own, and a listing does not open the
        decision log.
        """
        held: dict[str, tuple] = {}
        for taken in (self._what, self._says, self._tied, self._pointed_at, self._carries, self._decided, self._layer):
            held.update(taken(entry, fields))
        held.update(extra or {})
        return held

    @staticmethod
    def _what(entry: dict, fields: tuple | list) -> dict:
        """What the record is: its title, where it stands in its life, and when it was written.

        A field the record's own kind requires is printed whether it is
        carried or not, because its absence is a fault of that record rather
        than a field it has none of; a question is required to carry a status
        and has no verification method at all, so one asked for of a question
        reads as the one sign like any other field it does not hold.
        """
        held = {}
        # implements: FR-VIEW-530
        # The method is a requirement's alone: a question has none and a
        # decision has none, and asked for of either it reads as absent
        # rather than as a record missing what it owes.
        owed = ("status", "verification") if kind_named(entry["id"]) == "requirement" else ("status",)
        # srs-end: FR-VIEW-530
        for name in ("title", "status", "verification", "created"):
            if name in fields and (entry.get(name) or name in owed):
                held[name] = ("scalar", entry.get(name) or "?")
        return held

    def _says(self, entry: dict, fields: tuple | list) -> dict:
        """What it obliges, and why it was written that way."""
        held = {}
        if "statement" in fields and entry.get("statement"):
            held["statement"] = ("text", entry["statement"])
        if "rationale" in fields and entry.get("rationale"):
            held["rationale"] = ("text", self.unmarked(entry["rationale"]))
        # implements: FR-VIEW-500
        # The marker opening it is taken off as a rationale's is: the name of
        # the field says what the paragraph is, in this reading's own words.
        if "decision" in fields and entry.get("decision"):
            held["decision"] = ("text", self.asked(entry["decision"]))
        # srs-end: FR-VIEW-500
        return held

    @staticmethod
    def _tied(entry: dict, fields: tuple | list) -> dict:
        """What it names: the link fields it carries, and the successor where it has one."""
        held = {}
        # A field the record's own kind does not have is a field it carries
        # nothing for, which is the one sign a reading prints for that.
        # implements: FR-VIEW-530
        # A decision's field among them: what it names are identifiers, so it
        # is printed as every other field of identifiers is.
        for field in (*LINK_FIELDS, "about", "settled_by", *DECISION_ONLY):
            if field in fields and entry.get(field):
                held[field] = ("ids", list(entry[field]))
        # srs-end: FR-VIEW-530
        if "superseded_by" in fields and entry.get("superseded_by"):
            held["superseded_by"] = ("ids", [entry["superseded_by"]])
        return held

    def _pointed_at(self, entry: dict, fields: tuple | list) -> dict:
        """What names it, which is the half no record of its own holds."""
        held = {}
        for field, name in INCOMING_FIELD.items():
            if name not in fields:
                continue
            sources = [source for held_field, source in self.incoming.get(entry["id"], []) if held_field == field]
            if sources:
                held[name] = ("ids", sources)
        return held

    @staticmethod
    def _carries(entry: dict, fields: tuple | list) -> dict:
        """The files that carry it out, and whatever a rule is exempted on."""
        held = {}
        for field in ("code", "tests", "exempt"):
            if field in fields and entry.get(field):
                held[field] = ("items", list(entry[field]))
        return held

    # implements: FR-VIEW-530
    @staticmethod
    def _layer(entry: dict, fields: tuple | list) -> dict:
        """The fields a record of the architecture layer declares, in the forms this reading writes.

        Which of them hold identifiers and which hold paths the layer does not
        declare, so it is read off the value rather than written down a second
        time here: an item carrying a separator or a suffix is a path, and
        what a list of them is written as is what a requirement's `code` is
        written as. Last of the takers, so a field a layer's kind happens to
        share with a requirement is answered by the taker that already knew
        it.
        """
        if kind_named(entry["id"]) not in (LAYER_WORD, REGISTER_WORD):
            return {}
        held = {}
        for name in fields:
            value = entry.get(name)
            # What another taker already knows how to write is left to it:
            # the name and the status are scalars it reads, and the prose is
            # a block, which this would have flattened into one line.
            if not value or name in ("title", "status", *check.REQUIREMENT.parts):
                continue
            if isinstance(value, list):
                paths = any("/" in str(item) or "." in str(item) for item in value)
                held[name] = ("items" if paths else "ids", [str(item) for item in value])
            else:
                held[name] = ("scalar", str(value))
        return held

    # srs-end: FR-VIEW-530

    def _decided(self, entry: dict, fields: tuple | list) -> dict:
        """What was decided about it, each named the way a decision is cited."""
        if "decisions" not in fields:
            return {}
        naming = [citation(record) for record in self.decisions(entry["id"])]
        return {"decisions": ("items", naming)} if naming else {}

    def unmarked(self, text: str) -> str:
        """That rationale without the marker opening it, which the name of the field says instead.

        The marker is the project's own word, read from its configuration
        rather than spelled here, so a project whose lexicon opens a rationale
        with another word has that word taken off too.
        """
        if self._marker is None:
            self._marker = check.Configuration.declared().rationale
        return self._marker.sub("", text, count=1).lstrip()

    def asked(self, text: str) -> str:
        """That decision paragraph without the marker opening it, for the reason a rationale loses its own."""
        if self._decision_marker is None:
            self._decision_marker = check.Configuration.declared().decision
        return self._decision_marker.sub("", text, count=1).lstrip()

    # implements: FR-VIEW-420
    def decisions(self, rid: str) -> list:
        """The decisions whose own field names that requirement, the log read once per answer."""
        if self._decisions is None:
            self._decisions = Decisions().index()
        return Decisions().naming(rid, self._decisions)

    # srs-end: FR-VIEW-420


# srs-end: FR-VIEW-450, FR-VIEW-470
class Terminal:
    """One reading of the specification, projected into an answer a person reads.

    The model and the writing are the state every projection repeats, so
    they are the object's; each method below is one of the readings, and
    what it produced is in the writing afterwards.
    """

    def __init__(self, taken: Model, writing: Writing | None = None, asked: str = "") -> None:
        """That reading, written into that answer — a new one where none is given.

        `asked` is the fields the call named, which every reading below
        resolves against its own default rather than being handed a list.
        """
        self.reading = taken
        self.model = taken.data
        self.writing = writing if writing is not None else Writing()
        self.block = Block(self.writing, by_id(self.model), self.model["incoming"])
        self.projection = Projection(asked)

    def __repr__(self) -> str:
        """What the reading holds."""
        return f"Terminal({len(self.model['requirements'])} requirements)"

    def problems(self) -> None:
        """What the checker found, where it found anything: a broken specification says so first."""
        if not self.model["problems"]:
            return
        self.writing.line(
            "{} problem(s) in the specification — run srs-dd/spec check for the full report:".format(
                len(self.model["problems"])
            )
        )
        for text in self.model["problems"][:PROBLEMS_SHOWN]:
            self.writing.line(f"  {text}")
        if len(self.model["problems"]) > PROBLEMS_SHOWN:
            self.writing.line("  … {} more".format(len(self.model["problems"]) - PROBLEMS_SHOWN))
        self.writing.line()

    # implements: FR-VIEW-250
    def counts(self) -> None:
        """How many requirements there are, by status, and what the areas hold."""
        counts = {}
        for entry in self.model["requirements"]:
            counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        parts = [f"{status} {counts.get(status, 0)}" for status in STATUSES]
        unknown = sorted(set(counts) - set(STATUSES))
        parts.extend("{} {}".format(status or "?", counts[status]) for status in unknown)
        total = len(self.model["requirements"])
        self.writing.line(
            "{} {}   {}".format(str(total), "requirement" if total == 1 else "requirements", " · ".join(parts))
        )
        self.areas()

    # srs-end: FR-VIEW-250
    # implements: FR-VIEW-250
    def areas(self) -> None:
        """The partition every identifier carries, with what each holds.

        Printed beside the count, and separately on request: a reader who
        knows to ask for the areas did not need them, and the one this is for
        does not know the partition exists, so the unprompted line is the
        half the requirement binds and the flag is one spelling of asking.
        Declared areas rather than the ones in use, so an area a project drew
        and has not filled reads as empty instead of missing; one carrying
        requirements without being declared is appended rather than dropped,
        because the count is wrong if it is left out and the checker is the
        place that refuses it.
        In the order the project declared them, not alphabetical: the same
        reading STATUSES gets in the count above it.
        """
        held = {}
        for entry in self.model["requirements"]:
            held[entry["area"]] = held.get(entry["area"], 0) + 1
        areas = list(self.model["areas"])
        areas.extend(sorted(set(held) - set(areas)))
        parts = [f"{area} {held.get(area, 0)}" for area in areas]
        self.writing.line(
            "{} {}   {}".format(str(len(areas)), "area" if len(areas) == 1 else "areas", " · ".join(parts))
        )

    # srs-end: FR-VIEW-250
    # implements: FR-VIEW-360, FR-VIEW-490
    def vocabulary(self) -> None:
        """The words the checker accepts in a requirement's block.

        And nothing of what the standard says about them.

        Read off the checker's own constants and the project's configuration,
        never spelled here: the standard says what the words mean and when to
        use them, the checker refuses a block written outside them, and this
        prints the checker's list so that a procedure that needs a status or a
        field name asks for forty words instead of the standard.
        In the order the checker keeps them — the lifecycle for the statuses,
        the block's own order for the fields — which is the order a reader
        meets them in.
        """
        declared = check.Configuration.declared()
        for label, words in (
            ("types", check.TYPES),
            ("statuses", STATUSES),
            ("verification", check.VERIFICATIONS),
            ("fields", (check.NAMED_FIELD, *check.SCALAR_FIELDS, *check.LIST_FIELDS)),
            ("required", check.REQUIRED_FIELDS),
        ):
            self._said(label, " ".join(words))
        # implements: FR-VIEW-480
        # Everything the project declared, beside the words the checker
        # accepts: seven of these keys had no reading of their own, so a
        # procedure that needed the roots, the prices or the lexicon's
        # negations had the configuration file and nothing else, and an agent
        # that opens that file for one key reads the rest of it.
        #
        # What the tooling will use rather than what the file happens to
        # carry: a key the project left out is answered by the format's own
        # fallback and is the lexicon a statement will be read against, so a
        # row that vanished with the key would send the reader to the file to
        # find out what it defaulted to. A key the format defines no fallback
        # for — the prices, the two addresses, the name, the width — prints
        # where the project declared one and nowhere else.
        #
        # A declared value that prints as nothing keeps its row: an empty row
        # and no row read the same to whoever is looking for the key, and the
        # two are not the same answer — the first is what the project set, the
        # second sends the reader to the format's fallback.
        self._declared(declared)
        for key, value in sorted({**declared.values, **declared.settings}.items(), key=order_of):
            if key != "areas":
                self._said(SETTING_LABELS.get(key, key), printable(value))
        self._layers()
        # srs-end: FR-VIEW-480

    def _said(self, label: str, text: str) -> None:
        """One row of a reading whose answer is a label and what stands under it."""
        self.writing.line("{} {}".format(f"{label:<13}", text))

    def _layers(self) -> None:
        """What each layer the project keeps is configured with, under that layer's own name.

        Asked of the layer's own reading, the way a field of one of its records
        is: the engine ships a layer's module only where the project keeps the
        layer, and what a key the project declared none for falls back to is
        that module's to answer rather than this one's.
        The name stands in front of the key because all three configurations
        declare `rules`, and a row that did not say whose it was would be read
        as the specification's. The layers are the ones this file already
        names rather than a second list of them beside it.
        """
        for name, _letters, _word in LAYERS:
            module = SHIPPED.layer(name)
            if module is None:
                continue
            for key, value in sorted(module.settings().items(), key=order_of):
                self._said(f"{name} {key}", printable(value))

    def _declared(self, declared: check.Configuration) -> None:
        """The areas by name, and under them a line for each that says what it holds."""
        self._said("areas", " ".join(area.name for area in declared.declarations))
        for area in declared.declarations:
            if area.description:
                self.writing.line("  {} {}".format(f"{area.name:<11}", area.description))

    # srs-end: FR-VIEW-360

    # implements: FR-VIEW-510
    # The questions as lines rather than as cards: what a caller takes from
    # this is the identifier, and the record itself is one reading away. In
    # the citation's own form, so that a line of this answer is what a report
    # about that question has to carry anyway.
    def questions(self, status: str = "") -> None:
        """Every question the project holds, open and settled alike, or those of one status."""
        self._records("question", Questions().index(), status, counted=check.QUESTION_STATUSES)

    # srs-end: FR-VIEW-510

    # implements: FR-VIEW-520
    # Read when the journal is asked for and not before, as a citation of a
    # decision is: a listing of the requirements does not open the log.
    def journal(self, status: str = "") -> None:
        """Every decision the project recorded, or those whose status is the word the call gave."""
        self._records("decision", Decisions().index(), status)

    # srs-end: FR-VIEW-520

    def _records(self, named: str, held: dict, status: str, counted: tuple = ()) -> None:
        """A count of those records, the tally of whatever statuses the format fixes, then a line each.

        Ordered by number and not as text, as every reading orders
        identifiers; the narrowing is an exact word, because a status is the
        project's own and this reading translates nothing.
        """
        ordered = sorted(held.values(), key=lambda entry: parse.id_key(entry["id"]))
        wanted = [entry for entry in ordered if not status or entry["status"] == status]
        self.writing.line(
            "{} {}{}{}{}".format(
                len(wanted),
                named,
                "" if len(wanted) == 1 else "s",
                f" {status}" if status else "",
                self._tally(held, counted) if counted and not status else "",
            )
        )
        for entry in wanted:
            self.writing.line(citation(entry))
        if not wanted and held:
            self.writing.aside(f"no {named} of that status among the {len(held)} this project holds\n")

    @staticmethod
    def _tally(held: dict, counted: tuple) -> str:
        """How many of each status the format fixes, which is a tally only where it fixes them."""
        return "   " + " · ".join(
            f"{word} {sum(1 for entry in held.values() if entry['status'] == word)}" for word in counted
        )

    # srs-end: FR-VIEW-290
    # implements: FR-VIEW-270, FR-VIEW-280, FR-VIEW-290
    def prose(self, args: object) -> None:
        """The prose half of a text search, and what it left out.

        After the requirements rather than before: the cheap answer is read
        first, and a line of prose is as long as its meaning.
        """
        if not args.grep:
            return
        narrowed = [name for name in ("area", "status", "type", "verification", "code") if getattr(args, name, None)]
        hint = path_hint(args.grep)
        documents = Prose(self.model["requirements"])
        present, missing = documents.readable()

        if narrowed:
            # A filter is a statement that the question is about requirements.
            # Said out loud, because a reader never told concludes the prose
            # is not searched at all and stops asking.
            self.writing.line(f"prose not searched: --{narrowed[0]} asks about requirements")
        else:
            hits = Prose.grep(args.grep, present)
            for path, lineno, text in hits[:PROSE_HIT_LIMIT]:
                self.writing.line("{}  {}".format(f"{path}:{lineno}", text))
            if len(hits) > PROSE_HIT_LIMIT:
                self.writing.line(f"{len(hits) - PROSE_HIT_LIMIT} more line(s) in the prose are not shown")
            if missing:
                self.writing.line("not searched, the project has no {}".format(", ".join(missing)))
            # On a hit and on a miss alike: a reader told only when something
            # matched learns what is out of reach from the answers that found
            # something, and the answer that found nothing is the one that
            # sends them to a search of their own over the files.
            never = documents.never()
            if never:
                self.writing.line("never searched: {}".format(", ".join(never)))
        if hint:
            self.writing.line(f"{hint} is a path — `--code {hint}` answers about it")

    # srs-end: FR-VIEW-270, FR-VIEW-280, FR-VIEW-290
    # implements: FR-VIEW-320
    def line(self, entry: dict, *, statements: bool = False) -> None:
        """One requirement as the block a reader chooses by, with what it obliges on request."""
        # Status and title — what choosing between them is done on. Not where
        # the record is written: a reader of the specification reaches it by
        # its identifier, which is its name inside `specs/`.
        # implements: FR-VIEW-350
        # The statement on request: what the requirement obliges, so that the
        # reader chooses by it rather than by the title — and never the
        # rationale, which is read once the choice is made, in the card.
        self.printed(entry, (*LISTED, "statement") if statements else LISTED)
        # srs-end: FR-VIEW-350

    # srs-end: FR-VIEW-320
    def listing(self, entries: list, *, statements: bool = False) -> None:
        """Those requirements, a line each, or the sentence that says none matched."""
        if not entries:
            self.writing.line("nothing matches")
            return
        for entry in entries:
            self.line(entry, statements=statements)

    # implements: FR-VIEW-300
    def line_answer(self, path: str, line: int, *, listing: bool, statements: bool = False) -> None:
        """What a line of a file marks, and how many the whole file answers for.

        The second from the path mode, so the two never disagree about the file.
        """
        carried = Carried(path)
        marked, mark = carried.at(line)
        whole = self.reading.requirements_for_path(path)
        if not listing:
            self.counts()
            self.writing.line()
        if mark is not None:
            total = carried.lines()
            self.writing.line(
                "{}:{} is in the region of the annotation at line {}, {}".format(
                    path, line, mark["lines"][0], region_note(mark, total)
                )
            )
        elif marked:
            self.writing.line(f"{path}:{line} is in no region; the file carries these as a whole")
        index = by_id(self.model)
        # implements: INV-SPEC-090
        entries = [index[rid] for rid in sorted(marked, key=parse.id_key) if rid in index]
        unknown = sorted((rid for rid in marked if rid not in index), key=parse.id_key)
        # srs-end: INV-SPEC-090
        if not entries and not unknown:
            self.writing.line(f"no annotation covers {path}:{line}")
        for entry in entries:
            self.line(entry, statements=statements)
        for rid in unknown:
            self.writing.line(f"{rid}:")
            self.writing.line(f"{INDENT}note: annotated here, not in the specification")
        self.writing.line(
            f"the whole file answers for {len(whole)} requirement(s) — --code {path} without a line lists them"
        )

    # srs-end: FR-VIEW-300

    # srs-end: FR-VIEW-400
    # implements: FR-VIEW-370
    def where(self, entry: dict, *, source: bool = False) -> None:
        """Where the requirement is realized, and on request the region behind each place.

        The places are one field of the record, holding as many of them as
        the specification points at, so the answer is the record's own block
        with that field in it rather than a shape of its own. A requirement
        nothing realizes is answered by that field standing empty rather than
        by a sentence of this reading's own: the absence is what was asked
        about, and the form already has a way to write one.
        """
        self.printed(entry, REGIONS if source else PLACES)

    def places(self, places: list, *, source: bool) -> list:
        """Each place as a block of its own: the file, the line, which half of the pair, the region.

        The files no line speaks for come first: under the regions the answer
        runs long, and which file must be opened whole is the fact not to
        miss.
        """
        held = [
            self.place(rel, None, None, source=source, note="named in the fields, no annotation names it")
            for rel, lineno, _keyword in places
            if lineno is None
        ]
        held += [self.place(rel, lineno, keyword, source=source) for rel, lineno, keyword in places if lineno]
        return held

    def place(self, rel: str, lineno: int | None, keyword: str | None, *, source: bool, note: str = "") -> list:
        """One place as a block of the same three fields, absent where the file carries no annotation."""
        block = [
            ("file", ("scalar", rel)),
            ("line", ("scalar", str(lineno) if lineno is not None else ABSENT)),
            ("kind", ("scalar", keyword or ABSENT)),
        ]
        if note:
            block.append(("note", ("scalar", note)))
        # implements: FR-VIEW-380
        if source:
            region = self.region(rel, lineno) if lineno is not None else []
            block.append(("source", ("map", region) if region else ("scalar", ABSENT)))
        # srs-end: FR-VIEW-380
        return block

    # implements: FR-VIEW-380
    def region(self, rel: str, lineno: int) -> list:
        """The region that annotation marks: its lines, what is wrong with it, and the text itself.

        The text as the file holds it, indentation and all: a region that
        claims to be the source is one somebody can paste back.
        """
        lines = check.Annotated(ROOT / rel).lines()
        mark = mark_at(rel, lineno)
        if mark is None:
            return []
        held = [("lines", ("scalar", "{}-{}".format(mark["first"], mark["last"])))]
        caveat = region_caveat(mark, len(lines))
        if caveat:
            # implements: FR-VIEW-400
            # In the field that names the region, never among the file's own lines.
            held.append(("note", ("scalar", caveat)))
            # srs-end: FR-VIEW-400
        held.append(("text", ("verbatim", lines[mark["first"] - 1 : mark["last"]])))
        return held

    # srs-end: FR-VIEW-380

    # srs-end: FR-VIEW-370

    # srs-end: FR-VIEW-240
    # implements: FR-VIEW-010
    def card(self, entry: dict, *, rationale: bool = True) -> None:
        """One requirement whole: what it says, what it is tied to, and what was decided about it.

        The same block the listing prints, widened to every field the record
        carries — the links in both directions among them, which is what a
        change to it reaches.
        The rationale is the one part of it a caller is allowed to decline,
        because it is two thirds of the card and is read once the requirement
        has been chosen rather than while choosing it.
        """
        # implements: FR-VIEW-430
        # Declined rather than cut away: a caller trimming it by a line count
        # cannot know where it ends, since that moves with every record, and a
        # count that falls short costs a second call for the same requirement.
        self.printed(entry, self.own_fields(entry, rationale=rationale))
        # srs-end: FR-VIEW-430

    # implements: FR-VIEW-500
    @staticmethod
    def own_fields(entry: dict, *, rationale: bool) -> tuple:
        """What this record's own kind is printed with where the call named no fields."""
        if check.RE_QUESTION_ID.match(entry["id"]):
            return QUESTION_FULL
        # implements: FR-VIEW-530
        if RE_ADR_ID.match(entry["id"]):
            return DECISION_FULL
        if check.RE_ARTICLE_ID.match(entry["id"]):
            return ARTICLE_FULL
        if kind_named(entry["id"]) == REGISTER_WORD:
            return register_fields(entry["id"])
        if check.RE_LAYER_ID.match(entry["id"]):
            return layer_fields(entry["id"])
        # srs-end: FR-VIEW-530
        return FULL if rationale else BARE

    # srs-end: FR-VIEW-500

    # implements: FR-VIEW-460
    def printed(self, entry: dict, default: tuple) -> None:
        """That record in the one form, carrying the fields this call asked for over that default."""
        fields = self.projection.over(default)
        self.block.of(entry, fields, extra=self.added(entry, fields))

    def added(self, entry: dict, fields: tuple) -> dict:
        """What a field names that the record itself does not hold: where it is realized.

        Computed only where it was asked for, because it reads every file the
        record names and every annotation in them.
        """
        if "where" not in fields:
            return {}
        places = realized(entry)
        if not places:
            return {}
        return {"where": ("blocks", self.places(places, source="source" in fields))}

    # srs-end: FR-VIEW-460

    # srs-end: FR-VIEW-010

    # implements: FR-VIEW-030
    def tree(self, rid: str, *, upwards: bool) -> bool:
        """What derives from that requirement, or what it derives from; false where nothing holds it.

        The walk is the selection and not the shape of the answer. The
        derivation is a graph rather than a tree — a requirement derived from
        two others is under both of them — so a nested form prints such a
        record once per path and a reader counts it twice. Every record the
        walk reaches is printed once, as the block of what it is and the links
        the walk followed, and those links are the shape.
        """
        known = self.block.known
        if known.get(rid) is None:
            return False
        default = (*LISTED, "derives_from", "refines") if upwards else (*LISTED, "derived_by", "refined_by")
        reached = [rid]
        seen = {rid}
        index = 0
        while index < len(reached):
            node, index = reached[index], index + 1
            entry = known.get(node)
            edges = (parents_of(entry) if entry else []) if upwards else children_of(self.model, node)
            for other, _field in sorted(edges):
                if other not in seen:
                    seen.add(other)
                    reached.append(other)
        for node in reached:
            entry = known.get(node)
            if entry is None:
                self.writing.line(f"{node}:")
                self.writing.line(f"{INDENT}note: not in the specification")
                continue
            self.printed(entry, default)
        return True

    # srs-end: FR-VIEW-030

    # implements: FR-VIEW-240
    def citations(self, wanted: list[str]) -> int:
        """The citation of each identifier named, and a line beside the answer for each one nothing holds."""
        known = by_id(self.model)
        # implements: FR-VIEW-330
        # Decisions are read only when one is asked for: a citation of ten
        # requirements does not open the decision log.
        if any(RE_ADR_ID.match(rid) for rid in wanted):
            known = dict(known, **Decisions().index())
        # srs-end: FR-VIEW-330
        missing = [rid for rid in wanted if rid not in known]
        for rid in wanted:
            if rid in known:
                self.writing.line(citation(known[rid]))
        for rid in missing:
            self.writing.aside(self.nothing_holds(rid))
        return 1 if missing else 0

    # srs-end: FR-VIEW-240

    def summary(self) -> None:
        """The whole reading at a glance: the problems, the counts, the areas, every requirement."""
        self.problems()
        self.counts()
        self.writing.line()
        self.listing(self.reading.entries)

    def selection(self, args: object, *, counted: bool = False) -> None:
        """What a call's filters select — or what one line of a file answers for.

        `counted` puts the counts and the areas above the list, which is what
        a reading that was not asked for a list does.
        """
        self.problems()
        if getattr(args, "code", None) and self._about_a_line(args, counted=counted):
            return
        entries = self.reading.select(args)
        if counted:
            self.counts()
            self.writing.line()
        self.listing(entries, statements=getattr(args, "statements", False))
        self.prose(args)

    # implements: FR-VIEW-300
    # Its own branch: the path mode answers from three sources and this from annotations
    # alone, and the count beside the answer is the path mode's.
    def _about_a_line(self, args: object, *, counted: bool) -> bool:
        """Whether the path carried a line, which is a question about that line alone."""
        path, line = Carried.split(args.code)
        if line is not None:
            self.line_answer(path, line, listing=not counted, statements=getattr(args, "statements", False))
            return True
        head, sep, tail = args.code.rpartition(":")
        if sep and tail.isdigit() and (ROOT / head).is_dir():
            self.writing.line(f"{head} is a directory; a line belongs to a file")
            return True
        return False

    # srs-end: FR-VIEW-300

    def record(self, identifier: str, *, source: bool = False, tree: bool = False, up: bool = False) -> int:
        """One requirement, read by whichever of the selectors the call named.

        The places it is realized, the regions behind those places, or its
        tree; 1 and a line beside the answer where the specification holds no
        such identifier. Each of these readings is written for one
        requirement and the caller holds the call to one; the card is the
        reading that takes several, and `cards` is it.
        """
        self.problems()
        if tree:
            if self.tree(identifier, upwards=up):
                return 0
            # implements: FR-VIEW-450
            # The walk is over the link fields, which only a requirement
            # carries: a record of another kind is answered with those fields
            # standing absent, in the same call, rather than with a refusal
            # that calls it a requirement and sends the caller back for the
            # record itself.
            entry = self.resolving([identifier]).get(identifier)
            if entry is None:
                self.writing.aside(self.nothing_holds(identifier))
                return 1
            walked = ("derives_from", "refines") if up else ("derived_by", "refined_by")
            self.printed(entry, (*LISTED, *walked))
            return 0
            # srs-end: FR-VIEW-450
        entry = self.resolving([identifier]).get(identifier)
        if entry is None:
            self.writing.aside(self.nothing_holds(identifier))
            return 1
        self.where(entry, source=source)
        return 0

    # implements: FR-VIEW-500
    # The questions are read only when one is asked for, as the decisions
    # are: a call after ten requirements does not open the document of what
    # the specification has not settled, and the identifier says which of the
    # two this call is about.
    def resolving(self, wanted: list[str]) -> dict:
        """The records a call's identifiers resolve in: the requirements, and the other kinds where one is named."""
        known = by_id(self.model)
        if any(check.RE_QUESTION_ID.match(rid) for rid in wanted):
            known = dict(known, **Questions().index())
        # implements: FR-VIEW-530
        # Opened on the same terms as the questions: a call about ten
        # requirements does not read the decision log, and the identifier is
        # what says which of the kinds this call is about.
        if any(RE_ADR_ID.match(rid) for rid in wanted):
            known = dict(known, **{rid: decision_record(entry) for rid, entry in Decisions().index().items()})
        if any(kind_named(rid) == LAYER_WORD for rid in wanted):
            known = dict(known, **layer_records(wanted))
        if any(check.RE_ARTICLE_ID.match(rid) for rid in wanted):
            known = dict(known, **article_records(wanted))
        if any(kind_named(rid) == REGISTER_WORD for rid in wanted):
            known = dict(known, **register_records(wanted))
        # srs-end: FR-VIEW-530
        return known

    @staticmethod
    def nothing_holds(identifier: str) -> str:
        """What a reading says about an identifier nothing holds, in the words of the kind it names."""
        return f"no {kind_named(identifier)} {identifier}\n"

    # srs-end: FR-VIEW-500

    # implements: FR-VIEW-440
    def linked_to(self, entry: dict) -> list[str]:
        """The requirements this one's links name, in the order the card prints them.

        Both directions and every field, because the question the links are
        read for — what a change here reaches — does not care which end the
        link is stored at. A requirement named by two fields is one answer.
        """
        named = [target for field in (*LINK_FIELDS, "about", "settled_by") for target in entry.get(field) or []]
        if entry.get("superseded_by"):
            named.append(entry["superseded_by"])
        named += [source for _, source in self.model["incoming"].get(entry["id"], [])]
        return list(dict.fromkeys(named))

    # srs-end: FR-VIEW-440
    # implements: FR-VIEW-010
    def cards(self, identifiers: list[str], *, rationale: bool = True, linked: bool = False) -> int:
        """The card of every requirement named, in the order the call named them.

        The banner of the specification's own problems once rather than once
        per identifier, and an identifier the specification does not hold
        said in its place without taking the rest down with it: a call after
        three requirements that mistyped one still wants the other two. The
        code is the one a single unknown identifier already ends on.
        """
        self.problems()
        known = self.resolving(identifiers)
        printed: set[str] = set()
        unknown = 0
        for identifier in identifiers:
            entry = known.get(identifier)
            if entry is None:
                self.writing.aside(self.nothing_holds(identifier))
                unknown += 1
                continue
            # A record the call named and an earlier one's links already printed
            # keeps its own links: printed once, walked anyway, or a call naming
            # two answers with less than the same call split in two.
            if not linked or identifier not in printed:
                self.card(entry, rationale=rationale)
                printed.add(identifier)
            # implements: FR-VIEW-440
            # One level: the links of the linked are 3.4 more records apiece,
            # which is most of an area for one question. Nothing twice, and
            # only under the request — without it this reading prints what the
            # call named, however often the call named it.
            for target in self.linked_to(entry) if linked else []:
                other = known.get(target)
                if other is None or target in printed:
                    continue
                self.card(other, rationale=rationale)
                printed.add(target)
            # srs-end: FR-VIEW-440
        return 1 if unknown else 0

    # srs-end: FR-VIEW-010

    # implements: FR-VIEW-540
    def value(self, identifier: str, field: str) -> int:
        """One field of one record, answered as the value it holds and nothing else.

        Every other reading answers in the form a record is printed in,
        which is a form for a reader. This one is handed to a write, so a
        list is written the way the write takes one and a field the record
        carries nothing for is nothing rather than the sign a card prints
        for it: that sign is a word, and a write would store the word.
        """
        entry = self.resolving([identifier]).get(identifier)
        if entry is None:
            raise ViewError(self.nothing_holds(identifier).strip())
        held = self.held(entry, field)
        if held:
            self.writing.line(held)
        return 0

    @staticmethod
    def held(entry: dict, field: str) -> str:
        """What that record holds for that field, in the spelling a write of it takes.

        The names are read off the record rather than off this module's own
        list: a kind declared elsewhere carries fields this module never
        hears of, and those are the ones a write of that record takes.
        """
        if field not in entry or field in PLACE:
            carried = ", ".join(sorted(name for name in entry if name not in PLACE))
            kind = kind_named(entry["id"])
            raise ViewError(f"no field {field} of {kind} {entry['id']} — the record carries {carried}")
        held = entry[field]
        return ",".join(held) if isinstance(held, list) else str(held or "").strip()

    # srs-end: FR-VIEW-540

    # implements: FR-VIEW-040
    def coverage(self) -> None:
        """Every gap the reading holds: no tests, code before approval, a draft underneath, orphan code."""
        self.counts()
        self.writing.line()
        self._untested()
        self.writing.line()
        self._ahead()
        self.writing.line()
        self._resting()
        self.writing.line()
        self._orphans()

    def _untested(self) -> None:
        """What is built and lists nothing that would catch it breaking."""
        gap = [e for e in self.model["requirements"] if e["status"] in ("implemented", "partial") and not e["tests"]]
        self.writing.line(f"Realized without listed tests: {len(gap)}")
        for entry in gap:
            self.printed(entry, ("status", "verification", "title"))

    def _ahead(self) -> None:
        """What carries code while it is still a draft, which is building before approval."""
        gap = [e for e in self.model["requirements"] if e["status"] == "draft" and e["code"]]
        self.writing.line(f"Draft with code — implementation ahead of approval: {len(gap)}")
        for entry in gap:
            self.printed(entry, ("title", "code"))

    def _resting(self) -> None:
        """What is built on something nobody has approved, by the field that reaches it."""
        known = by_id(self.model)
        gap: dict[str, dict[str, list[str]]] = {}
        for entry in self.model["requirements"]:
            if entry["status"] not in ("implemented", "partial"):
                continue
            for field in GROUND_FIELDS:
                for target in entry[field]:
                    other = known.get(target)
                    if other and other["status"] == "draft":
                        gap.setdefault(entry["id"], {}).setdefault(field, []).append(target)
        # Counted by requirement and listed by link: which field reaches which draft is what a
        # reader acts on, and counting the links inflated the number an audit starts from.
        self.writing.line(f"Realized but resting on a draft: {len(gap)}")
        for rid, fields in gap.items():
            # The fields that reach a draft are the block's own set here, and
            # the targets in them are those drafts rather than every target
            # the field holds — which is why they are given rather than read.
            reaching = {field: ("ids", targets) for field, targets in fields.items()}
            self.block.of(known[rid], tuple(reaching), extra=reaching)

    def _orphans(self) -> None:
        """The code no requirement that has not been cancelled points at."""
        self.writing.line(
            "Code files no requirement references: {} of {}".format(
                len(self.model["orphan_code"]), self.model["code_total"]
            )
        )
        for path in self.model["orphan_code"]:
            self.writing.line(f"{INDENT}- {path}")

    # srs-end: FR-VIEW-040
    # implements: FR-VIEW-050
    def comparison(self, diff: dict) -> None:
        """What the working tree gained, lost and changed since the revision compared against."""
        self.writing.line(
            "{}  {}".format("Changes since {}".format(diff["rev"]), "(working tree against the revision)")
        )
        self.writing.line()
        self.writing.line("added ({})".format(len(diff["added"])))
        for entry in diff["added"]:
            self.printed(entry, LISTED)
        self.writing.line()
        self.writing.line("removed ({})".format(len(diff["removed"])))
        for entry in diff["removed"]:
            self.printed(entry, LISTED)
        self.writing.line()
        self.writing.line("changed ({})".format(len(diff["changed"])))
        for item in diff["changed"]:
            # The group says what happened to the record, so the block says
            # only what it is and which of its fields moved. A field that
            # moved is written as a field of the record and not as a line of
            # this reading's own: one name stands on one line whether the call
            # asked for it or the comparison found it, and the order is the
            # order every other reading prints.
            moved = {field: self.block.moved(before, after) for field, before, after in item["fields"]}
            fields = self.projection.over(("title", *moved))
            carried = dict(self.added(item["entry"], fields))
            carried.update(moved)
            self.block.of(item["entry"], fields, extra=carried)
            if item["statement"]:
                self.block.wrote("statement", ("verbatim", item["statement"]), INDENT)

    # srs-end: FR-VIEW-050


class Written:
    """One reading of the specification, written out as a file.

    The page, the drawing and the model: the same reading every terminal
    answer is made from, and what the writing holds afterwards is the line
    that says where it went.
    """

    def __init__(self, taken: Model, writing: Writing | None = None) -> None:
        """That reading, with the line about it going into that answer."""
        self.reading = taken
        self.model = taken.data
        self.writing = writing if writing is not None else Writing()

    def __repr__(self) -> str:
        """What the reading holds."""
        return f"Written({len(self.model['requirements'])} requirements)"

    def page(self, target: str, args: object) -> int:
        """The page, and what the call put around it: a comparison, the pages beside it, a browser."""
        if args.repo_url:
            self.model["repo_url"] = args.repo_url.rstrip("/")
        difference = compared(self.reading, args.diff) if args.diff else None
        named: list[str] = []
        if args.link:
            # implements: INV-SPEC-130
            named, problem = page_module().read_links(args.link)
            if problem:
                self.writing.aside(f"{problem}\n")
                return REFUSED
            # srs-end: INV-SPEC-130
        written = self._site(target, difference, named)
        self.writing.line(f"Page written: {written}")
        if args.open:
            # implements: FR-VIEW-140
            # Rendering and opening are one act for a reader, and the standard library knows which
            # command opens; as_uri, since a Windows path concatenated onto a scheme is not a URL.
            webbrowser.open(pathlib.Path(written).as_uri())
            # srs-end: FR-VIEW-140
        return 0

    # implements: FR-VIEW-070, FR-VIEW-080
    def _site(self, target: str, diff: dict | None, named: list) -> str:
        """The page itself, written where it was asked for, and nothing else touched."""
        page = page_module()
        out_dir = ensure_parent(target)
        # Only here: a revision is read as a model of its own, and a model
        # that collected baselines would read a revision to build a model.
        baselines = Baselines().snapshots()
        with Path(target).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(page.Site(self.model, out_dir, diff, baselines, named).text())
        # implements: INV-SPEC-140
        # Only the default directory ignores itself: writing a .gitignore
        # into a path the user named would be presumptuous.
        if os.path.realpath(out_dir) == os.path.realpath(DEFAULT_SITE):
            with (Path(out_dir) / ".gitignore").open("w", encoding="utf-8", newline="\n") as handle:
                handle.write("*\n")
        # srs-end: INV-SPEC-140
        return os.path.abspath(target)  # noqa: PTH100 — the path as the caller wrote it

    # srs-end: FR-VIEW-070, FR-VIEW-080

    # implements: FR-VIEW-340
    def drawing(self, target: str, args: object) -> int:
        """The drawing of the selection, or 1 and a line beside the answer where it has no links."""
        page = page_module()
        chosen = self.reading.select(args)
        if args.around:
            chosen = page.neighbourhood(self.model, chosen)
        image = page.Graph(dict(self.model, requirements=chosen)).image()
        if not image:
            self.writing.aside(f"nothing to draw: {len(chosen)} requirement(s) selected and no link among them\n")
            return 1
        ensure_parent(target)
        with Path(target).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(image)
        self.writing.line(f"Graph written: {target} ({len(chosen)} requirements)")
        return 0

    # srs-end: FR-VIEW-340

    # implements: IF-VIEW-010
    def published(self, path: str | None, revision: str | None) -> None:
        """The model as JSON — in the answer, or in the file the call named — with a comparison in it."""
        payload = dict(self.model)
        payload["requirements"] = [unlocated(entry) for entry in payload["requirements"]]
        if revision:
            payload["diff"] = unlocated_difference(compared(self.reading, revision))
        text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if path is None:
            self.writing.part(text)
            return
        ensure_parent(path)
        with Path(path).open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        # The path as the caller wrote it: resolving would answer about
        # /private/tmp for a model written to /tmp.
        self.writing.line(f"JSON written: {os.path.abspath(path)}")  # noqa: PTH100

    # srs-end: IF-VIEW-010
