# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification as a model: what it holds, what a query selects, and what changed.

Read through the record shape and answered as data — the model the viewer
publishes, the difference against a revision, the baseline row — so that the
command and the page project the same reading and the baseline operation
needs no second one. Renders nothing.

A module of the engine rather than a plugin, for the reason the checker is
one: the viewer, the page and the baseline writer are all written against
this reading (ADR-0090).
"""

# file implements: FR-VIEW-080, NFR-SPEC-010, CON-SPEC-030

from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
from datetime import date as calendar
from pathlib import Path
from typing import TYPE_CHECKING

from srs_cli.read import check, parse

if TYPE_CHECKING:  # pragma: no cover
    import argparse

ROOT = check.ROOT
SPECS = check.SPECS

# How an incoming link reads from the target's side.
# implements: FR-VIEW-390
INCOMING_LABEL = {
    "derives_from": "derived by",
    "refines": "refined by",
    "depends_on": "required by",
    "conflicts_with": "conflicted by",
    "superseded_by": "supersedes",
}
# srs-end: FR-VIEW-390

# implements: FR-VIEW-270
# What a text search skips beyond what the page skips: the framework's own standard,
# the three that record rather than state, and the open issues.
PROSE_EXCLUDED = ("README.md", "90-traceability.md", "91-open-issues.md", "92-baselines.md")
# srs-end: FR-VIEW-270

# implements: FR-VIEW-280
# What the map names as prose, used only to say which a project lacks; the search
# itself takes whatever is there.
PROSE_EXPECTED = tuple(check.PROSE.values())
# srs-end: FR-VIEW-280

RE_ADR_ID = re.compile(r"^ADR-\d{4}$")
RE_LOGGED_VERSION = re.compile(r"^\|\s*(\d+(?:\.\d+)+)\s*\|", re.MULTILINE)
# The three numbers a version is read as.
VERSION_PARTS = 3


class ViewError(Exception):
    """Something the user can fix; reported plainly with exit code 2."""


# implements: CON-SPEC-030, FR-VIEW-080
# The one way out of this reading to git, and every call of it reads: a
# second runner anywhere here is the moment a reading command starts
# writing history, and one object is where that stays visible. Nothing is
# captured but what git printed, and a failure is the caller's to read —
# half of them have an answer for it.
class Git:
    """Git, as a reading of the specification asks it: one repository, and answers as bytes."""

    def __init__(self, cwd: Path | str | None = None) -> None:
        """Run in that working tree, or in the project this reading is about."""
        self.cwd = Path(cwd) if cwd is not None else ROOT

    def __repr__(self) -> str:
        """The tree being read, so a failure in a lab says which."""
        return f"Git({self.cwd})"

    def run(self, *args: str) -> bytes:
        """One git command, its output held rather than printed.

        `CalledProcessError` and `OSError` travel: a reading that has
        something to say about a failed call catches it, and one that has
        not would be hiding it.
        """
        return subprocess.check_output(  # noqa: S603 — git, by name, with no shell
            ["git", *args],  # noqa: S607 — found on the path, as every tool here finds it
            cwd=self.cwd,
            stderr=subprocess.PIPE,
        )

    def text(self, *args: str) -> str:
        """What one git command printed, as text with its edges trimmed."""
        return self.run(*args).decode("utf-8", "replace").strip()

    def top(self) -> str:
        """The root of the work tree this reading is inside, or a refusal naming why not."""
        try:
            return self.text("rev-parse", "--show-toplevel")
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ViewError("git is unavailable or this is not a git repository — --diff needs both") from exc

    def prefix(self, top: str) -> str:
        """Where the project sits under that work tree, as a pathspec prefix.

        Resolved on both sides: git reports the physical path, the project
        keeps the symbolic links that led here, and a prefix that does not
        match would walk out of the repository. Git runs at the top of the
        repository, because a pathspec resolved against a nested project
        would report every requirement as new.
        """
        try:
            inside = ROOT.resolve().relative_to(Path(top).resolve()).as_posix()
        except ValueError:
            return ""
        return "" if inside == "." else inside + "/"


# srs-end: CON-SPEC-030, FR-VIEW-080


def repo_relative(path: Path | str) -> str | None:
    """A path as the specification would write it, or nothing where it points outside the repository.

    Both ends are resolved, because the project may have been reached
    through a symbolic link and a prefix that does not match would read as
    outside.
    """
    try:
        return Path(path).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return None


def formatted(value: object) -> str:
    """One field's value as a person reads it: a list in brackets, nothing as a dash."""
    if isinstance(value, list):
        return "[{}]".format(", ".join(value)) if value else "[]"
    return str(value) if value else "—"


def by_id(data: dict) -> dict[str, dict]:
    """The requirements of a published model by identifier.

    Over the data rather than over a `Model`, because the data is the form
    this module publishes, and a reader handed the model as JSON — the
    page, and both layers — works from that.
    """
    return {entry["id"]: entry for entry in data["requirements"]}


# implements: FR-VIEW-260, FR-VIEW-270, FR-VIEW-280
# The files of `specs/` that state no requirement: which a reader is
# offered, which a search reaches, and which the map names and the project
# does not have. One object over the files a parse did not claim, because
# all three readings are that one set seen from three sides.
class Prose:
    """The documents beside the requirements: what they are, and what a search reads of them."""

    def __init__(self, entries: list[dict]) -> None:
        """The documents of a specification whose requirements are those."""
        self.carrying = {entry["path"] for entry in entries}

    def __repr__(self) -> str:
        """How many files carried requirements, which is what the rest is computed against."""
        return f"Prose({len(self.carrying)} files carrying requirements)"

    def documents(self) -> list[str]:
        """Every file in specs/ that carries no requirements.

        The standard, the glossary, the introduction, the overview, the
        verification notes, the generated reports, the decisions — derived
        from what the parse produced rather than listed by hand, since the
        list kept here fell behind the checker's. The archive is out.
        """
        found = []
        for current in sorted(SPECS.rglob("*.md")):
            relative = current.relative_to(SPECS)
            if "archive" in relative.parts[:-1]:
                continue
            rel = current.relative_to(ROOT).as_posix()
            if rel not in self.carrying:
                found.append(rel)
        # The decisions after the documents, not mixed in by name: a run of them between the
        # constitution and the glossary is a sidebar nobody finishes.
        found.sort(key=lambda path: ("/adr/" in path, path))
        return found

    def readable(self) -> tuple[list[str], list[str]]:
        """What a text search reads, and what the map names and the project does not have.

        Filtered from the documents the page offers rather than walked
        again. The page and the search differ deliberately: a link costs
        nothing when it is the wrong document, and a line out of its
        document is what misleads.
        """
        # Whole paths, not names: an index of decisions is commonly `adr/README.md`, and
        # dropping it by basename would drop it in silence.
        excluded = {repo_relative(SPECS / name) for name in PROSE_EXCLUDED}
        present = [path for path in self.documents() if path not in excluded]
        missing = [name for name in PROSE_EXPECTED if not (SPECS / name).exists()]
        return present, missing

    # implements: FR-VIEW-280
    def never(self) -> list[str]:
        """The documents of `specs/` a search never reads, of those the project has.

        What `readable` filters out, read from the same declaration rather
        than from a second list, and narrowed to what is there: a document
        the project does not keep is already said to be absent, and saying it
        is never read as well would be two sentences about one silence.
        """
        excluded = [repo_relative(SPECS / name) for name in PROSE_EXCLUDED]
        # The archive as the directory rather than file by file: what a search
        # leaves out there is everything under it, however much a project has
        # settled over the years, and the reading that drops it drops it by
        # that directory.
        # Only where it holds a document: a project that has settled nothing
        # keeps the directory and nothing in it, and naming it there would
        # say something was left out when nothing was — which is why a
        # document the project does not have is not named either.
        archive = check.Project(ROOT).archive
        if any(archive.glob("*.md")):
            excluded.append(f"{repo_relative(archive)}/")
        return [path for path in excluded if (ROOT / path.rstrip("/")).exists()]

    # srs-end: FR-VIEW-280

    @staticmethod
    def grep(needle: str, paths: list[str]) -> list[tuple[str, int, str]]:
        """Every line of those files holding the text, as (path, line, text).

        By the line, since markdown written by hand breaks where the meaning
        breaks. Tolerant of an odd byte.
        """
        wanted = needle.lower()
        hits = []
        for path in paths:
            try:
                handle = (ROOT / path).open(encoding="utf-8", errors="replace")
            except OSError:
                continue
            with handle:
                hits.extend(
                    (path, lineno, line.strip()) for lineno, line in enumerate(handle, 1) if wanted in line.lower()
                )
        return hits


# srs-end: FR-VIEW-260, FR-VIEW-270, FR-VIEW-280


# implements: FR-VIEW-500
# The questions a project has not settled, read into the form the model
# publishes a requirement in, so that the reading which prints a record
# prints one of these without learning a second shape. Here rather than in
# the model itself because the document is one no requirement is read out
# of: it is opened when a question is asked for and not when the
# specification is read (ADR-0106).
class Questions:
    """The questions a project wrote down, by identifier, in the form a record is published in."""

    def __init__(self, configuration: check.Configuration | None = None) -> None:
        """Read the questions in the words that configuration declares."""
        self.configuration = configuration if configuration is not None else check.Configuration.declared()
        self.project = check.HERE

    def __repr__(self) -> str:
        """The document the questions are read from."""
        return f"Questions({self.project.questions})"

    def index(self) -> dict[str, dict]:
        """Every question as {id: entry}, the archived ones among them.

        A question moved out of the way keeps its number and keeps resolving,
        which is what the archive is for; nothing else reads that directory,
        and this reads it for records of one kind alone.
        """
        found: dict[str, dict] = {}
        for document in self._documents():
            rel = repo_relative(document)
            try:
                text = document.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for entry in parse.parse_entries(text, rel or str(document), [], check.RE_QUESTION_HEADING):
                found[entry.id] = self._published(entry, rel)
        return found

    def _documents(self) -> list[Path]:
        """The document of open questions, and whatever the archive holds."""
        held = [self.project.questions] if self.project.questions.is_file() else []
        archive = self.project.archive
        return held + (sorted(archive.rglob("*.md")) if archive.is_dir() else [])

    def _published(self, entry: parse.Entry, rel: str | None) -> dict:
        """One question in the form a record is published in: what it asks, and what it needs decided."""
        asked, decided = self._split(entry.body)
        return {
            "id": entry.id,
            "title": entry.title,
            "path": rel,
            "line": entry.line,
            "status": str(entry.fields.get("status") or "?"),
            "created": str(entry.fields.get("created") or ""),
            "statement": asked,
            "decision": decided,
            "about": self._listed(entry.fields.get("about")),
            "settled_by": self._listed(entry.fields.get("settled_by")),
        }

    @staticmethod
    def _listed(value: object) -> list[str]:
        """A link field of a question as a list, whichever way the block spelled it."""
        if isinstance(value, list):
            return [item for item in value if item]
        return [value] if isinstance(value, str) and value else []

    def _split(self, body: list[str]) -> tuple[str, str]:
        """What is being asked, and the paragraph saying what has to be decided.

        The marker is the project's own word, as a rationale's is, so a
        question written in another language splits here as well as this one.
        A question whose author wrote no such paragraph is all statement,
        which is what the field reading `N/A` says.
        """
        for index, line in enumerate(body):
            if self.configuration.decision.match(line):
                return "\n".join(body[:index]).strip(), "\n".join(body[index:]).strip()
        return "\n".join(body).strip(), ""


# srs-end: FR-VIEW-500


# implements: FR-VIEW-330, FR-VIEW-420, IF-SPEC-030
# The decisions beside the specification, read from the head their own file
# carries so one can be cited by its identifier as a requirement is. One
# object, because the index and the question "which of them name this
# requirement" are the same reading: the link is written at the decision's
# end alone, and this is where the data for it is.
class Decisions:
    """The decisions a project recorded, by identifier, and which of them name a requirement."""

    def __init__(self, configuration: check.Configuration | None = None) -> None:
        """Read the decisions in the words that configuration declares."""
        self.configuration = configuration if configuration is not None else check.Configuration.declared()
        self.directory = check.HERE.decisions

    def __repr__(self) -> str:
        """The directory the decisions are read from."""
        return f"Decisions({self.directory})"

    def index(self) -> dict[str, dict]:
        """Every decision as {id: entry} — id, title, path, status, requirements.

        Read from the heading and not the file name, since a plan cites the
        number in the heading. A file without that heading is no decision
        here, and the head's shape is the record shape's, as every record's
        is; the requirements are the identifiers of its field, which is the
        one end this link is stored at.
        """
        found: dict[str, dict] = {}
        if not self.directory.is_dir():
            return found
        for record in sorted(self.directory.glob("*.md")):
            head = self._head(record)
            if head is None:
                continue
            found[head["id"]] = {
                "id": head["id"],
                "title": head["title"],
                "path": repo_relative(record),
                "status": head["status"] or "?",
                "requirements": self.configuration.in_text.findall(head["related"] or ""),
            }
        return found

    def naming(self, rid: str, index: dict[str, dict] | None = None) -> list[dict]:
        """The decisions whose field names this requirement, ordered by identifier.

        Computed, because the link is written in the decision and nowhere
        else.
        """
        held = self.index() if index is None else index
        return [entry for entry in sorted(held.values(), key=lambda entry: entry["id"]) if rid in entry["requirements"]]

    @staticmethod
    def _head(record: Path) -> dict | None:
        """The head of one decision, or nothing where the file is not one or cannot be read."""
        try:
            with record.open(encoding="utf-8") as handle:
                lines = handle.read().splitlines()
        except (OSError, UnicodeDecodeError):
            return None
        return parse.decision_head(lines)


# srs-end: FR-VIEW-330, FR-VIEW-420, IF-SPEC-030


# implements: IF-VIEW-010, FR-VIEW-040, FR-VIEW-210, FR-VIEW-310, INV-SPEC-090
# One reading of the specification as data, which is the form this module
# publishes: every requirement with its fields, the links computed
# backwards, what outlived a cancellation, what no requirement names, and
# the decisions. The questions a caller asks of that reading are methods
# here, because the reading is the state every one of them was passed.
class Model:
    """The specification as data: the reading the viewer publishes, and what is asked of it."""

    entries: list[dict]

    def __init__(
        self, requirements: list[check.Requirement], problems: list[str], *, with_code_scan: bool = True
    ) -> None:
        """Project those requirements into the one structure every reader of this consumes."""
        self.problems = problems
        self.entries = [self._entry(req) for req in requirements]
        # implements: INV-SPEC-090
        self.entries.sort(key=lambda entry: (parse.id_key(entry["id"]), entry["path"], entry["line"]))
        # srs-end: INV-SPEC-090
        self._duplicates()
        self.data = self._published(with_code_scan=with_code_scan)

    def __repr__(self) -> str:
        """How many requirements the reading holds."""
        return f"Model({len(self.entries)} requirements)"

    # implements: IF-VIEW-010
    @classmethod
    def published(cls) -> tuple[dict | None, str | None]:
        """The model as it stands, or nothing with the reason it could not be read.

        What a reader that must not die on the specification reads it
        through: an optional layer answers for its own records whatever
        state `specs/` is in, so a specification that cannot be read at all
        is a sentence it reports rather than an exception it raises.
        """
        try:
            return cls.current().data, None
        except (check.ConfigurationError, ViewError, OSError, ValueError) as exc:
            return None, str(exc)

    # srs-end: IF-VIEW-010

    @classmethod
    def current(cls) -> Model:
        """The specification as it stands in the working tree."""
        problems: list[str] = []
        requirements: list[check.Requirement] = []
        specification = check.Specification()
        for full, rel in specification.files():
            # An unreadable file is one more problem to report, not a reason to refuse the other
            # four hundred requirements.
            try:
                requirements.extend(specification.parse_file(full, rel, problems))
            except (OSError, UnicodeDecodeError) as exc:  # noqa: PERF203 — one file, not the reading
                problems.append(f"{rel} — cannot read: {exc}")
        return cls(requirements, problems)

    def index(self) -> dict[str, dict]:
        """The requirements of this reading by identifier."""
        return by_id(self.data)

    # implements: FR-VIEW-220
    def select(self, args: argparse.Namespace) -> list[dict]:
        """What a call's filters select from this reading.

        Over the metadata a requirement carries and over the words it is
        written in; the one place that decides what a filter means.
        """
        entries = self.entries
        if args.status:
            entries = [entry for entry in entries if entry["status"] == args.status]
        if args.area:
            entries = [entry for entry in entries if entry["area"] == args.area.upper()]
        if args.type:
            entries = [entry for entry in entries if entry["type"] == args.type.upper()]
        if args.verification:
            entries = [entry for entry in entries if entry["verification"] == args.verification.upper()]
        if args.grep:
            needle = args.grep.lower()
            entries = [entry for entry in entries if self._holds(entry, needle)]
        if args.code:
            wanted = self.requirements_for_path(args.code)
            entries = [entry for entry in entries if entry["id"] in wanted]
        return entries

    # srs-end: FR-VIEW-220

    @staticmethod
    def _holds(entry: dict, needle: str) -> bool:
        """Whether a requirement is written in those words anywhere a search reads."""
        return any(needle in entry[field].lower() for field in ("id", "title", "statement", "rationale"))

    # implements: FR-VIEW-020
    def requirements_for_path(self, path: str) -> set[str]:
        """Which requirements describe a file: the `code`/`tests` fields plus any annotation it carries.

        A directory prefix matches everything under it.
        """
        wanted = Carried(path).wanted
        found = {
            entry["id"]
            for entry in self.entries
            for listed in entry["code"] + entry["tests"]
            if Carried.matches(listed, wanted)
        }
        full = ROOT / wanted
        if full.is_file():
            # The annotation grammar is the checker's, read through its object: which lines are
            # exempt must be one answer, not two that agree today.
            found.update(rid for _line, _keyword, rid in check.Annotated(full).annotations())
        return found

    # srs-end: FR-VIEW-020

    def _published(self, *, with_code_scan: bool) -> dict:
        """The whole reading as the one structure every reader consumes."""
        # implements: FR-VIEW-040
        # A cancelled requirement's `code` records what it pointed at, not a claim now — the
        # checker's reading, so one file is not described two ways in one run.
        covered: set[str] = set()
        for entry in self.entries:
            if entry["status"] in check.CANCELLED:
                continue
            covered.update(entry["code"])
        all_code = check.Sources(check.Configuration.declared()).code_paths() if with_code_scan else set()
        # srs-end: FR-VIEW-040
        return {
            "outlived": self._outlived(with_code_scan=with_code_scan),
            "checker_version": check.__version__,
            "repo_url": self._repo_url(),
            "areas": list(check.Configuration.declared().areas),
            "types": list(check.TYPES),
            "statuses": list(check.STATUSES),
            "requirements": self.entries,
            "incoming": self._incoming(),
            "orphan_code": sorted(all_code - covered),
            "code_total": len(all_code),
            "documents": Prose(self.entries).documents(),
            # implements: IF-VIEW-020
            # The one index of decisions, published rather than recomputed: the page and the
            # architecture checker both read the model and neither reads specs/adr/ itself.
            "decisions": Decisions().index(),
            # srs-end: IF-VIEW-020
            "problems": self.problems,
        }

    @staticmethod
    def _entry(req: check.Requirement) -> dict:
        """One requirement as the published model holds it."""
        parts = req.id.split("-")
        named = len(parts) >= check.ID_SEGMENTS
        entry = {
            "id": req.id,
            "type": parts[0] if named else "",
            "area": parts[1] if named else "",
            "title": req.title,
            "path": req.path.replace("\\", "/"),
            "line": req.line,
            "status": _scalar(req.meta.get("status")),
            "verification": _scalar(req.meta.get("verification")),
            "statement": req.statement,
            "rationale": req.rationale,
            "superseded_by": _scalar(req.meta.get("superseded_by")),
        }
        for field in check.LIST_FIELDS:
            entry[field] = _listed(req.meta.get(field))
        # Every field of the block, not only the known ones: the format permits a key it
        # declares neither required nor optional, and the rest pass through as written.
        for key, value in sorted(req.meta.items()):
            if key not in entry:
                entry[key] = value
        return entry

    def _duplicates(self) -> None:
        """Say which identifier is written twice, which the checker reports as an error."""
        seen: dict[str, int] = {}
        for entry in self.entries:
            seen[entry["id"]] = seen.get(entry["id"], 0) + 1
        for rid in sorted((rid for rid, count in seen.items() if count > 1), key=parse.id_key):
            self.problems.append(f"duplicate identifier {rid} — the checker treats this as an error")

    def _incoming(self) -> dict[str, list[list[str]]]:
        """Every link read from the other end, which the records store in one direction only."""
        incoming: dict[str, list[list[str]]] = {}
        for entry in self.entries:
            for field in check.LINK_FIELDS:
                for target in entry[field]:
                    incoming.setdefault(target, []).append([field, entry["id"]])
            if entry["superseded_by"]:
                incoming.setdefault(entry["superseded_by"], []).append(["superseded_by", entry["id"]])
        for refs in incoming.values():
            refs.sort(key=lambda pair: (pair[1], pair[0]))
        return incoming

    # implements: FR-VIEW-210
    def _outlived(self, *, with_code_scan: bool) -> dict:
        """What still points at a cancelled requirement, in the three places the checker reports one at a time.

        So whoever decides a withdrawal sees all of it. The first kind is
        fields and statuses, so it is computed for a past revision too.
        """
        dead = {entry["id"]: entry for entry in self.entries if entry["status"] in check.CANCELLED}
        if not dead:
            # Nothing cancelled, nothing outliving it, and the walk below would read every source
            # file to prove it — on the way to every terminal query.
            return {"links": [], "files": [], "annotations": []}
        live = [entry for entry in self.entries if entry["status"] not in check.CANCELLED]
        links = [
            {"id": entry["id"], "title": entry["title"], "field": field, "target": target}
            for entry in live
            for field in check.LINK_FIELDS
            for target in entry[field]
            if target in dead
        ]
        links.sort(key=lambda item: (item["id"], item["field"], item["target"]))
        files, annotations = self._left_behind(live, dead) if with_code_scan else ([], [])
        return {"links": links, "files": files, "annotations": annotations}

    @staticmethod
    def _left_behind(live: list[dict], dead: dict[str, dict]) -> tuple[list[str], list[dict]]:
        """The files and the annotations a cancelled requirement left: what nothing live claims."""
        claimed: set[str] = set()
        for entry in live:
            claimed.update(entry["code"])
            claimed.update(entry["tests"])
        left: set[str] = set()
        for entry in dead.values():
            left.update(entry["code"])
            left.update(entry["tests"])
        files = [rel for rel in sorted(left - claimed) if (ROOT / rel).exists()]
        annotations = [
            {"path": rel, "target": rid}
            for rel in sorted(check.Sources(check.Configuration.declared()).paths())
            for _line, _keyword, rid in check.Annotated(ROOT / rel).annotations()
            if rid in dead
        ]
        return files, annotations

    # srs-end: FR-VIEW-210

    # implements: FR-VIEW-310
    @staticmethod
    def _repo_url() -> str:
        """The blob-URL prefix for links to code, copied out of a browser so no per-host URL shape is guessed.

        A viewer-only key the checker never sees.
        """
        try:
            with check.CONFIG.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            return ""
        value = data.get("repo_url", "") if isinstance(data, dict) else ""
        return value.rstrip("/") if isinstance(value, str) else ""

    # srs-end: FR-VIEW-310


# srs-end: IF-VIEW-010, FR-VIEW-040, FR-VIEW-210, FR-VIEW-310, INV-SPEC-090


def _listed(value: object) -> list[str]:
    """A list field as a list of words.

    Metadata shapes are validated by the checker, not here: a field that
    should be a list but is not simply reads as empty.
    """
    return [str(item) for item in value] if isinstance(value, list) else []


def _scalar(value: object) -> str:
    """A single-valued field as one word, whatever shape the block wrote it in."""
    if isinstance(value, list):
        return str(value[0]) if value else ""
    return str(value) if value else ""


# implements: FR-VIEW-020, FR-VIEW-300
# The specification read from the other end: one path as the records would
# write it, and the obligations of the narrowest annotated region holding a
# line. Separate from the model because it reads the files themselves — the
# annotations in the code are its source, and the model never holds them.
class Carried:
    """One file, as the specification names it: the path it is written as, and what a line carries."""

    def __init__(self, path: str) -> None:
        """The file a caller named, from the repository root or from wherever the command was run."""
        self.given = path
        self.wanted = self._as_written(path)

    def __repr__(self) -> str:
        """The path as the records would write it."""
        return f"Carried({self.wanted})"

    @staticmethod
    def _as_written(path: str) -> str:
        """That path as a `code` field spells it: relative to the root, with no leading dot.

        Spec fields are relative to the repository root; a path typed from
        somewhere else in the tree is translated rather than missed.
        """
        wanted = path.replace("\\", "/").strip()
        while wanted.startswith("./"):
            wanted = wanted[2:]
        wanted = wanted.rstrip("/")
        if not (ROOT / wanted).exists() and Path(path).exists():
            wanted = repo_relative(path) or wanted
        return wanted

    @staticmethod
    def matches(listed: str, wanted: str) -> bool:
        """Whether a path a requirement lists is that path, or a directory holding it."""
        return listed == wanted or listed.startswith(wanted + "/")

    # implements: FR-VIEW-300
    @staticmethod
    def split(spec: str) -> tuple[str, int | None]:
        r"""`path:line` into (path, line), or (spec, None) when it is not one.

        A colon is not enough: only a numeric tail behind a head that exists
        as a file reads as a line, so `C:\\src` and a path with a colon keep
        their shape.
        """
        head, sep, tail = spec.rpartition(":")
        if not sep or not tail.isdigit() or not head:
            return spec, None
        if Path(spec).exists() or (ROOT / spec).exists():
            return spec, None
        if (ROOT / head).is_file() or Path(head).is_file():
            return head, int(tail)
        return spec, None

    def at(self, line: int) -> tuple[set[str], dict | None]:
        """The requirements of the narrowest region holding that line, with that region's mark.

        Or, failing any, those the file carries as a whole, with no mark —
        and nothing from the `code`/`tests` fields, which have no lines to
        be asked about. The regions are the checker's own, the ones `--where
        --source` prints, so a line and the source shown for it never
        disagree. The narrowest, because what is nested belongs to what
        encloses it and a line inside both is what the inner one marks.
        """
        marks, _unmatched = check.Annotated(ROOT / self.wanted).regions()
        holding = [mark for mark in marks if mark["kind"] != "file" and mark["first"] <= line <= mark["last"]]
        if holding:
            mark = min(holding, key=lambda mark: (mark["last"] - mark["first"], -mark["first"]))
            return set(mark["ids"]), mark
        whole: set[str] = set()
        for mark in marks:
            if mark["kind"] == "file":
                whole.update(mark["ids"])
        return whole, None

    # srs-end: FR-VIEW-300

    def lines(self) -> int:
        """How many lines the file has, which is what a line number is bounded by."""
        return len(check.Annotated(ROOT / self.wanted).lines())


# srs-end: FR-VIEW-020, FR-VIEW-300


# Every field and the title, except `created`: written once, so never a difference.
DIFF_FIELDS = (
    "status",
    "verification",
    "title",
    "superseded_by",
    "code",
    "tests",
    "exempt",
    *check.LINK_FIELDS,
)

BASELINE_LOG = "92-baselines.md"


# implements: FR-VIEW-050
class Revision:
    """The specification as it stood at one revision of the repository."""

    def __init__(self, rev: str) -> None:
        """The revision git knows by that name."""
        self.rev = rev
        self.git = Git()

    def __repr__(self) -> str:
        """The revision being read."""
        return f"Revision({self.rev})"

    def model(self) -> Model:
        """That revision's specification, read through the same parser as the working tree's.

        Paths come from git, relative to the git root, which is not
        necessarily the root of the project being read.
        """
        top = self.git.top()
        git = Git(top)
        prefix = self.git.prefix(top)
        problems: list[str] = []
        requirements: list[check.Requirement] = []
        specification = check.Specification()
        for git_path in self._listing(git, prefix):
            rel = git_path[len(prefix) :] if prefix else git_path
            blob = git.run("show", f"{self.rev}:{git_path}")
            requirements.extend(specification.parse_text(blob.decode("utf-8", "replace"), rel, problems))
        return Model(requirements, problems, with_code_scan=False)

    def _listing(self, git: Git, prefix: str) -> list[str]:
        """The specification files that revision held, in a fixed order.

        `-z`, because a path outside ASCII comes back C-quoted otherwise.
        """
        try:
            listing = git.text("ls-tree", "-r", "-z", "--name-only", self.rev, "--", prefix + "specs")
        except subprocess.CalledProcessError as exc:
            detail = exc.stderr.decode("utf-8", "replace").strip()
            raise ViewError(f"cannot read revision {self.rev}: {detail}") from exc
        found = []
        for git_path in sorted(filter(None, listing.split("\0"))):
            parts = git_path.split("/")
            if not parts[-1].endswith(".md") or parts[-1] in check.SKIP_FILES:
                continue
            if any(part in check.SKIP_DIRS for part in parts):
                continue
            found.append(git_path)
        return found


# srs-end: FR-VIEW-050


# implements: FR-VIEW-050
# What differs between two readings, and what counts as a difference: the
# fields, and a statement compared by its words rather than by where its
# lines end. One decision, used by the command, the page and the baseline
# row.
class Difference:
    """Two readings of the specification, and what moved between them."""

    def __init__(self, old: Model, new: Model) -> None:
        """The older reading against the newer one."""
        self.old = old.index()
        self.new = new.index()

    def __repr__(self) -> str:
        """How much is on each side."""
        return f"Difference({len(self.old)} against {len(self.new)})"

    def data(self) -> dict:
        """What was added, removed and changed — the working tree against a revision, not HEAD."""
        added = [self.new[rid] for rid in sorted(set(self.new) - set(self.old), key=parse.id_key)]
        removed = [self.old[rid] for rid in sorted(set(self.old) - set(self.new), key=parse.id_key)]
        changed = []
        for rid in sorted(set(self.old) & set(self.new), key=parse.id_key):
            moved = self._moved(rid)
            if moved is not None:
                changed.append(moved)
        return {"rev": None, "added": added, "removed": removed, "changed": changed}

    def _moved(self, rid: str) -> dict | None:
        """What changed about one requirement, or nothing where it stands as it was."""
        old, new = self.old[rid], self.new[rid]
        fields = [(field, old[field], new[field]) for field in DIFF_FIELDS if old[field] != new[field]]
        statement: list[str] = []
        if self.words(old["statement"]) != self.words(new["statement"]):
            statement = list(
                difflib.unified_diff(old["statement"].split("\n"), new["statement"].split("\n"), lineterm="", n=1)
            )[2:]
        if not fields and not statement:
            return None
        return {"entry": new, "fields": fields, "statement": statement}

    @staticmethod
    def words(text: str) -> str:
        """A statement as its words, so where its lines end is not a difference.

        A break inside a paragraph renders as a space, and comparing raw
        text reported every reflowed statement as changed.
        """
        return " ".join((text or "").split())

    @staticmethod
    def fingerprint(text: str) -> str:
        """Enough of a statement to notice it was reworded.

        Not enough to carry the whole specification into the page once per
        baseline. A label, not a signature: nothing is authenticated by it.
        """
        words = " ".join(text.split()).encode("utf-8")
        return hashlib.sha1(words).hexdigest()[:12]  # noqa: S324 — a label, not a signature


# srs-end: FR-VIEW-050


# implements: FR-VIEW-100, FR-VIEW-120, INV-SPEC-040
# The baselines a project's log records, what each of them froze, and the
# row that freezes the next: the log defines a baseline and a `spec/v*` tag
# is a bookmark somebody may not have made, so every question here is asked
# of the log first and of git second.
class Baselines:
    """The baseline log of a project, the revisions it names, and the row that adds to it."""

    def __init__(self) -> None:
        """The log where this project keeps it."""
        self.git = Git()
        self.path = SPECS / BASELINE_LOG

    def __repr__(self) -> str:
        """The log, which every answer here is read out of."""
        return f"Baselines({self.path})"

    # implements: INV-SPEC-040
    def logged(self) -> list[str]:
        """The versions the log records, oldest first."""
        try:
            with self.path.open(encoding="utf-8") as handle:
                return self.versions_in(handle.read())
        except OSError:
            return []

    # srs-end: INV-SPEC-040

    @staticmethod
    def version_key(version: str) -> tuple[int, ...]:
        """One version as the three numbers it is ordered by."""
        parts = version.split(".")
        return tuple(int(part) if part.isdigit() else 0 for part in parts[:VERSION_PARTS])

    @classmethod
    def versions_in(cls, text: str) -> list[str]:
        """The versions a baseline log names, oldest first.

        A row typed by hand is as valid as one the tooling wrote.
        """
        seen: list[str] = []
        for version in RE_LOGGED_VERSION.findall(text):
            if version not in seen:
                seen.append(version)
        return sorted(seen, key=cls.version_key)

    def tagged(self, version: str) -> bool:
        """Whether a `spec/v*` tag bookmarks that version."""
        try:
            return bool(self.git.text("tag", "-l", f"spec/v{version}"))
        except (OSError, subprocess.CalledProcessError, ViewError):
            return False

    def revision(self, version: str) -> str | None:
        """The revision a baseline froze: its tag where one was made, else the commit that added its row.

        Both halves are needed — rows have been written a release late, and
        a project that never tags still has baselines.
        """
        if self.tagged(version):
            return f"spec/v{version}"
        try:
            top = self.git.top()
            git = Git(top)
            path = self.git.prefix(top) + "specs/" + BASELINE_LOG
            for revision in self._candidates(git, path, version):
                if self._introduces(git, revision, path, version):
                    return revision
        except (OSError, subprocess.CalledProcessError, ViewError):
            return None
        return None

    @staticmethod
    def _candidates(git: Git, path: str, version: str) -> list[str]:
        """The revisions that may have added that version's row, oldest first.

        One call finds a row written the way the tooling writes it; a miss
        falls back to the file's history rather than declaring the baseline
        lost.
        """
        found = git.text("log", "--reverse", "--format=%H", "-S", f"| {version} |", "--", path).split()
        if found:
            return found
        for revision in git.text("log", "--reverse", "--format=%H", "--", path).split():
            blob = git.run("show", f"{revision}:{path}")
            if version in Baselines.versions_in(blob.decode("utf-8", "replace")):
                return [revision]
        return []

    @staticmethod
    def _introduces(git: Git, revision: str, path: str, version: str) -> bool:
        """Whether this commit is where that version's row appeared.

        Containing it proves nothing, since a shallow checkout's oldest
        commit contains every row there has ever been.
        """
        try:
            parent = git.text("rev-parse", "-q", "--verify", f"{revision}^")
        except (OSError, subprocess.CalledProcessError):
            return Baselines._newest_of(git, revision, path, version)
        try:
            blob = git.run("show", f"{parent}:{path}")
        except (OSError, subprocess.CalledProcessError):
            return True  # the log did not exist yet
        return version not in Baselines.versions_in(blob.decode("utf-8", "replace"))

    @staticmethod
    def _newest_of(git: Git, revision: str, path: str, version: str) -> bool:
        """Whether that version is the newest the log held at a commit with no parent.

        No parent is a root commit, or a shallow boundary where the honest
        answer is that this cannot be known. A parentless commit brought its
        whole log in at once, so only the newest version it names describes
        the tree it left behind.
        """
        try:
            if git.text("rev-parse", "--is-shallow-repository") != "false":
                return False
            blob = git.run("show", f"{revision}:{path}")
        except (OSError, subprocess.CalledProcessError):
            return False
        present = Baselines.versions_in(blob.decode("utf-8", "replace"))
        return bool(present) and version == present[-1]

    # implements: FR-VIEW-100
    def snapshots(self) -> list[dict]:
        """A snapshot per baseline, oldest first, as what each one changed.

        A snapshot per baseline is what lets the page compare any pair
        without a clone; the first in full and every later one as its
        change, because a snapshot each would cost the whole specification
        per baseline and the page is meant to be carried around.
        """
        snapshots = []
        for version in self.logged():
            revision = self.revision(version)
            if not revision:
                continue
            try:
                model = Revision(revision).model()
            except ViewError:
                continue
            requirements = {
                entry["id"]: {
                    **{field: entry[field] for field in DIFF_FIELDS},
                    "statement": Difference.fingerprint(entry["statement"]),
                }
                for entry in model.entries
            }
            snapshots.append({"tag": f"spec/v{version}", "version": version, "requirements": requirements})
        return self.as_deltas(snapshots)

    # srs-end: FR-VIEW-100

    @staticmethod
    def as_deltas(snapshots: list[dict]) -> list[dict]:
        """The first baseline in full, every later one as what it put and what it dropped."""
        out = []
        for index, snap in enumerate(snapshots):
            entry = {"tag": snap["tag"], "version": snap["version"]}
            if index == 0:
                entry["full"] = snap["requirements"]
            else:
                before = snapshots[index - 1]["requirements"]
                now = snap["requirements"]
                entry["put"] = {rid: fields for rid, fields in now.items() if before.get(rid) != fields}
                entry["drop"] = sorted((rid for rid in before if rid not in now), key=parse.id_key)
            out.append(entry)
        return out

    # implements: FR-VIEW-120
    def row(self, version: str, date: str | None = None) -> str:
        """The row for `92-baselines.md`, ready to paste.

        Normally the working tree against the newest baseline, since the row
        is written before its tag exists. Where the tag is already there,
        the row is computed from that revision and dated from its commit, so
        a row written late says what it would have said on time.
        """
        model, date = self._frozen(version, date)
        counts: dict[str, int] = {}
        for entry in model.entries:
            counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        total = len(model.entries)
        shape = ", ".join(f"{counts[status]} `{status}`" for status in check.STATUSES if counts.get(status))
        named = "requirement" if total == 1 else "requirements"
        written = date or calendar.today().isoformat()  # noqa: DTZ011 — the local day of whoever runs it
        return (
            f"| {version} | {written} | `spec/v{version}` | {self._changed(version, model)} {total} {named}: {shape}. |"
        )

    def _frozen(self, version: str, date: str | None) -> tuple[Model, str | None]:
        """The reading the row describes, and the day it was frozen on."""
        if not self.tagged(version):
            return Model.current(), date
        # Tagged before its row was written. The row then describes the
        # tagged revision, not a working tree that has moved on since.
        own = f"spec/v{version}"
        if not date:
            try:
                date = self.git.text("log", "-1", "--format=%cd", "--date=short", own)
            except (OSError, subprocess.CalledProcessError):
                date = None
        return Revision(own).model(), date

    def _changed(self, version: str, model: Model) -> str:
        """What this baseline changed against the one before it, in words."""
        earlier = [logged for logged in self.logged() if self.version_key(logged) < self.version_key(version)]
        if not earlier:
            return "The first baseline."
        previous = earlier[-1]
        revision = self.revision(previous)
        if not revision:
            raise ViewError(
                f"baseline {previous} is in the log but nothing in git history holds it — "
                "no tag, and no commit that added its row"
            )
        diff = Difference(Revision(revision).model(), model).data()
        parts = []
        if diff["added"]:
            parts.append("added " + ", ".join(entry["id"] for entry in diff["added"]))
        if diff["removed"]:
            parts.append("removed " + ", ".join(entry["id"] for entry in diff["removed"]))
        if diff["changed"]:
            parts.append("changed " + ", ".join(moved["entry"]["id"] for moved in diff["changed"]))
        if not parts:
            return f"No requirement added, removed or changed since {previous}."
        return f"Since {previous}: {'; '.join(parts)}."

    # srs-end: FR-VIEW-120


# srs-end: FR-VIEW-100, FR-VIEW-120, INV-SPEC-040
