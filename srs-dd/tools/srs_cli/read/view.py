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
    Revision,
    ViewError,
    by_id,
    formatted,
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
STATUSES = check.STATUSES

# implements: FR-VIEW-280
# Past this the answer stops being read, and what is dropped is stated
# rather than silently cut — the same reading the page gives its graph.
PROSE_HIT_LIMIT = 40
# srs-end: FR-VIEW-280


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


def answered(work: Callable[[Terminal], int | None]) -> Answer:
    """One reading of the specification, performed and answered for.

    The guard every reading shares: a specification that cannot be read at
    all is a refusal with the reason in it, in the one line and the code the
    tooling ends an unreadable specification on. What the reading wrote is
    the answer, and the code it returned is the answer's.
    """
    writing = Writing()
    try:
        code = work(Terminal(reading(), writing))
    except ViewError as exc:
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
    except ViewError as exc:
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


# implements: FR-VIEW-240
def citation(entry: dict) -> str:
    """The form a requirement is named in outside the specification.

    Identifier, title, file, status — assembled here and nowhere else. No
    line number: it is wrong after the next edit above it.
    """
    return "{} — {} ({}, {})".format(entry["id"], entry["title"], entry["path"], entry["status"] or "?")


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
    named = list(entry["code"]) + [p for p in entry["tests"] if p not in entry["code"]]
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
def region_note(mark: dict, total: int) -> str:
    """What a reading says of a region: its lines, and where it stopped without an `srs-end:`.

    Never among the file's numbered lines.
    """
    text = "lines {}–{}".format(mark["first"], mark["last"])  # noqa: RUF001 — the en dash joins a range
    if mark["how"] == "next":
        text += " — no srs-end: stops at the next annotation, line {}; may be incomplete".format(mark["stop"])
    elif mark["how"] == "bound":
        text += f" — no srs-end: cut at {check.REGION_BOUND} lines; may be incomplete"
    elif mark["how"] == "eof":
        text += " — no srs-end: runs to the end of the file"
    elif mark["how"] == "file":
        text = f"the whole file, {total} lines"
        if mark["last"] < total:
            text += "; the first {} shown".format(mark["last"])
    return text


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


class Terminal:
    """One reading of the specification, projected into an answer a person reads.

    The model and the writing are the state every projection repeats, so
    they are the object's; each method below is one of the readings, and
    what it produced is in the writing afterwards.
    """

    def __init__(self, taken: Model, writing: Writing | None = None) -> None:
        """That reading, written into that answer — a new one where none is given."""
        self.reading = taken
        self.model = taken.data
        self.writing = writing if writing is not None else Writing()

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
    # implements: FR-VIEW-360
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
        rows = (
            ("types", check.TYPES),
            ("statuses", STATUSES),
            ("verification", check.VERIFICATIONS),
            ("fields", check.SCALAR_FIELDS + check.LIST_FIELDS),
            ("required", check.REQUIRED_FIELDS),
            ("areas", declared.areas),
            ("modal verbs", declared.modal_verbs),
        )
        for label, words in rows:
            self.writing.line("{} {}".format(f"{label:<13}", " ".join(words)))

    # srs-end: FR-VIEW-360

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
        present, missing = Prose(self.model["requirements"]).readable()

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
        if hint:
            self.writing.line(f"{hint} is a path — `--code {hint}` answers about it")

    # srs-end: FR-VIEW-270, FR-VIEW-280, FR-VIEW-290
    # implements: FR-VIEW-320
    def line(self, entry: dict, *, statements: bool = False) -> None:
        """One requirement on one line, with what it obliges beneath it on request."""
        # Identifier, status, title, file — the four parts of a citation, in
        # the order they are read; the file is the path alone, never the line.
        self.writing.line(
            "{}  {:<12} {}  {}".format(
                "{:<14}".format(entry["id"]), entry["status"] or "?", entry["title"], entry["path"]
            )
        )
        if statements and entry["statement"]:
            # implements: FR-VIEW-350
            # The statement beneath the line, on request: what the requirement
            # obliges, so that the reader chooses by it rather than by the
            # title — and never the rationale, which is read once the choice
            # is made, in the card.
            self.writing.line(wrap(entry["statement"], indent="    "))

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
            self.writing.line("{:<15} {}".format(rid, "annotated here, not in the specification"))
        self.writing.line(
            f"the whole file answers for {len(whole)} requirement(s) — --code {path} without a line lists them"
        )

    # srs-end: FR-VIEW-300

    # srs-end: FR-VIEW-400
    # implements: FR-VIEW-370
    def where(self, entry: dict, *, source: bool = False) -> None:
        """Where the requirement is realized, and on request the region behind each place."""
        places = realized(entry)
        if not places:
            self.writing.line("{} names no file and no annotation names it".format(entry["id"]))
            return
        # The files no line speaks for come first: under --source the regions run long, and
        # which file must be opened whole is the fact not to miss.
        for rel, lineno, _keyword in places:
            if lineno is None:
                self.writing.line(f"{rel}  named in the fields, no annotation for {entry['id']}")
        for rel, lineno, keyword in places:
            if lineno is None:
                continue
            if not source:
                self.writing.line(f"{rel}:{lineno}  {keyword}")
                continue
            # implements: FR-VIEW-380
            lines = check.Annotated(ROOT / rel).lines()
            mark = mark_at(rel, lineno)
            if mark is None:
                self.writing.line(f"{rel}:{lineno}  {keyword}")
                self.writing.line()
                continue
            self.writing.line(f"{rel}:{lineno}  {keyword}  {region_note(mark, len(lines))}")
            first, last = mark["first"], mark["last"]
            width = len(str(last))
            for number in range(first, last + 1):
                self.writing.line(f"  {str(number).rjust(width)}  {lines[number - 1]}")
            self.writing.line()
            # srs-end: FR-VIEW-380

    # srs-end: FR-VIEW-370

    # srs-end: FR-VIEW-240
    # implements: FR-VIEW-010
    def card(self, entry: dict, *, rationale: bool = True) -> None:
        """One requirement: what it says, what it is tied to, and what was decided about it.

        The rationale is the one part of it a caller is allowed to decline,
        because it is two thirds of the card and is read once the requirement
        has been chosen rather than while choosing it.
        """
        known = by_id(self.model)
        self.writing.line("{} — {}".format(entry["id"], entry["title"]))
        self.writing.line(
            "  status {}   verification {}   {}".format(
                entry["status"] or "?", entry["verification"] or "?", "{}:{}".format(entry["path"], entry["line"])
            )
        )
        if entry["statement"]:
            self.writing.line()
            self.writing.line(wrap(entry["statement"]))
        # implements: FR-VIEW-430
        # Declined rather than cut away: a caller trimming it by a line count
        # cannot know where it ends, since that moves with every record, and a
        # count that falls short costs a second call for the same requirement.
        if rationale and entry["rationale"]:
            self.writing.line()
            self.writing.line(wrap(entry["rationale"]))
        # srs-end: FR-VIEW-430
        self.writing.line()
        for field in LINK_FIELDS:
            for target in entry[field]:
                other = known.get(target)
                self.writing.line(
                    "  {:<14} -> {:<14} {}".format(
                        field, target, "({})".format(other["status"]) if other else "(unknown)"
                    )
                )
        if entry["superseded_by"]:
            other = known.get(entry["superseded_by"])
            self.writing.line(
                "  {:<14} -> {:<14} {}".format(
                    "superseded_by", entry["superseded_by"], "({})".format(other["status"]) if other else "(unknown)"
                )
            )
        for field, source in self.model["incoming"].get(entry["id"], []):
            other = known.get(source)
            self.writing.line(
                "  {:<14} <- {:<14} {}".format(
                    INCOMING_LABEL.get(field, field), source, "({})".format(other["status"]) if other else "(unknown)"
                )
            )
        for field in ("code", "tests"):
            for path in entry[field]:
                self.writing.line(f"  {field:<14}    {path}")
        # implements: FR-VIEW-420
        # Last, under the links and the files: what was decided about this requirement is read
        # after what it obliges, and the citation is the line itself so it can be relayed.
        for decision in Decisions().naming(entry["id"]):
            self.writing.line("  {:<14}    {}".format("decision", citation(decision)))
        # srs-end: FR-VIEW-420

    # srs-end: FR-VIEW-010

    # implements: FR-VIEW-030
    def tree(self, rid: str, *, upwards: bool) -> bool:
        """What derives from that requirement, or what it derives from; false where nothing holds it."""
        known = by_id(self.model)

        def walk(node: str, prefix: str, seen: set) -> None:
            if upwards:
                entry = known.get(node)
                edges = parents_of(entry) if entry else []
            else:
                edges = children_of(self.model, node)
            edges.sort()
            for index, (other, field) in enumerate(edges):
                last = index == len(edges) - 1
                branch = "└── " if last else "├── "
                entry = known.get(other)
                status = entry["status"] if entry else "unknown"
                title = entry["title"] if entry else ""
                self.writing.line(
                    "{}{}{}  {:<12} {} {}".format(prefix, branch, f"{other:<14}", status, title, f"({field})")
                )
                if other in seen:
                    self.writing.line(
                        "{}{}{}".format(prefix, "    " if last else "│   ", "… already shown (link cycle)")
                    )
                    continue
                walk(other, prefix + ("    " if last else "│   "), seen | {other})

        root = known.get(rid)
        if root is None:
            return False
        self.writing.line("{}  {:<12} {}".format(rid, root["status"], root["title"]))
        walk(rid, "", {rid})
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
            self.writing.aside("no {} {}\n".format("decision" if RE_ADR_ID.match(rid) else "requirement", rid))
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
            if not self.tree(identifier, upwards=up):
                self.writing.aside(f"no requirement {identifier}\n")
                return 1
            return 0
        entry = by_id(self.model).get(identifier)
        if entry is None:
            self.writing.aside(f"no requirement {identifier}\n")
            return 1
        self.where(entry, source=source)
        return 0

    # implements: FR-VIEW-440
    def linked_to(self, entry: dict) -> list[str]:
        """The requirements this one's links name, in the order the card prints them.

        Both directions and every field, because the question the links are
        read for — what a change here reaches — does not care which end the
        link is stored at. A requirement named by two fields is one answer.
        """
        named = [target for field in LINK_FIELDS for target in entry[field]]
        if entry["superseded_by"]:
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
        known = by_id(self.model)
        printed: set[str] = set()
        unknown = 0
        for identifier in identifiers:
            entry = known.get(identifier)
            if entry is None:
                self.writing.aside(f"no requirement {identifier}\n")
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

    # implements: FR-VIEW-040
    def coverage(self) -> None:
        """Every gap the reading holds: no tests, code before approval, a draft underneath, orphan code."""
        known = by_id(self.model)
        self.counts()
        self.writing.line()

        untested = [
            e for e in self.model["requirements"] if e["status"] in ("implemented", "partial") and not e["tests"]
        ]
        self.writing.line(f"Realized without listed tests: {len(untested)}")
        for entry in untested:
            self.writing.line(
                "  {:<14} {:<12} method {}  {}".format(
                    entry["id"], entry["status"], entry["verification"] or "?", entry["title"]
                )
            )

        ahead = [e for e in self.model["requirements"] if e["status"] == "draft" and e["code"]]
        self.writing.line()
        self.writing.line(f"Draft with code — implementation ahead of approval: {len(ahead)}")
        for entry in ahead:
            self.writing.line("  {:<14} {}".format(entry["id"], entry["title"]))

        resting = []
        for entry in self.model["requirements"]:
            if entry["status"] not in ("implemented", "partial"):
                continue
            for field in ("derives_from", "depends_on", "refines"):
                for target in entry[field]:
                    other = known.get(target)
                    if other and other["status"] == "draft":
                        resting.append((entry["id"], field, target))
        self.writing.line()
        # Counted by requirement, listed by link: which field reaches which draft is what a
        # reader acts on, and counting lines inflated the number an audit starts from.
        self.writing.line(f"Realized but resting on a draft: {len({rid for rid, _, _ in resting})}")
        for rid, field, target in resting:
            self.writing.line(f"  {rid:<14} {field} {target}")

        self.writing.line()
        self.writing.line(
            "Code files no requirement references: {} of {}".format(
                len(self.model["orphan_code"]), self.model["code_total"]
            )
        )
        for path in self.model["orphan_code"]:
            self.writing.line(f"  {path}")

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
            self.writing.line("  + {:<14} {:<12} {}".format(entry["id"], entry["status"], entry["title"]))
        self.writing.line()
        self.writing.line("removed ({})".format(len(diff["removed"])))
        for entry in diff["removed"]:
            self.writing.line("  - {:<14} {:<12} {}".format(entry["id"], entry["status"], entry["title"]))
        self.writing.line()
        self.writing.line("changed ({})".format(len(diff["changed"])))
        for item in diff["changed"]:
            self.writing.line("  ~ {:<14} {}".format(item["entry"]["id"], item["entry"]["title"]))
            for field, before, after in item["fields"]:
                self.writing.line(f"      {field:<14} {formatted(before)} -> {formatted(after)}")
            for line in item["statement"]:
                self.writing.line(f"      {line}")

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
        if revision:
            payload["diff"] = compared(self.reading, revision)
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
