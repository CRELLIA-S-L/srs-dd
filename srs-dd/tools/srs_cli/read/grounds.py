# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The grounds register as its checker reads it: the records, the rules over them, the dashboard.

A `Register` is where one project keeps its register; `Records` are what is
written there and `Record` is one of them. `Rules` is the project's own
pricing of the findings, `Findings` what a reading collected, and `Audit` the
judgement of the records against the format. `Dashboard` is the file the run
rewrites and `Page` the same thing as HTML, and `Grounds` is the three
readings a caller asks for.

The format is `srs-dd/grounds.md`'s; this module only enforces it. The
requirement model comes from the engine's `view_model`, and a specification
it cannot read is a sentence rather than a traceback, so an optional
subsystem never dies on the mandatory one's configuration (ADR-0092).

A module of the engine rather than a plugin, for the reason the specification's
checker is one: a plugin is not something another module imports, and what a
layer's command is made of is written against this reading (ADR-0090).
"""

# file implements: NFR-SPEC-010, CON-GND-030, CON-SPEC-030

from __future__ import annotations

import datetime
import json
import math
import os
import re
import subprocess
from pathlib import Path

# implements: IF-GND-020
# The record shape is the one module of this package the register's checker
# cannot do without, and a hand install copies files one at a time
# (docs/install.md). The sentence is raised rather than printed: a module of
# the engine says what it is missing, and what that costs the run — the third
# exit code, and the loader's own report of a plugin that would not load —
# belongs to whoever was called.
try:
    from srs_cli.read import parse
except ImportError as absent:
    raise ImportError(
        "srs-dd/tools/srs_cli/read/parse.py: missing — the grounds checker reads the record "
        "shape through it, and the two travel together. Copy the engine's package "
        "from the framework clone, or re-run tools/srs_init.py to refresh "
        "the tooling."
    ) from absent
# srs-end: IF-GND-020

# Re-exported: the number lives in `parse` (ADR-0021), the one module every
# checker — this one, the specification's and the architecture's — must have.
__version__ = parse.__version__

# The project this package is installed in, as the checker's own module reads it.
ROOT = Path(__file__).resolve().parents[4]

# Files in grounds/ that hold no records.
SKIP_FILES = {"README.md", "90-dashboard.md"}

# implements: FR-GND-020
# The same broad net the specification checker uses, in this format's
# grammar: anything ID-shaped is captured and judged loudly afterwards.
RE_HEADING = re.compile(
    r"^###\s+([A-Za-z][A-Za-z0-9]*-\d+(?:-[A-Za-z0-9]+)*)\s*(?:[—–-]\s*)?(.*)$"  # noqa: RUF001 — a title is written off either dash
)
# srs-end: FR-GND-020
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# The threshold grammar the standard declares, and the four comparisons
# it names. A threshold nothing can apply twice the same way is not one.
RE_THRESHOLD = re.compile(r"^(proportion|mean|count)\s+(<=|>=|<|>)\s+(\d+(?:\.\d+)?)\s+at\s+n\s*>=\s*(\d+)$")

# implements: IF-GND-010
# The kinds the format defines, and the keys each declares. What a record
# means is the standard's business; this is the standard's shape as code.
KINDS = {"I": "ideology", "F": "frame", "H": "hypothesis", "B": "bet", "U": "unclaimed"}
# srs-end: IF-GND-010
# implements: INV-GND-010
# One number, one meaning, forever: the checker's part of that promise is
# that no two records in the register carry the same one.
RE_ID = re.compile(r"^({})-({})$".format("|".join(sorted(KINDS)), parse.NUMBER))  # implements: INV-SPEC-080
# srs-end: INV-GND-010

# implements: FR-GND-030
REQUIRED = {
    "I": ("status", "admissible_arguments"),
    "F": ("status",),
    "H": ("status", "class", "population", "refuted_if", "expires", "owner", "impact"),
    "B": ("status", "requirement"),
    "U": ("status", "requirement"),
}
# srs-end: FR-GND-030

# implements: FR-GND-390
CLASSES = ("I", "II", "III")
# srs-end: FR-GND-390
GRADES = ("high", "moderate", "low", "very-low")
# `declined` carries both halves: a refusal without a reason answers nothing next
# time, one without a date cannot be told from one that predates everything.
RE_DECLINED = re.compile(
    r"^(\d{4}-\d{2}-\d{2})\s+[—–-]\s+(\S.*)$"  # noqa: RUF001 — a refusal is written off either dash
)
STATUSES = {
    "I": ("active", "dissolved"),
    "F": ("active", "retired"),
    "H": ("untested", "assumed", "supported", "refuted", "expired", "declined"),
    "B": ("active", "retired"),
    "U": ("active", "retired"),
}

# How much ground a hypothesis provides, weakest first; `declined` sits beside
# `refuted` because the core looked at it and said no.
STRENGTH = {"refuted": 0, "declined": 0, "expired": 1, "untested": 2, "assumed": 3, "supported": 4}
DEBT_STATUSES = ("refuted", "expired", "assumed")
# implements: FR-GND-220, FR-GND-230
# What the specification calls a cancelled requirement; the readings below range
# over the live ones, as the viewer and the specification checker do.
CANCELLED = ("withdrawn", "superseded")
# srs-end: FR-GND-220, FR-GND-230

# implements: FR-GND-110, IF-GND-030
# Published names: a name here keeps its meaning forever, and is never given
# to a different rule.
RULES = (
    "bet-cancelled",
    "hypothesis-expired",
    "bet-duplicated",
    "declaration-superfluous",
    "threshold-moved",
    "evidence-dropped",
    "relied-on-untested",
    "never-measured",
    "verdict-unattributed",
    "action-beyond-grade",
    "declined-leftover",
    "action-without-grade",
    "class-untestable",
    "arguments-widened",
    "widening-undisclosed",
)
# srs-end: FR-GND-110, IF-GND-030
SEVERITIES = ("warn", "report", "off")

# implements: FR-GND-230
# What counts as "lately" is the project's. Calendar periods only — a window
# measured back from today would move this file every night.
PERIODS = ("month", "quarter", "year")
# srs-end: FR-GND-230

# implements: FR-GND-490
# Named levels rather than a free number: a confidence typed as 0.973 came from
# nowhere and cannot be discussed (ADR-0044).
CONFIDENCES = (0.9, 0.95, 0.99)
# srs-end: FR-GND-490
# One-sided: a threshold asks whether the truth is past it (ADR-0044).
Z_ONE_SIDED = {0.9: 1.2816, 0.95: 1.6449, 0.99: 2.3263}

# implements: FR-GND-150
# A mean's error does not follow from what the row carries, so a mean closes
# class I rather than refuting on noise (ADR-0044).
TESTABLE_KINDS = ("proportion", "count")
# srs-end: FR-GND-150

# Where the exact Poisson sum stops being worth its terms, chosen where the two
# methods already agree to a tenth of a percent (ADR-0044).
POISSON_EXACT_TO = 1000

# implements: FR-GND-140
# The two words a measurement may end in; a record's `status` has six, four of them
# things that happen to a hypothesis rather than things a measurement found.
VERDICTS = ("supported", "refuted")
# srs-end: FR-GND-140

# implements: FR-GND-450
# The tables this format names, each by the one column only it has, and the
# heading it must then carry. A table with none of these markers is one the
# format has not named and is left alone.
NAMED_TABLES = {
    "verdict": ["date", "value", "n", "verdict", "by"],
    "what was refused": ["date", "what was refused", "who asked"],
    "what changed": ["date", "what changed", "why", "territory it opens"],
}
# srs-end: FR-GND-450

DEFAULTS = {"rules": {}, "grades": {}, "period": "quarter", "confidence": 0.95}

# How loud a rule's severity is, for the one rule that steps aside for another.
LOUDNESS = {"warn": 2, "report": 1, "off": 0}

# The cells a verdict row must have before it can be read as one.
VERDICT_CELLS = 4
ATTRIBUTED_CELLS = 5
# A frame's amendment row carries the territory it opens in its fourth cell.
TERRITORY_CELLS = 4


class ConfigurationError(Exception):
    """A register configuration the checker cannot work with, naming the key that is wrong.

    Raised rather than exited on: this is a module a command and a tool both
    call, and what a refusal costs — the stream it is written to and the code
    the process ends on — belongs to whoever was called.
    """

    def __init__(self, message: str) -> None:
        """The complaint, prefixed with the file it is about, as a reader sees it."""
        super().__init__(f"grounds/grounds-config.json: {message}")


# implements: IF-DB-010
# The name the core catches this layer's refusal by. A configuration nothing
# can be read through is the third exit code wherever it is met, and the core
# cannot name the class of a module it may not import at the top.
MISCONFIGURED = ConfigurationError
# srs-end: IF-DB-010


class Register:
    """Where one project keeps its register: the directory, its configuration, its dashboard."""

    def __init__(self, root: Path | None = None) -> None:
        """The register of that project, or of the one this package is installed in."""
        self.root = root if root is not None else ROOT

    def __repr__(self) -> str:
        """The directory, so a failure in a lab says which register was being read."""
        return f"Register({self.grounds})"

    @property
    def grounds(self) -> Path:
        """The directory the records are written in."""
        return self.root / "grounds"

    @property
    def config(self) -> Path:
        """The project's own pricing of the rules, where it wrote one."""
        return self.grounds / "grounds-config.json"

    # implements: CON-GND-010
    # The only path this layer ever writes. Everything else it does is read.
    @property
    def dashboard(self) -> Path:
        """The one generated file of the layer."""
        return self.grounds / "90-dashboard.md"

    # srs-end: CON-GND-010

    @property
    def present(self) -> bool:
        """Whether this project keeps a register at all."""
        return self.grounds.is_dir()

    # implements: FR-GND-010
    def files(self) -> list[tuple[Path, str]]:
        """Every record file, subdirectories included: a register that grows a folder is not thereby exempt."""
        if not self.present:
            return []
        found = []
        for current, directories, names in os.walk(self.grounds):
            directories.sort()
            for name in sorted(names):
                if not name.endswith(".md") or name in SKIP_FILES:
                    continue
                full = Path(current, name)
                found.append((full, full.relative_to(self.root).as_posix()))
        return sorted(found, key=lambda pair: pair[1])

    # srs-end: FR-GND-010

    def paths(self) -> list[str]:
        """Those files as the repository names them, which is what a history is read by."""
        return [relative for _full, relative in self.files()]


# implements: FR-GND-110
class Rules:
    """The project's own pricing of the tunable rules, and the three other settings beside it."""

    def __init__(self, data: dict | None = None) -> None:
        """The settings as they were read, over the defaults the format declares."""
        self.data = {**DEFAULTS, **(data or {})}

    def __repr__(self) -> str:
        """What was priced away from the default, which is what a lab asserts on."""
        return f"Rules({self.data['rules']})"

    @classmethod
    def load(cls, register: Register) -> Rules:
        """The configuration this project wrote, or the defaults where it wrote none."""
        if not register.config.exists():
            return cls()
        try:
            raw = json.loads(register.config.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise ConfigurationError(f"invalid JSON: {exc}") from exc
        if not isinstance(raw, dict):
            raise ConfigurationError("the top level must be a JSON object")
        return cls(
            {
                "rules": cls._priced(raw),
                "grades": cls._permitted(raw),
                "period": cls._period(raw),
                "confidence": cls._confidence(raw),
            }
        )

    @staticmethod
    def _priced(raw: dict) -> dict:
        """What this project does with each rule it named, checked against the published names."""
        rules = raw.get("rules", {})
        if not isinstance(rules, dict):
            raise ConfigurationError("rules must be an object of rule name to severity")
        for name, severity in sorted(rules.items()):
            if name not in RULES:
                raise ConfigurationError(f"unknown rule {name!r}; known rules are: {', '.join(RULES)}")
            if severity not in SEVERITIES:
                raise ConfigurationError(f"rule {name!r}: severity must be one of {', '.join(SEVERITIES)}")
        return rules

    # implements: FR-GND-170
    # What a weak hypothesis may be used for is appetite, so the map is the project's;
    # a grade absent from it permits anything.
    @staticmethod
    def _permitted(raw: dict) -> dict:
        """What each grade of evidence may be acted on for, where the project said."""
        grades = raw.get("grades", {})
        if not isinstance(grades, dict):
            raise ConfigurationError("grades must be an object of grade to permitted actions")
        for grade, actions in sorted(grades.items()):
            if grade not in GRADES:
                raise ConfigurationError(f"unknown grade {grade!r}; the format defines: {', '.join(GRADES)}")
            if not isinstance(actions, list) or not all(isinstance(action, str) and action for action in actions):
                raise ConfigurationError(f"grade {grade!r}: permitted actions must be a list of non-empty strings")
        return grades

    # srs-end: FR-GND-170

    @staticmethod
    def _period(raw: dict) -> str:
        """The calendar unit the dashboard counts arrivals in."""
        period = raw.get("period", DEFAULTS["period"])
        if period not in PERIODS:
            raise ConfigurationError(f"period must be one of {', '.join(PERIODS)}")
        return period

    # implements: FR-GND-490
    @staticmethod
    def _confidence(raw: dict) -> float:
        """How sure a refutation has to be before the arithmetic compels one."""
        confidence = raw.get("confidence", DEFAULTS["confidence"])
        if confidence not in CONFIDENCES:
            raise ConfigurationError(f"confidence must be one of {', '.join(str(level) for level in CONFIDENCES)}")
        return confidence

    # srs-end: FR-GND-490

    @property
    def period(self) -> str:
        """The calendar unit arrivals are counted in."""
        return self.data["period"]

    @property
    def confidence(self) -> float:
        """The confidence the intervals are computed at."""
        return self.data["confidence"]

    @property
    def grades(self) -> dict:
        """What each grade permits, as the project wrote it."""
        return self.data["grades"]

    def severity_of(self, rule: str) -> str:
        """What this project does with that rule's findings."""
        return self.data["rules"].get(rule, "warn")

    def permitted(self, grade: str | None) -> list | None:
        """The actions that grade permits here, or nothing where the project priced none."""
        return self.grades.get(grade) if grade else None

    # implements: FR-GND-230
    def period_of(self, date: datetime.date) -> str:
        """The calendar period a date falls in, as its own label."""
        if self.period == "month":
            return f"{date.year:d}-{date.month:02d}"
        if self.period == "year":
            return f"{date.year:d}"
        return f"{date.year:d}-Q{(date.month - 1) // 3 + 1:d}"

    # srs-end: FR-GND-230


# srs-end: FR-GND-110


# implements: FR-CI-290
# What the gate asks before it runs this layer's checker.
def kept(root: Path | None = None) -> bool:
    """Whether this project keeps a register: the directory beside the specification, configured or not."""
    return Register(root).present


# srs-end: FR-CI-290


# implements: FR-VIEW-480
# The one reading of this layer the core asks for. The merge with the format's
# own fallback is this module's, not the caller's: a second merge beside the
# reading that prints it would be a second place for the same defaults.
def settings(root: Path | None = None) -> dict:
    """What this project's register is configured with, or nothing where it keeps none.

    Kept or not is the directory beside the specification, which is the fact
    every reading of this layer and its one write decide on: a register kept
    with no configuration of its own declares nothing and still answers with
    the fallbacks this format declares, while the defaults of a register
    nobody keeps are nobody's settings.
    """
    register = Register(root)
    if not register.present:
        return {}
    return Rules.load(register).data


# srs-end: FR-VIEW-480


class Findings:
    """What one reading of the register found: the errors, the warnings and the reports."""

    errors: list[str]
    warnings: list[str]
    reports: list[str]

    def __init__(self, rules: Rules) -> None:
        """A reading pricing its tunable findings the way this project asked."""
        self.rules = rules
        self.errors = []
        self.warnings = []
        self.reports = []

    def __repr__(self) -> str:
        """How much of each, which is what a lab asserts on."""
        return f"Findings(errors={len(self.errors)}, warnings={len(self.warnings)}, reports={len(self.reports)})"

    def error(self, text: str) -> None:
        """A breach of the format the project cannot price away."""
        self.errors.append(text)

    def note(self, text: str) -> None:
        """Something said out loud that fails nothing."""
        self.reports.append(text)

    def rule(self, rule: str, text: str) -> None:
        """One tunable rule's finding, at the severity this project chose, named by the rule."""
        severity = self.rules.severity_of(rule)
        if severity == "off":
            return
        line = f"{text} [{rule}]"
        (self.warnings if severity == "warn" else self.reports).append(line)


def as_date(value: object) -> datetime.date | None:
    """The value as a date, or nothing.

    A shape that passes and a date that cannot exist are the same answer
    here — neither can be compared.
    """
    if not isinstance(value, str) or not RE_DATE.match(value):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def as_list(value: object) -> list:
    """A field the format leaves optional, as the list it is read as."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


class Record:
    """One record of the register: its kind, what it declares, and what is written under it.

    A wrapper rather than the parsed entry itself, because the kind is this
    format's reading of the identifier and the entry belongs to every checker
    that reads a block.
    """

    def __init__(self, entry: parse.Entry, kind: str) -> None:
        """That entry, read as a record of that kind."""
        self.entry = entry
        self.kind = kind

    def __repr__(self) -> str:
        """The identifier and where it stands, which is what a lab asserts on."""
        return f"Record({self.id}, {self.where})"

    @property
    def id(self) -> str:
        """The identifier, exactly as written."""
        return self.entry.id

    @property
    def title(self) -> str:
        """The record's own title, as a citation prints it."""
        return self.entry.title

    @property
    def path(self) -> str:
        """The file it is written in, as the repository names it."""
        return self.entry.path

    @property
    def where(self) -> str:
        """The file and the line every finding about this record names."""
        return self.entry.where

    @property
    def fields(self) -> dict:
        """What the record declares in its metadata block."""
        return self.entry.fields

    @property
    def status(self) -> str | None:
        """The status it carries, or nothing where it carries none."""
        value = self.fields.get("status")
        return value if isinstance(value, str) else None

    @property
    def active(self) -> bool:
        """Whether the record is one the register still counts."""
        return self.status == "active"

    @property
    def named(self) -> str | None:
        """The requirement a bet or a declaration names, where it names one properly."""
        value = self.fields.get("requirement")
        return value if isinstance(value, str) and value else None

    @property
    def statement(self) -> str:
        """The record's prose, with any table below it left out."""
        lines = []
        for line in self.entry.body:
            if line.lstrip().startswith("|"):
                break
            lines.append(line)
        return "\n".join(lines).strip()

    def tables(self) -> list[tuple[list[str], list[list[str]]]]:
        """Every table under the record, as (heading cells, rows).

        A record can carry more than one — a frame keeps its refusals and its
        amendments — so tables are told apart by their heading and never by
        their order, which is what the standard promises a reader.
        """
        found: list[tuple[list[str], list[list[str]]]] = []
        heading: list[str] | None = None
        rows: list[list[str]] = []
        for line in self.entry.body:
            text = line.strip()
            cells = [cell.strip() for cell in text.strip("|").split("|")] if text.startswith("|") else None
            if cells is None:
                if heading is not None:
                    found.append((heading, rows))
                heading, rows = None, []
                continue
            if all(set(cell) <= set("-: ") for cell in cells):
                continue  # the separator under a heading
            if heading is None:
                heading = cells
                continue
            rows.append(cells)
        if heading is not None:
            found.append((heading, rows))
        return found

    def rows_with(self, column: str) -> list[list[str]]:
        """The rows of the record's table that has this column, or nothing."""
        for heading, rows in self.tables():
            if column in heading:
                return rows
        return []

    def dates(self) -> list[str]:
        """Dates of the evidence rows under a hypothesis, oldest first."""
        return sorted(row[0] for row in self.rows_with("verdict") if row and RE_DATE.match(row[0]))

    @property
    def threshold(self) -> Threshold | None:
        """The threshold this hypothesis declared, where it declared a well-formed one."""
        return Threshold.read(self.fields.get("refuted_if"))

    def grounds(self) -> list:
        """The hypotheses a bet names, those it needs together before those it offers as alternatives."""
        return as_list(self.fields.get("all_of")) + as_list(self.fields.get("any_of"))

    # implements: FR-GND-100, FR-GND-220, FR-GND-230
    # A bet naming no hypothesis stands its requirement on nothing. The
    # format leaves both lists optional, so the record is legal — and read
    # as a claim it would take the requirement off the one list this layer
    # exists to produce. That is the invented link `srs-dd/grounds.md`
    # warns about, in the shape that costs an agent least to write: it
    # arrives well-formed and passes every check on the shape.
    @property
    def stakes(self) -> bool:
        """Whether this bet actually stands its requirement on something."""
        return bool(self.grounds())

    # srs-end: FR-GND-100, FR-GND-220, FR-GND-230

    # implements: FR-GND-540
    def citation(self) -> str:
        """The form a record is named in to a person: identifier, title, status, as the viewer prints it."""
        return f"{self.id} — {self.title} ({self.status or '?'})"

    # srs-end: FR-GND-540


class Records:
    """The records of one register, by identifier, and the readings over the set of them."""

    def __init__(self, held: dict[str, Record]) -> None:
        """The records already read, keyed by the identifier each carries."""
        self.held = held

    def __repr__(self) -> str:
        """How many records, which is what a lab asserts on."""
        return f"Records({len(self.held)})"

    def __contains__(self, identifier: str) -> bool:
        """Whether the register holds a record of that identifier."""
        return identifier in self.held

    def __getitem__(self, identifier: str) -> Record:
        """The record of that identifier."""
        return self.held[identifier]

    def __len__(self) -> int:
        """How many records the register holds."""
        return len(self.held)

    def get(self, identifier: str) -> Record | None:
        """The record of that identifier, or nothing where there is none."""
        return self.held.get(identifier)

    def ordered(self) -> list[Record]:
        """Every record, in the order identifiers are read in: by the number, never as text."""
        return [self.held[identifier] for identifier in sorted(self.held, key=parse.id_key)]

    def of_kind(self, kind: str) -> list[Record]:
        """Every record of one kind, in the same order."""
        return [record for record in self.ordered() if record.kind == kind]

    def identifiers(self, kind: str) -> list[str]:
        """The identifiers of one kind, in the same order."""
        return [record.id for record in self.of_kind(kind)]

    @property
    def hypotheses(self) -> dict[str, Record]:
        """The hypotheses, by identifier: what a bet names and what a verdict is read against."""
        return {record.id: record for record in self.of_kind("H")}

    # implements: FR-GND-010, FR-GND-020
    @classmethod
    def read(cls, register: Register, findings: Findings | None = None) -> Records:
        """Every record the register holds, with what is wrong with the identifiers said out loud.

        Without findings the reading is silent, which is what a citation
        wants: it reads the records and prices nothing.
        """
        errors = findings.errors if findings is not None else []
        held: dict[str, Record] = {}
        seen: dict[str, str] = {}
        for full, relative in register.files():
            try:
                text = full.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                errors.append(f"{relative} — cannot read the file: {exc}")
                continue
            for entry in parse.parse_entries(text, relative, errors, RE_HEADING):
                match = RE_ID.match(entry.id)
                if not match:
                    errors.append(
                        f"{entry.where} — identifier does not match <KIND>-<NNN> "
                        f"with a kind the standard defines ({', '.join(sorted(KINDS))})"
                    )
                    continue
                if entry.id in seen:
                    errors.append(f"{entry.where} — {entry.id} is already used at {seen[entry.id]}")
                    continue
                seen[entry.id] = entry.where
                held[entry.id] = Record(entry, match.group(1))
        return cls(held)

    # srs-end: FR-GND-010, FR-GND-020

    @classmethod
    def in_text(cls, text: str, path: str, kind: str) -> dict[str, Record]:
        """The records of one kind in one file's text, by identifier.

        Text rather than a file, because this is how a past revision of the
        register is read.
        """
        found = {}
        for entry in parse.parse_entries(text, path, [], RE_HEADING):
            match = RE_ID.match(entry.id)
            if match and match.group(1) == kind:
                found[entry.id] = Record(entry, kind)
        return found

    def staked_on(self) -> dict[str, list[str]]:
        """Which bets name each hypothesis, counting the active ones only."""
        staked: dict[str, list[str]] = {}
        for bet in self.of_kind("B"):
            if not bet.active:
                continue
            for name in bet.grounds():
                staked.setdefault(name, []).append(bet.id)
        return staked

    def claimed(self) -> set:
        """The requirements an active bet stands on something, which is what being claimed means."""
        return {bet.named for bet in self.of_kind("B") if bet.active and bet.stakes}

    # implements: FR-GND-070, INV-GND-020
    def decides(self, requirement: str) -> tuple[int, str] | None:
        """The hypothesis that decides a requirement, as (rank, identifier).

        Read off the bets every time rather than stored, which keeps the join
        in one direction. Within a bet: the weakest required, the strongest
        offered, the weaker of the two. Across bets: the weakest. The
        hypothesis and not its rank alone, since two statuses can share one.
        """
        hypotheses = self.hypotheses
        best = None
        for bet in self.of_kind("B"):
            if not bet.active or bet.fields.get("requirement") != requirement:
                continue
            candidates = [
                self._pick(hypotheses, as_list(bet.fields.get("all_of")), strongest=False),
                self._pick(hypotheses, as_list(bet.fields.get("any_of")), strongest=True),
            ]
            held = [candidate for candidate in candidates if candidate is not None]
            if not held:
                continue
            weakest = min(held)
            best = weakest if best is None else min(best, weakest)
        return best

    @staticmethod
    def _pick(hypotheses: dict[str, Record], names: list, *, strongest: bool) -> tuple[int, str] | None:
        """The strongest or weakest of the named hypotheses, as (rank, identifier).

        Ties break on the identifier so an unchanged dashboard comes out byte
        for byte the same.
        """
        ranked = [
            (STRENGTH[hypotheses[name].status], name)
            for name in names
            if name in hypotheses and hypotheses[name].status in STRENGTH
        ]
        if not ranked:
            return None
        if strongest:
            return min(ranked, key=lambda pair: (-pair[0], pair[1]))
        return min(ranked)

    # srs-end: FR-GND-070, INV-GND-020

    # implements: FR-GND-210
    def reversals(self) -> tuple[dict[str, int], dict[str, int]]:
        """Per author: verdicts given, and how many a later one reversed.

        Read from the evidence table, whose rows carry their own dates, not
        from the history.
        """
        given: dict[str, int] = {}
        turned: dict[str, int] = {}
        for hypothesis in self.of_kind("H"):
            rows = [row for row in hypothesis.rows_with("verdict") if len(row) >= ATTRIBUTED_CELLS]
            rows.sort(key=lambda row: (as_date(row[0]) or datetime.date.min, row[0]))
            for index, row in enumerate(rows):
                verdict, author = row[3], row[4]
                given[author] = given.get(author, 0) + 1
                if any(later[3] != verdict for later in rows[index + 1 :]):
                    turned[author] = turned.get(author, 0) + 1
        return given, turned

    # srs-end: FR-GND-210

    # implements: FR-GND-540
    def cite(self, wanted: list[str]) -> tuple[str, str, int]:
        """Each record asked for, ready to paste, in the order asked.

        An identifier no record carries is named beside the answer and fails
        the run.
        """
        missing = [identifier for identifier in wanted if identifier not in self.held]
        named = [self.held[identifier].citation() for identifier in wanted if identifier in self.held]
        return (
            "\n".join(named),
            "\n".join(f"no record {identifier}" for identifier in missing),
            1 if missing else 0,
        )

    # srs-end: FR-GND-540


# implements: FR-GND-150
class Confidence:
    """How sure the arithmetic has to be, and the two intervals computed at that level."""

    def __init__(self, level: float) -> None:
        """The confidence one of the register's readings is computed at."""
        self.level = level

    def __repr__(self) -> str:
        """The level, so a failure in a lab says which one was being read."""
        return f"Confidence({self.level})"

    @property
    def z(self) -> float:
        """The one-sided z for this level: a threshold asks whether the truth is past it (ADR-0044)."""
        return Z_ONE_SIDED[self.level]

    @property
    def percent(self) -> float:
        """The level as a reader is told it."""
        return self.level * 100

    def proportion(self, value: float, sample: float) -> tuple[float, float]:
        """Where a proportion's truth may sit, given `value` observed out of `sample`.

        Wilson, not `p ± z·sqrt(pq/n)`, which runs off [0, 1] where thresholds
        are drawn (ADR-0044).
        """
        denominator = 1.0 + self.z * self.z / sample
        centre = (value + self.z * self.z / (2 * sample)) / denominator
        half = self.z * math.sqrt(value * (1 - value) / sample + self.z * self.z / (4 * sample * sample)) / denominator
        return centre - half, centre + half

    def count(self, events: float) -> tuple[float, float]:
        """Where a count's truth may sit, given that many events observed.

        Exact, since counts here are small and `k ± z·sqrt(k)` reads nought as
        certainty (ADR-0044).
        """
        if events > POISSON_EXACT_TO:
            # Beyond the crossover the approximation is within two tenths of a
            # percent and costs no term per event (ADR-0044).
            spread = self.z * math.sqrt(events)
            return events - spread, events + spread
        tail = 1.0 - self.level
        low = 0.0 if events == 0 else self._solve(1.0 - tail, events - 1, events)
        return low, self._solve(tail, events, events)

    @staticmethod
    def _cdf(events: float, rate: float) -> float:
        """P(X <= events) for a Poisson of this rate.

        Summed through logarithms so a large rate loses terms to underflow one
        at a time.
        """
        if events < 0:
            return 0.0
        total, log_term = 0.0, -rate
        for index in range(int(events) + 1):
            if index:
                log_term += math.log(rate) - math.log(index)
            total += math.exp(log_term)
        return min(1.0, total)

    @classmethod
    def _solve(cls, target: float, at: float, events: float) -> float:
        """The rate whose tail at `at` sits on `target`, by bisection."""
        low, high = 0.0, max(20.0, events + 20.0 * math.sqrt(events + 1.0))
        for _ in range(80):
            middle = (low + high) / 2
            if cls._cdf(at, middle) > target:
                low = middle
            else:
                high = middle
        return (low + high) / 2


# srs-end: FR-GND-150


# implements: FR-GND-140, FR-GND-150
class Threshold:
    """What a hypothesis declared it would be refuted by, and the verdict a row compels against it."""

    def __init__(self, kind: str, operator: str, bound: float, gate: int) -> None:
        """The four parts of the grammar the standard declares."""
        self.kind = kind
        self.operator = operator
        self.bound = bound
        self.gate = gate

    def __repr__(self) -> str:
        """The threshold as the record wrote it."""
        return f"Threshold({self.kind} {self.operator} {self.bound:g} at n >= {self.gate:d})"

    @classmethod
    def read(cls, value: object) -> Threshold | None:
        """The threshold a field declares, or nothing where it declares none the format defines."""
        if not isinstance(value, str):
            return None
        match = RE_THRESHOLD.match(value)
        if not match:
            return None
        kind, operator, bound, gate = match.groups()
        return cls(kind, operator, float(bound), int(gate))

    @property
    def testable(self) -> bool:
        """Whether how far this kind of measurement can miss follows from what a row carries."""
        return self.kind in TESTABLE_KINDS

    def crossed_by(self, edge: float) -> bool:
        """Whether a value sits past the threshold, the way the threshold asks."""
        if self.operator == "<":
            return edge < self.bound
        if self.operator == "<=":
            return edge <= self.bound
        if self.operator == ">":
            return edge > self.bound
        return edge >= self.bound

    # implements: FR-GND-140
    # A register is written by hand, so a typo is ordinary input: every one of these
    # used to crash the arithmetic or be judged in silence.
    def fault(self, value: float, sample: float) -> str | None:
        """Why this row cannot be compared to a threshold of this kind, or nothing."""
        for name, number in (("value", value), ("n", sample)):
            if math.isnan(number) or math.isinf(number):
                return f"{name} {number!r} is not a number anything can be compared against"
        if sample <= 0:
            return f"a sample of {sample:g} measures nothing"
        if self.kind == "proportion" and not 0.0 <= value <= 1.0:
            return f"a proportion of {value:g} is outside nought to one"
        if self.kind == "count" and value < 0:
            return f"a count of {value:g} is fewer than none of them"
        if self.kind == "count" and value != int(value):
            return f"a count of {value:g} is not a whole number of things"
        return None

    # srs-end: FR-GND-140

    def verdict_owed(self, value: float, sample: float, confidence: Confidence, *, interval: bool = True) -> tuple:
        """The verdict a measurement compels, with the phrase that says why.

        `(None, None)` where the row compels none. With `interval` off —
        class III — only the threshold's own contradictions are compelled: a
        sample under its gate, a value on its safe side.
        """
        if sample < self.gate:
            return VERDICTS[0], (f"its sample of {sample:g} is smaller than the threshold's own at n >= {self.gate:d}")
        if not self.crossed_by(value):
            return VERDICTS[0], f"its value of {value:g} is on the safe side of {self.operator} {self.bound:g}"
        if not self.testable or not interval:
            return None, None
        if self.kind == "proportion":
            low, high = confidence.proportion(value, sample)
        else:
            low, high = confidence.count(value)
        edge = high if self.operator in ("<", "<=") else low
        if self.crossed_by(edge):
            return VERDICTS[1], (
                f"at {confidence.percent:g}% confidence the truth behind {value:g} is no further "
                f"than {edge:.4g}, which is still {self.operator} {self.bound:g}"
            )
        return VERDICTS[0], (
            f"{value:g} is {self.operator} {self.bound:g} by less than a sample of {sample:g} can miss "
            f"by: at {confidence.percent:g}% confidence the truth reaches {edge:.4g}"
        )


# srs-end: FR-GND-140, FR-GND-150


# implements: FR-GND-270
class Clone:
    """The repository the register is written in, as far as its past revisions go.

    Its own reading rather than one the caller supplies: nothing runs this
    layer's history over another project, and the one thing it asks of git —
    the text of a file at a revision — is not what any other reading here
    wants.
    """

    def __init__(self, root: Path | None = None) -> None:
        """The repository at that path, or the one this package is installed in."""
        self.root = root if root is not None else ROOT

    def __repr__(self) -> str:
        """The repository, so a failure in a lab says which tree was being read."""
        return f"Clone({self.root})"

    def _git(self, *arguments: str) -> str:
        """One git command in this repository, its output held rather than printed."""
        return subprocess.check_output(  # noqa: S603 — git, by name, with no shell
            ["git", "-C", str(self.root), *arguments],  # noqa: S607 — found on the path, as every tool here finds it
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", "replace")

    def revisions(self, paths: list[str]) -> tuple[list[dict[str, str]], str | None]:
        """Past revisions of those files, oldest first, each as the text of every file in it.

        Returns (revisions, problem). Where `problem` is a sentence, the
        history could not be read, and the rules standing on it are not run
        and not passed — a history nobody can read is also a history nobody
        can audit, and a reader told nothing assumes the check ran.
        """
        try:
            if self._git("rev-parse", "--is-shallow-repository").strip() == "true":
                return [], "the clone is shallow, so earlier revisions are absent"
            listed = self._git("log", "--format=%H", "--", *paths).split()
        except (OSError, subprocess.CalledProcessError):
            return [], "this is not a repository, or git could not read it"
        held = []
        for revision in reversed(listed):  # oldest first
            texts = {}
            for path in paths:
                try:
                    texts[path] = self._git("show", f"{revision}:{path}")
                except (OSError, subprocess.CalledProcessError):  # noqa: PERF203 — one revision, not the walk
                    continue  # not in the tree yet
            held.append(texts)
        return held, None


# srs-end: FR-GND-270


# implements: FR-GND-190, FR-GND-200, FR-GND-270, FR-GND-510, FR-GND-520
class History:
    """The rules that read the register's history rather than its files.

    Replayed from one walk: the ordering of a threshold against the first
    measurement recorded under it, the evidence rows that were once there, and
    the growth of what may move an ideology. What the walk collects is this
    object's own state, because each of the three rules reads what the others
    saw.
    """

    def __init__(self, records: Records, findings: Findings, clone: Clone | None = None) -> None:
        """A reading of that register's past, writing what it finds into those findings."""
        self.records = records
        self.findings = findings
        self.clone = clone if clone is not None else Clone()
        self.threshold: dict[str, tuple[object, int, bool]] = {}
        self.first_measured: dict[str, int] = {}
        self.rows_ever: dict[str, dict[tuple, int]] = {}
        self.arguments: dict[str, frozenset] = {}
        self.amendments: dict[str, dict[tuple, int]] = {}
        self.widened: dict[str, list[tuple[list, bool]]] = {}

    def __repr__(self) -> str:
        """How many records the walk has seen a measurement of."""
        return f"History(measured={len(self.rows_ever)})"

    def check(self, register: Register) -> None:
        """Replay that register's past and file what the four rules standing on it found."""
        revisions, problem = self.clone.revisions(register.paths())
        if problem:
            self.findings.note(
                f"the register's history could not be read ({problem}); the "
                "threshold-moved, evidence-dropped, arguments-widened and "
                "widening-undisclosed rules did not run, which is not the same as passing"
            )
            return
        for index, texts in enumerate(revisions):
            for path, text in sorted(texts.items()):
                self._hypotheses(index, text, path)
                self._ideologies(index, text, path)
        self._dropped_wholesale()
        self._widenings()
        self._per_record()

    def _hypotheses(self, index: int, text: str, path: str) -> None:
        """What one revision of one file says about its hypotheses' thresholds and rows."""
        for hid, record in sorted(Records.in_text(text, path, "H").items(), key=lambda kv: parse.id_key(kv[0])):
            value = record.fields.get("refuted_if")
            if hid not in self.threshold:
                self.threshold[hid] = (value, index, False)
            elif self.threshold[hid][0] != value:
                self.threshold[hid] = (value, index, True)
            rows = [tuple(row) for row in record.rows_with("verdict")]
            if rows and hid not in self.first_measured:
                self.first_measured[hid] = index
            for row in rows:
                self.rows_ever.setdefault(hid, {}).setdefault(row, index)

    # implements: FR-GND-510, FR-GND-520
    def _ideologies(self, index: int, text: str, path: str) -> None:
        """What one revision of one file says about what may move its ideologies."""
        for iid, record in sorted(Records.in_text(text, path, "I").items(), key=lambda kv: parse.id_key(kv[0])):
            value = record.fields.get("admissible_arguments")
            admits = frozenset(value if isinstance(value, list) else [value] if value else [])
            rows = [tuple(row) for row in record.rows_with("what changed")]
            # Read before the rows are folded in below: what makes a widening
            # disclosed is an amendment arriving *with* it, and one written
            # later describes a set that had already moved.
            disclosed = any(
                len(row) >= TERRITORY_CELLS and row[3].strip() and row not in self.amendments.get(iid, {})
                for row in rows
            )
            added = admits - self.arguments[iid] if iid in self.arguments else None
            if added:
                self.widened.setdefault(iid, []).append((sorted(added), disclosed))
            self.arguments[iid] = admits
            for row in rows:
                self.amendments.setdefault(iid, {}).setdefault(row, index)

    # srs-end: FR-GND-510, FR-GND-520

    def _dropped_wholesale(self) -> None:
        """A record that is simply gone takes its measurements with it.

        The easiest way to make an inconvenient one disappear, and the one the
        per-record walk cannot see: it walks what is here.
        """
        for hid in sorted(self.rows_ever, key=parse.id_key):
            if hid not in self.records:
                self.findings.rule(
                    "evidence-dropped",
                    f"grounds — {hid} recorded {len(self.rows_ever[hid]):d} measurement(s) and is no "
                    "longer in the register at all; an entry is retired in a status that says so, never deleted",
                )

    # implements: FR-GND-510, FR-GND-520
    def _widenings(self) -> None:
        """Every growth of what may move an ideology, and whether an amendment arrived with it."""
        for iid in sorted(self.widened, key=parse.id_key):
            record = self.records.get(iid)
            if record is None:
                continue
            for added, disclosed in self.widened[iid]:
                self.findings.rule(
                    "arguments-widened",
                    f"{record.where} — {iid} widened what may move it, admitting {', '.join(added)}; "
                    "widening is the move a capture is made of, and this layer prices it rather than refusing it",
                )
                if not disclosed:
                    self.findings.rule(
                        "widening-undisclosed",
                        f"{record.where} — {iid} widened without an amendment naming the territory it "
                        "opens; named in advance that is a prediction somebody can go and check, named "
                        "afterwards it is whatever happened",
                    )

    # srs-end: FR-GND-510, FR-GND-520

    def _per_record(self) -> None:
        """The two rules read against the hypotheses the register still holds."""
        for record in self.records.of_kind("H"):
            hid = record.id
            moved = self.threshold.get(hid)
            measured = self.first_measured.get(hid)
            # `>=` and not `>`: inside one commit there is no ordering, so a
            # threshold changed in the very commit that records the first
            # measurement is the abuse done in one step instead of two. The
            # `ever changed` flag is what keeps a hypothesis born with its
            # first measurement out of this — declaring is not moving.
            if moved and moved[2] and measured is not None and moved[1] >= measured:
                self.findings.rule(
                    "threshold-moved",
                    f"{record.where} — {hid} had its threshold changed after the first measurement was "
                    "recorded under it; a threshold named after the result turns every outcome into an "
                    "encouraging one",
                )
            now = {tuple(row) for row in record.rows_with("verdict")}
            for row in sorted(self.rows_ever.get(hid, {})):
                if row not in now:
                    self.findings.rule(
                        "evidence-dropped",
                        f"{record.where} — {hid} once recorded the measurement {' | '.join(row)} and no "
                        "longer does; the older one is what the newer is a change from",
                    )


# srs-end: FR-GND-190, FR-GND-200, FR-GND-270, FR-GND-510, FR-GND-520


# implements: FR-GND-030, FR-GND-040, FR-GND-050, FR-GND-060,
# implements: FR-GND-080, FR-GND-090, FR-GND-100, FR-GND-390, FR-GND-400,
# implements: FR-GND-410, FR-GND-420, FR-GND-430, FR-GND-160,
# implements: FR-GND-170, FR-GND-180, FR-GND-460, FR-GND-470
class Audit:
    """The register judged against the format and against the requirement model.

    One object because every rule reads the same four things — the records,
    the model, the project's pricing and what has been found so far — and the
    rules that read each other's work, a bet and the declaration it retires,
    read it off this.
    """

    def __init__(
        self,
        records: Records,
        rules: Rules,
        findings: Findings,
        model: dict | None = None,
        model_error: str | None = None,
    ) -> None:
        """A judgement of those records against that model, priced the way this project asked."""
        self.records = records
        self.rules = rules
        self.findings = findings
        self.model = model
        self.model_error = model_error
        self.confidence = Confidence(rules.confidence)
        self.today = datetime.date.today()  # noqa: DTZ011 — the local day of whoever runs it
        self.staked = records.staked_on()
        self.by_requirement: dict[str, list[str]] = {}
        # Kept apart from `by_requirement`: a declaration is retired only by a
        # bet that actually stands the requirement on something.
        self.staking: dict[str, list[str]] = {}

    def __repr__(self) -> str:
        """What is being judged, which is what a lab asserts on."""
        return f"Audit({self.records!r})"

    def judge(self, register: Register) -> None:
        """Every rule, in the order the findings of each are read in."""
        for record in self.records.ordered():
            self._shape(record)
        # implements: FR-GND-160, FR-GND-170, FR-GND-180
        for hypothesis in self.records.of_kind("H"):
            self._hypothesis(hypothesis)
        # srs-end: FR-GND-160, FR-GND-170, FR-GND-180
        self._declarations()
        self._terms()
        self._pointers()
        self._bets()
        self._relied_on()
        self._duplicates()
        self._superfluous()
        History(self.records, self.findings, Clone(register.root)).check(register)
        if self.model_error:
            self.findings.note(
                f"the requirement model could not be read ({self.model_error}); the bets were not resolved against it"
            )

    def _shape(self, record: Record) -> None:
        """What the format asks of any record, whatever kind it is."""
        self._keys(record)
        self._tables(record)
        self._grammar(record)

    def _keys(self, record: Record) -> None:
        """The keys a record of this kind must carry, and the words they may hold."""
        for key in REQUIRED[record.kind]:
            if key not in record.fields:
                self.findings.error(f"{record.where} — {record.id} is missing the required key {key!r}")
        status = record.fields.get("status")
        if status is not None and status not in STATUSES[record.kind]:
            self.findings.error(
                f"{record.where} — {record.id} carries status {status!r}, which the format does not define "
                f"for a {KINDS[record.kind]} ({', '.join(STATUSES[record.kind])})"
            )
        kind = record.fields.get("class")
        if record.kind == "H" and kind is not None and kind not in CLASSES:
            self.findings.error(
                f"{record.where} — {record.id} carries class {kind!r}, which the format does not define "
                f"({', '.join(CLASSES)})"
            )
        named = record.fields.get("requirement")
        if record.kind in ("B", "U") and named is not None and not isinstance(named, str):
            self.findings.error(
                f"{record.where} — {record.id} carries requirement {named!r}, and the format defines one "
                "requirement identifier there, not a list"
            )
        expires = record.fields.get("expires")
        if record.kind == "H" and expires is not None and not as_date(expires):
            self.findings.error(
                f"{record.where} — {record.id} carries expires {expires!r}, which is not a date the format "
                "defines (YYYY-MM-DD)"
            )

    # implements: FR-GND-450
    def _tables(self, record: Record) -> None:
        """A named table's heading, and a row that does not fit the heading it stands under."""
        for heading, rows in record.tables():
            for marker, declared in sorted(NAMED_TABLES.items()):
                if marker in heading and heading != declared:
                    self.findings.error(
                        f"{record.where} — {record.id} carries a table headed | {' | '.join(heading)} |, and "
                        f"the format declares | {' | '.join(declared)} | for that one; read by position, the "
                        "difference is silent"
                    )
            for row in rows:
                if len(row) != len(heading):
                    self.findings.error(
                        f"{record.where} — {record.id} has a table row with {len(row):d} cell(s) where its "
                        f"heading declares {len(heading):d}: | {' | '.join(row)} |"
                    )

    # srs-end: FR-GND-450

    def _grammar(self, record: Record) -> None:
        """The three values the format defines a grammar for."""
        grade = record.fields.get("grade")
        if record.kind == "H" and grade is not None and grade not in GRADES:
            self.findings.error(
                f"{record.where} — {record.id} carries grade {grade!r}, which the format does not define "
                f"({', '.join(GRADES)})"
            )
        declined = record.fields.get("declined")
        if (
            record.kind == "H"
            and declined is not None
            and not (isinstance(declined, str) and RE_DECLINED.match(declined))
        ):
            self.findings.error(
                f"{record.where} — {record.id} carries declined {declined!r}, which is not the grammar the "
                "format defines (a date, a dash, and the reason)"
            )
        threshold = record.fields.get("refuted_if")
        if record.kind == "H" and threshold is not None and Threshold.read(threshold) is None:
            self.findings.error(
                f"{record.where} — {record.id} carries refuted_if {threshold!r}, which is not the grammar the "
                "format defines (proportion|mean|count, one of < <= > >=, a number, at n >= a whole number)"
            )

    def _hypothesis(self, record: Record) -> None:
        """What the format asks of a hypothesis and of what has been measured under it."""
        self._untestable(record)
        self._measurements(record)
        self._attribution(record)
        self._actions(record)
        self._declined(record)

    # implements: FR-GND-140, FR-GND-150
    # The threshold was written before the measurement so that the verdict
    # would stop being a matter of opinion. A verdict left free to disagree
    # with it gives that back.
    def _untestable(self, record: Record) -> None:
        """A class the register re-confirms by itself over a measurement nothing instruments."""
        threshold = record.threshold
        if threshold and not threshold.testable and record.fields.get("class") == "I":
            self.findings.rule(
                "class-untestable",
                f"{record.where} — {record.id} is class I over a {threshold.kind}, and how far a "
                f"{threshold.kind} can miss does not follow from anything its rows carry; re-confirmation "
                "here is a human act, not an automatic one",
            )

    def _measurements(self, record: Record) -> None:
        """Every row under a hypothesis, against the threshold it declared."""
        threshold = record.threshold
        if threshold is None:
            return
        for row in record.rows_with("verdict"):
            if len(row) < VERDICT_CELLS:
                continue
            self._measurement(record, threshold, row)

    def _measurement(self, record: Record, threshold: Threshold, row: list[str]) -> None:
        """One row: whether it can be compared at all, and the verdict it compels."""
        date, verdict = row[0] or "no date", row[3]
        declared = record.fields["refuted_if"]
        if verdict not in VERDICTS:
            self.findings.error(
                f"{record.where} — {record.id} gives the measurement of {date} the verdict {verdict!r}, "
                f"which is not one a measurement can reach ({' or '.join(VERDICTS)})"
            )
            return
        try:
            value, sample = float(row[1]), float(row[2])
        except ValueError:
            self.findings.error(
                f"{record.where} — {record.id} measures {date} as {row[1]!r} out of {row[2]!r}, which no "
                "threshold can be compared against"
            )
            return
        fault = threshold.fault(value, sample)
        if fault:
            self.findings.error(
                f"{record.where} — {record.id} calls the measurement of {date} {verdict!r} against "
                f"refuted_if {declared!r}, and {fault}, so no comparison was made"
            )
            return
        # implements: FR-GND-550
        # A class III measurement is a person's reading, and its populations
        # are small: the interval at n = 2 compels `supported` whatever both
        # people said. The threshold stays declared and its own words still
        # bind — a sample below its gate, a value on its safe side — but how
        # far the reading can miss is not computed, and the verdict is the
        # reader's, who is named.
        owed, why = threshold.verdict_owed(value, sample, self.confidence, interval=record.fields.get("class") != "III")
        if owed is not None and owed != verdict:
            self.findings.error(
                f"{record.where} — {record.id} calls the measurement of {date} {verdict!r} against "
                f"refuted_if {declared!r}, and {why}, so the verdict it compels is {owed!r}"
            )
        # srs-end: FR-GND-550

    # srs-end: FR-GND-140, FR-GND-150

    def _attribution(self, record: Record) -> None:
        """A class III verdict with nobody named.

        Forty thousand in a cohort and a dozen conversations both end in the
        word `supported`, and only for the second is the word somebody's
        reading.
        """
        if record.fields.get("class") != "III":
            return
        for row in record.rows_with("verdict"):
            if len(row) >= ATTRIBUTED_CELLS and not row[4]:
                self.findings.rule(
                    "verdict-unattributed",
                    f"{record.where} — {record.id} is class III and its measurement of "
                    f"{row[0] or 'no date'} gives a verdict with nobody named; a reading with no reader "
                    "is not evidence anyone can weigh",
                )

    def _actions(self, record: Record) -> None:
        """What a hypothesis is being acted on for, against the grade of its evidence.

        A grade with nothing attached is a label. The binding is what makes it
        do work, and the map is the project's own.
        """
        action, grade = record.fields.get("action"), record.fields.get("grade")
        permitted = self.rules.permitted(grade)
        if action and permitted is not None and action not in permitted:
            self.findings.rule(
                "action-beyond-grade",
                f"{record.where} — {record.id} is graded {grade} and declares the action {action!r}, "
                f"which that grade does not permit here ({', '.join(permitted) or 'nothing'})",
            )
        # implements: FR-GND-470
        # The quieter half: an action beyond its grade can be compared, an
        # action with no grade cannot.
        if action and not grade and self.rules.grades:
            self.findings.rule(
                "action-without-grade",
                f"{record.where} — {record.id} declares the action {action!r} and no grade, so there is "
                "nothing to say whether its evidence carries it",
            )
        # srs-end: FR-GND-470

    def _declined(self, record: Record) -> None:
        """A refusal left on a record that no longer says it was refused, and one with nothing said.

        One line says it was refused on a date and for a reason; the status
        says it holds. Which is current, only the author knows.
        """
        # implements: FR-GND-460
        if "declined" in record.fields and record.status != "declined":
            self.findings.rule(
                "declined-leftover",
                f"{record.where} — {record.id} is {record.status or 'without a status'} and still carries "
                "a `declined` value; a refusal left behind by a later measurement says the opposite of "
                "the status",
            )
        # srs-end: FR-GND-460
        # A refusal is recorded so the same question returning in six months
        # is answered from the record instead of argued again.
        if record.status == "declined" and "declined" not in record.fields:
            self.findings.error(
                f"{record.where} — {record.id} is declined and carries no `declined` value, so neither "
                "the reason nor the date of the refusal is on the record"
            )

    def _declarations(self) -> None:
        """A declaration that gives no reason is indistinguishable from a shrug."""
        for record in self.records.of_kind("U"):
            if not record.statement:
                self.findings.error(
                    f"{record.where} — {record.id} declares "
                    f"{record.fields.get('requirement', 'a requirement')} unclaimed and gives no reason"
                )

    def _spoken_for(self, hid: str) -> bool:
        """Whether the more specific rule will speak for this record.

        Checked against the severity a project chose and not only against the
        facts: stepping aside for a finding nobody will see would leave the
        record unreported by either rule.

        Compared rather than tested for `off`, because the quiet case is not
        the only one. A project that lowered `never-measured` to a report
        lowered that rule and not this one, and the expiry that is owed as a
        warning would come out as a report instead — a second rule's severity
        changed by a setting that never named it. Silence is only earned where
        the other rule speaks at least as loudly as this one would have.
        """
        record = self.records.get(hid)
        other = LOUDNESS[self.rules.severity_of("never-measured")]
        mine = LOUDNESS[self.rules.severity_of("hypothesis-expired")]
        return (
            other >= mine
            and other > 0
            and hid in self.staked
            and record is not None
            and not record.rows_with("verdict")
        )

    def _terms(self) -> None:
        """A hypothesis whose term has run out.

        Reported, never rewritten: expiry is not a verdict, and only a
        measurement can answer what the status is.
        """
        for record in self.records.of_kind("H"):
            expires = as_date(record.fields.get("expires"))
            if expires is None:
                continue  # already reported as a bad value
            if expires < self.today and not self._spoken_for(record.id):
                self.findings.rule(
                    "hypothesis-expired",
                    f"{record.where} — {record.id} ran out of term on {expires.isoformat()}",
                )

    def _pointers(self) -> None:
        """Every pointer into a model this register does not own."""
        if self.model is None:
            return
        for record in self.records.ordered():
            if record.kind not in ("B", "U"):
                continue
            named = record.named
            if named is not None and named not in self.model:
                self.findings.error(
                    f"{record.where} — {record.id} names requirement {named}, which is not in the requirement model"
                )

    def _bets(self) -> None:
        """Both ends of every bet: the hypotheses it names and the requirement it stands on."""
        hypotheses = self.records.hypotheses
        for bet in self.records.of_kind("B"):
            for name in bet.grounds():
                if name not in hypotheses:
                    self.findings.error(f"{bet.where} — {bet.id} names hypothesis {name}, which is not in the register")
            requirement = bet.named
            if requirement is None:
                continue
            if bet.active:
                self.by_requirement.setdefault(requirement, []).append(bet.id)
                # implements: FR-GND-100
                if bet.stakes:
                    self.staking.setdefault(requirement, []).append(bet.id)
                # srs-end: FR-GND-100
            self._cancelled(bet, requirement)

    def _cancelled(self, bet: Record, requirement: str) -> None:
        """A bet standing on a requirement the specification has withdrawn or superseded."""
        if self.model is None:
            return
        target = self.model.get(requirement)
        if target is None:
            return  # already reported above
        if target.get("status") in CANCELLED:
            self.findings.rule(
                "bet-cancelled",
                f"{bet.where} — {bet.id} stands on {requirement}, which is {target['status']}",
            )

    # implements: FR-GND-420, FR-GND-430
    # What a hypothesis says about itself against what the register does with
    # it; both readings are of the same pair, so they are computed together.
    def _relied_on(self) -> None:
        """A hypothesis being built on that says nobody relies on it, and one nobody ever measured."""
        hypotheses = self.records.hypotheses
        for name in sorted(self.staked, key=parse.id_key):
            if name not in hypotheses:
                continue  # already reported as dangling
            record = hypotheses[name]
            on = ", ".join(sorted(self.staked[name], key=parse.id_key))
            if record.status == "untested":
                self.findings.rule(
                    "relied-on-untested",
                    f"{record.where} — {name} is `untested`, which says nobody relies on it, and {on} "
                    "does; the honest status for a hypothesis being built on is `assumed`",
                )
            expires = as_date(record.fields.get("expires"))
            if expires is not None and expires < self.today and not record.rows_with("verdict"):
                self.findings.rule(
                    "never-measured",
                    f"{record.where} — {name} passed its term on {expires.isoformat()} with no "
                    f"measurement recorded at all, and {on} stands on it",
                )

    # srs-end: FR-GND-420, FR-GND-430

    # implements: INV-SPEC-090
    def _duplicates(self) -> None:
        """Two bets on one requirement turn a maximum into a minimum without saying so.

        The only failure the record encoding introduces.
        """
        for requirement in sorted(self.by_requirement, key=parse.id_key):
            names = sorted(self.by_requirement[requirement], key=parse.id_key)
            if len(names) > 1:
                self.findings.rule(
                    "bet-duplicated",
                    f"{self.records[names[0]].where} — {requirement} is named by more than one bet "
                    f"({', '.join(names)}); two are two independent sets of alternatives, and the "
                    "reduction reads them that way",
                )

    # srs-end: INV-SPEC-090

    # implements: FR-GND-100
    def _superfluous(self) -> None:
        """A declaration retires itself when a real bet turns up."""
        for record in self.records.of_kind("U"):
            if not record.active:
                continue
            requirement = record.fields.get("requirement")
            if isinstance(requirement, str) and requirement in self.staking:
                named = ", ".join(sorted(self.staking[requirement], key=parse.id_key))
                self.findings.rule(
                    "declaration-superfluous",
                    f"{record.where} — {record.id} declares {requirement} unclaimed, and {named} names it",
                )

    # srs-end: FR-GND-100


# srs-end: FR-GND-030


# implements: FR-GND-130, FR-GND-220, FR-GND-240, FR-GND-260,
# implements: CON-GND-020
class Dashboard:
    """The one file this layer writes: what the register says of the project, section by section.

    A section per method, each returning its own lines, because the file is
    read as sections and a reader looking for one of them should find one
    method. The lines are kept rather than printed: the same text is written
    to the register and translated into a page.
    """

    def __init__(self, records: Records, rules: Rules, model: dict | None = None, incoming: dict | None = None) -> None:
        """The dashboard of those records against that model, counted the way this project asked."""
        self.records = records
        self.rules = rules
        self.model = model
        self.incoming = incoming or {}

    def __repr__(self) -> str:
        """What is being summarized, which is what a lab asserts on."""
        return f"Dashboard({self.records!r})"

    def text(self) -> str:
        """The whole file, as it is written to the register."""
        lines = self._head()
        lines += self._core()
        lines += self._frames()
        lines += self._reversals()
        lines += self._debt()
        lines += self._arrivals()
        lines += self._unclaimed()
        return "\n".join(lines).rstrip() + "\n"

    def _head(self) -> list[str]:
        """The banner that says what wrote the file, and how many records of each kind there are."""
        counted = ", ".join(f"{len(self.records.identifiers(kind)):d} {KINDS[kind]}" for kind in "IFHBU")
        return [
            "# Grounds dashboard",
            "",
            "**Generated by `srs-dd/spec grounds`. Do not edit by hand —",
            "the next run will overwrite it.**",
            "",
            f"Records: {len(self.records):d} — {counted}.",
            "",
        ]

    def _core(self) -> list[str]:
        """What the project has settled: its ideologies, and what has been confirmed per class."""
        lines = ["## The core", "", f"Ideologies: {len(self.records.identifiers('I')):d}.", ""]
        supported = [record for record in self.records.of_kind("H") if record.status == "supported"]
        lines += ["| Class | Supported | Oldest confirmation | Newest |", "|---|---|---|---|"]
        for kind in CLASSES:
            members = [record for record in supported if record.fields.get("class") == kind]
            dates = [date for record in members for date in record.dates()]
            oldest = dates[0] if dates else "—"
            newest = dates[-1] if dates else "—"
            lines.append(f"| {kind} | {len(members):d} | {oldest} | {newest} |")
        lines += [
            "",
            "Given as dates and not as a count of days: this file is",
            "committed and compared against a fresh run, so a number that",
            "moved every night would fail the gate every morning without",
            "saying anything new.",
            "",
        ]
        return lines

    # implements: FR-GND-250
    def _frames(self) -> list[str]:
        """What each frame has turned down, which is the only evidence a frame leaves."""
        lines = ["## What each frame has refused", ""]
        frames = self.records.of_kind("F")
        if not frames:
            return [*lines, "No frames are recorded.", ""]
        for frame in frames:
            rows = frame.rows_with("what was refused")
            lines.append(f"**{frame.id} — {frame.title}**")
            lines.append("")
            if rows:
                lines += ["| date | what was refused | who asked |", "|---|---|---|"]
                for row in rows:
                    lines.append("| {} |".format(" | ".join(row[:3])))
            else:
                lines.append(
                    "Nothing recorded. A frame that has turned down nothing is either untested or drawn "
                    "where nothing was going to happen."
                )
            lines.append("")
        return lines

    # srs-end: FR-GND-250

    # implements: FR-GND-210
    def _reversals(self) -> list[str]:
        """Who gave which verdicts, and how many of them a later measurement turned over."""
        lines = ["## Verdicts a later measurement reversed", ""]
        given, turned = self.records.reversals()
        if not given:
            return [*lines, "No verdicts are recorded.", ""]
        lines += ["| who | verdicts | reversed |", "|---|---|---|"]
        for author in sorted(given):
            lines.append(f"| {author} | {given[author]:d} | {turned.get(author, 0):d} |")
        lines += [
            "",
            "The affordable half of weighting a judgement by its author's",
            "accuracy. The expensive half — calibration questions with known",
            "answers — is a programme somebody runs, not a file format.",
            "",
        ]
        return lines

    # srs-end: FR-GND-210

    def _debt(self) -> list[str]:
        """What the requirements carrying a bet are resting on, and how much of it is weak."""
        lines = ["## The debt", ""]
        if self.model is None:
            return [
                *lines,
                "The requirement model could not be read, so nothing here",
                "was computed. This is not a reading of zero debt.",
                "",
            ]
        staked = sorted(
            {bet.named for bet in self.records.of_kind("B") if bet.active and bet.named},
            key=parse.id_key,
        )
        rows, weak = [], 0
        for requirement in staked:
            decided = self.records.decides(requirement)
            if decided is None:
                continue
            status = self.records[decided[1]].status
            weak += 1 if status in DEBT_STATUSES else 0
            rows.append(f"| {requirement} | {decided[1]} | {status} |")
        # implements: FR-GND-130
        # The denominator is what the sentence names, requirements carrying a bet, not the
        # rows whose bet resolves; a bet naming no hypothesis counts here and not in `weak`.
        if not staked:
            return [
                *lines,
                "No requirement carries a bet, so there is nothing to",
                "reduce. This is not a reading of zero debt.",
                "",
            ]
        lines += [
            f"Of {len(staked):d} requirements carrying a bet, {weak:d} rest on hypotheses that are",
            f"`refuted`, `expired` or `assumed` — {100.0 * weak / len(staked):.0f}%.",
            "",
        ]
        if len(rows) != len(staked):
            lines += [
                f"{len(staked) - len(rows):d} of them are named by a bet that stakes them on no hypothesis at all",
                "and so appear in no row below.",
                "",
            ]
        if rows:
            lines += ["| Requirement | Decided by | Status |", "|---|---|---|", *rows, ""]
        return lines
        # srs-end: FR-GND-130

    # implements: INV-GND-030
    # The list no rule here may shorten: demanding a bet would replace a requirement
    # standing on nothing with an invented one.
    # implements: FR-GND-230
    # The rate, not the total, over a calendar period: this file is committed and
    # compared, and a window anchored to today would fail the gate every morning.
    def _arrivals(self) -> list[str]:
        """How many requirements arrived claimed by nothing, by the period the project counts in."""
        lines = [
            "## Requirements that arrived standing on nothing",
            "",
            f"Counted by {self.rules.period}, which is what `period` says in the register's configuration.",
            "",
        ]
        if self.model is None:
            return [*lines, "The requirement model could not be read, so this is not a reading of none.", ""]
        claimed = self.records.claimed()
        buckets: dict[str, dict[str, int]] = {}
        undated = 0
        for requirement in sorted(self.model, key=parse.id_key):
            if requirement in claimed or not self._live(requirement):
                continue
            date = as_date(self.model[requirement].get("created"))
            if date is None:
                undated += 1
                continue
            area = self.model[requirement].get("area", "?")
            entry = buckets.setdefault(self.rules.period_of(date), {})
            entry[area] = entry.get(area, 0) + 1
        if buckets:
            lines += [f"| {self.rules.period} | arrived unclaimed | areas |", "|---|---|---|"]
            for label in sorted(buckets):
                areas = buckets[label]
                named = ", ".join(f"{area} {count:d}" for area, count in sorted(areas.items()))
                lines.append(f"| {label} | {sum(areas.values()):d} | {named} |")
            lines.append("")
        else:
            lines += ["Nothing arrived unclaimed in any dated period.", ""]
        if undated:
            lines += [
                (
                    f"{undated:d} of them carry no `created` date and fall in no period. "
                    "`srs-dd/spec dates` writes one from the history."
                ),
                "",
            ]
        return lines

    # srs-end: FR-GND-230
    # srs-end: INV-GND-030

    def _unclaimed(self) -> list[str]:
        """Every requirement no bet stands on something, heaviest first."""
        lines = ["## Requirements resting on no hypothesis", ""]
        if self.model is None:
            return [
                *lines,
                "The requirement model could not be read, so this list is",
                "not a list of none.",
                "",
            ]
        claimed = self.records.claimed()
        standing = [requirement for requirement in sorted(self.model, key=parse.id_key) if self._live(requirement)]
        rows = []
        for requirement in standing:
            if requirement in claimed:
                continue
            # implements: FR-GND-220
            # Filtered here, not in the model: the viewer owes every incoming link to whoever
            # asks, but a requirement nobody kept stands on nothing.
            links = len(
                [1 for _field, other in self.incoming.get(requirement, []) if other in self.model and self._live(other)]
            )
            files = len(self.model[requirement].get("code", []))
            rows.append((links + files, links, files, requirement))
            # srs-end: FR-GND-220
        lines += [
            f"{len(rows):d} of {len(standing):d} requirements. Weight is what stands on them: how many",
            "requirements link to them, plus how many files their `code` field names.",
            "",
        ]
        if rows:
            lines += ["| Requirement | Incoming | Code files | Weight |", "|---|---|---|---|"]
            for weight, links, files, requirement in sorted(rows, key=lambda row: (-row[0], row[3])):
                lines.append(f"| {requirement} | {links:d} | {files:d} | {weight:d} |")
            lines.append("")
        return lines

    # implements: FR-GND-220, FR-GND-230
    def _live(self, requirement: str) -> bool:
        """Whether a requirement of the model has not been cancelled."""
        return (self.model or {}).get(requirement, {}).get("status") not in CANCELLED

    # srs-end: FR-GND-220, FR-GND-230


# srs-end: FR-GND-130, FR-GND-220, FR-GND-240, FR-GND-260, CON-GND-020


# implements: IF-SPEC-050, INV-SPEC-130
# The published set, copied from the Published pages table of the specification's standard; a
# suite holds this copy to it. OWN is this page's place in the set: a page is not linked to
# itself, and a caller that names it has made a mistake worth hearing about.
PAGES = (
    ("index.html", "the specification"),
    ("arch.html", "the architecture document"),
    ("grounds.html", "the grounds dashboard"),
)
OWN = "grounds.html"
# srs-end: IF-SPEC-050, INV-SPEC-130

# implements: FR-GND-580
# The dashboard as a page. Its own stylesheet and its own translator: the layers are installed
# one without the other, so neither reaches into the other's tools for either.
STYLE = """
:root { --bg: #ffffff; --fg: #1a1d21; --muted: #6b7280; --line: #e2e5e9; --panel: #f7f8fa; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #15171a; --fg: #e8eaed; --muted: #9aa0a6; --line: #2b2f34; --panel: #1c1f23; }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.6 -apple-system,
       BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
main { max-width: 56rem; margin: 0 auto; padding: 2rem 1rem 4rem; }
nav.pages { font-size: .9rem; margin-bottom: 1.4rem; }
nav.pages a { color: #2c5fd0; }
nav.pages span { color: var(--muted); padding: 0 .4rem; }
h1 { font-size: 1.9rem; margin: 0 0 .4rem; }
h2 { font-size: 1.3rem; margin: 2.2rem 0 .6rem; padding-bottom: .3rem;
     border-bottom: 1px solid var(--line); }
h3 { font-size: 1.05rem; margin: 1.6rem 0 .4rem; }
p { margin: .5rem 0; }
code { font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
       background: var(--panel); border: 1px solid var(--line); border-radius: 3px;
       padding: 0 .25rem; }
em { color: var(--muted); font-style: normal; }
table { border-collapse: collapse; margin: .8rem 0; font-size: .95rem; width: 100%; }
th, td { border: 1px solid var(--line); padding: .35rem .6rem; text-align: left;
         vertical-align: top; }
th { background: var(--panel); font-weight: 600; }
"""

# The skeleton the body is put inside. Two tokens rather than formatting, so
# that the stylesheet's own braces are nobody's placeholders.
PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Grounds</title>
<style>__STYLE__</style>
</head>
<body>
<main>
__BODY__
</main>
</body>
</html>
"""

# The spans this dashboard writes. Underscores only at a word boundary, so a path outside
# backticks is not read as emphasis.
RE_SPAN = re.compile(r"\*\*(.+?)\*\*|`(.+?)`|(?<![\w])_(.+?)_(?![\w])")

RE_HEAD = re.compile(r"^(#{1,3}) (.+)$")


# implements: INV-SPEC-130
class Links:
    """The pages published beside this one: which a caller named, and what they are refused for."""

    def __init__(self, named: list[str] | None = None) -> None:
        """The pages a caller named, in the published set's own order."""
        self.named = named or []

    def __repr__(self) -> str:
        """What this page will link, which is what a lab asserts on."""
        return f"Links({self.named})"

    @classmethod
    def read(cls, value: str) -> tuple[Links | None, str]:
        """The names a caller gave, or a sentence saying what is wrong with them."""
        named: list[str] = []
        known = dict(PAGES)
        for name in (part.strip() for part in value.split(",")):
            if not name:
                continue
            if name == OWN:
                return None, f"{name} is this page itself; name the pages beside it"
            if name not in known:
                beside = ", ".join(name for name, _label in PAGES if name != OWN)
                return None, f"{name} is not one of the published pages: {beside}"
            if name not in named:
                named.append(name)
        return cls(named), ""

    def nav(self) -> str:
        """The links to the other pages of the set, in the set's own order.

        Exactly what the caller named: nothing where it named nothing, and no
        page that is not in the set.
        """
        held = [(name, label) for name, label in PAGES if name in self.named]
        if not held:
            return ""
        parts = []
        for index, (name, label) in enumerate(held):
            if index:
                parts.append("<span>·</span>")
            parts.append(f'<a href="{escaped(name)}">{escaped(label)}</a>')
        return '<nav class="pages">{}</nav>'.format("".join(parts))


# srs-end: INV-SPEC-130


def escaped(text: str) -> str:
    """Text with the three characters that would be read as markup turned back into text."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Page:
    """The dashboard as one page: its own translator, since the markdown is this layer's own output.

    The grammar is closed — three heading levels, paragraphs and tables — and
    the state is the page while it is being built, which is what made this a
    function with three closures over it.
    """

    def __init__(self, links: Links | None = None) -> None:
        """A page linking the pages that caller named."""
        self.links = links if links is not None else Links()
        self.body: list[str] = []
        self.paragraph: list[str] = []
        self.in_table = False

    def __repr__(self) -> str:
        """How much has been written, which is what a lab asserts on."""
        return f"Page(blocks={len(self.body)})"

    def of(self, dashboard: str) -> str:
        """That dashboard as one self-contained page."""
        for line in dashboard.split("\n"):
            self._line(line.strip())
        self._flush()
        self._close()
        return PAGE.replace("__STYLE__", STYLE).replace("__BODY__", self.links.nav() + "\n" + "\n".join(self.body))

    def _line(self, stripped: str) -> None:
        """One line of the dashboard, in whichever block it belongs to."""
        if stripped.startswith("|"):
            self._row(stripped)
            return
        self._close()
        if not stripped:
            self._flush()
            return
        heading = RE_HEAD.match(stripped)
        if heading:
            self._flush()
            level = len(heading.group(1))
            self.body.append(f"<h{level:d}>{self.spans(heading.group(2))}</h{level:d}>")
            return
        self.paragraph.append(stripped)

    def _row(self, stripped: str) -> None:
        """One row of a table, which opens the table where none is open."""
        self._flush()
        row = self.cells(stripped)
        if all(set(cell) <= set("-: ") and cell for cell in row):
            return  # the rule under the heads, which HTML draws itself
        if not self.in_table:
            heads = "".join(f"<th>{self.spans(cell)}</th>" for cell in row)
            self.body.append(f"<table><thead><tr>{heads}</tr></thead><tbody>")
            self.in_table = True
            return
        filled = "".join(f"<td>{self.spans(cell)}</td>" for cell in row)
        self.body.append(f"<tr>{filled}</tr>")

    def _flush(self) -> None:
        """The paragraph collected so far, written out as one."""
        if self.paragraph:
            self.body.append(f"<p>{self.spans(' '.join(self.paragraph))}</p>")
            del self.paragraph[:]

    def _close(self) -> None:
        """The table that was open, closed."""
        if self.in_table:
            self.body.append("</tbody></table>")
            self.in_table = False

    @staticmethod
    def cells(line: str) -> list[str]:
        """The cells of one markdown table row."""
        return [cell.strip() for cell in line.strip().strip("|").split("|")]

    @staticmethod
    def spans(text: str) -> str:
        """One line's bold, code and emphasis, with everything else escaped."""
        out, last = [], 0
        for match in RE_SPAN.finditer(text):
            out.append(escaped(text[last : match.start()]))
            bold, code, emphasis = match.groups()
            if bold is not None:
                out.append(f"<strong>{escaped(bold)}</strong>")
            elif code is not None:
                out.append(f"<code>{escaped(code)}</code>")
            else:
                out.append(f"<em>{escaped(emphasis)}</em>")
            last = match.end()
        out.append(escaped(text[last:]))
        return "".join(out)


# srs-end: FR-GND-580


# implements: FR-GND-310
class Blast:
    """What the requirements behind a set of files are standing on.

    By the specification file they are written in and by their `code` and
    `tests` entries — the second being what a commit usually touches. Quiet
    where nothing is staked, since the hook runs on every commit.
    """

    def __init__(self, records: Records, model: dict | None = None) -> None:
        """A reading of those records against that model."""
        self.records = records
        self.model = model

    def __repr__(self) -> str:
        """What is being read, which is what a lab asserts on."""
        return f"Blast({self.records!r})"

    def of(self, paths: list[str]) -> tuple[str, str, int]:
        """What the requirements behind those paths rest on, as a person reads it."""
        if self.model is None:
            return "", "", 0
        behind = self._behind(paths)
        if not behind:
            return "", "", 0
        lines: list[str] = []
        for bet in self.records.of_kind("B"):
            if not bet.active or bet.fields.get("requirement") not in behind:
                continue
            named = []
            for name in bet.grounds():
                record = self.records.get(name)
                status = (record.status or "?") if record is not None else "not in the register"
                named.append(f"{name} ({status})")
            if not lines:
                lines.append("")
                lines.append("What this commit touches is staked on:")
            lines.append(f"  {bet.fields['requirement']} — {bet.id} rests on {', '.join(named) or 'nothing named'}")
        return "\n".join(lines), "", 0

    def _behind(self, paths: list[str]) -> set:
        """The requirements any of those files belongs to, by every path a requirement names."""
        wanted = {os.path.normpath(path) for path in paths}
        behind = set()
        for record in (self.model or {}).values():
            named = [record.get("path", ""), *(record.get("code") or []), *(record.get("tests") or [])]
            if wanted & {os.path.normpath(path) for path in named if path}:
                behind.add(record["id"])
        return behind


# srs-end: FR-GND-310


# implements: FR-GND-010, FR-GND-120, IF-GND-020
class Grounds:
    """The register as a caller asks for it: the three readings, each with its own exit code.

    Every one of them answers with what a caller redirects, what belongs
    beside it, and the number the run ends on. A project that keeps no
    register is a call that could not run rather than one that failed.
    """

    def __init__(self, register: Register | None = None) -> None:
        """The readings of that register, or of the one this package is installed in."""
        self.register = register if register is not None else Register()

    def __repr__(self) -> str:
        """The register being read."""
        return f"Grounds({self.register.grounds})"

    @staticmethod
    def _absent() -> tuple[str, str, int]:
        """The refusal where this project keeps no register at all."""
        return "", "no grounds/ directory here — this project carries no register, and there is nothing to check.", 2

    def citations(self, wanted: list[str]) -> tuple[str, str, int]:
        """The records asked for, named as a person is told them."""
        if not self.register.present:
            return self._absent()
        # A citation reads the records and nothing else: the configuration
        # prices findings, and a citation is not one.
        return Records.read(self.register).cite(wanted)

    def staked(self, paths: list[str]) -> tuple[str, str, int]:
        """What the requirements behind these files are standing on."""
        if not self.register.present:
            return self._absent()
        try:
            reading = self._read()
        except ConfigurationError as exc:
            return "", str(exc), 2
        records, _rules, model, _incoming, _model_error, _findings = reading
        return Blast(records, model).of(paths)

    def report(
        self,
        *,
        write: bool = True,
        strict: bool = False,
        html: bool = False,
        link: str | None = None,
    ) -> tuple[str, str, int]:
        """What the register says of itself: the findings, and either the dashboard rewritten or the page printed.

        The page is what a caller redirects on its own, which is the whole
        reason this reading has ever written to two streams: redirected, it
        has to be the file and nothing else.
        """
        if not self.register.present:
            return self._absent()
        links, refusal = self._links(html=html, link=link)
        if refusal is not None:
            return refusal
        try:
            records, rules, model, incoming, model_error, findings = self._read()
        except ConfigurationError as exc:
            return "", str(exc), 2
        Audit(records, rules, findings, model, model_error).judge(self.register)
        dashboard = Dashboard(records, rules, model, incoming)
        if html:
            return self._page(dashboard, links, findings, strict=strict)
        return self._written(dashboard, findings, strict=strict, write=write)

    @staticmethod
    def _said(findings: Findings) -> list[str]:
        """What the reading found, each line prefixed with what it is worth to the run."""
        said = [f"report: {line}" for line in findings.reports]
        said += [f"warning: {line}" for line in findings.warnings]
        said += [f"error: {line}" for line in findings.errors]
        return said

    # implements: INV-SPEC-130
    @staticmethod
    def _links(*, html: bool, link: str | None) -> tuple[Links, tuple[str, str, int] | None]:
        """The pages this page will link, or the refusal the caller gets instead."""
        if link is None:
            return Links(), None
        if not link:
            beside = ", ".join(name for name, _label in PAGES if name != OWN)
            return Links(), ("", f"--link needs the page(s) to link: {beside}", 2)
        named, problem = Links.read(link)
        if problem:
            return Links(), ("", problem, 2)
        if not html:
            return Links(), ("", "--link belongs to --html: the dashboard's markdown links nothing", 2)
        return named or Links(), None

    # srs-end: INV-SPEC-130

    # implements: FR-GND-580
    def _page(self, dashboard: Dashboard, links: Links, findings: Findings, *, strict: bool) -> tuple[str, str, int]:
        """The dashboard as a page, or the findings alone where the register does not hold together."""
        records, said = dashboard.records, self._said(findings)
        # A broken register produces no dashboard in either form.
        if findings.errors:
            said.append("")
            said.append(f"Records: {len(records):d}. Errors: {len(findings.errors):d}. Nothing printed.")
            return "", "\n".join(said), 1
        said.append("")
        said.append(
            f"Records: {len(records):d}. Errors: 0. Warnings: {len(findings.warnings):d}. "
            f"Page printed. (srs_grounds {__version__})"
        )
        code = 0
        if findings.warnings and strict:
            said.append(f"strict mode: {len(findings.warnings):d} warning(s) treated as errors.")
            code = 1
        return Page(links).of(dashboard.text()).rstrip("\n"), "\n".join(said), code

    # srs-end: FR-GND-580

    def _written(self, dashboard: Dashboard, findings: Findings, *, strict: bool, write: bool) -> tuple[str, str, int]:
        """The findings, with the dashboard rewritten where the register holds together."""
        records, said = dashboard.records, self._said(findings)
        wrote = ""
        if not findings.errors and write:
            self.register.dashboard.write_text(dashboard.text(), encoding="utf-8")
            wrote = " Dashboard rewritten: grounds/90-dashboard.md."
        said.append("")
        said.append(
            f"Records: {len(records):d}. Errors: {len(findings.errors):d}. "
            f"Warnings: {len(findings.warnings):d}.{wrote} (srs_grounds {__version__})"
        )
        if findings.errors:
            return "\n".join(said), "", 1
        if findings.warnings and strict:
            return "\n".join(said), f"strict mode: {len(findings.warnings):d} warning(s) treated as errors.", 1
        return "\n".join(said), "", 0

    def _read(self) -> tuple[Records, Rules, dict | None, dict | None, str | None, Findings]:
        """The register, its configuration and the model the findings are read against."""
        rules = Rules.load(self.register)
        findings = Findings(rules)
        records = Records.read(self.register, findings)
        model_json, model_error = read_model()
        model = incoming = None
        if model_json is not None:
            model = {record["id"]: record for record in model_json["requirements"]}
            incoming = model_json.get("incoming", {})
        return records, rules, model, incoming, model_error, findings


# srs-end: FR-GND-010, FR-GND-120, IF-GND-020


def read_model() -> tuple[dict | None, str | None]:
    """The requirement model, or nothing with the reason it could not be read.

    Through the module the engine publishes it from, whose shape the framework
    promises to keep stable; a specification that cannot be read at all is a
    sentence this reports rather than an exception it dies on (ADR-0092).
    """
    try:
        from srs_cli.read import view_model  # noqa: PLC0415 — read at the call, so a layer never dies on an import
    except ImportError:
        return None, "srs-dd/tools/srs_cli/read/view_model.py is not here"
    return view_model.Model.published()
