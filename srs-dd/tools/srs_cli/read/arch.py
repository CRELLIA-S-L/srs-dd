# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture layer as its checker reads it: the records, the code beside them, the rules over both.

A `Layer` is where one project keeps its architecture; `Records` are what is
written there and `Record` is one of them — a part, a move or a form. `Configuration`
is the project's own pricing of the rules and the policies it declares, `Findings`
what a reading collected, and `Code` what the files themselves say. The rules are
four objects over those — `RecordRules`, `DependencyRules`, `MoveRules` and
`ShapeRules` — `Audit` runs them in one order, `Map` is the file the run rewrites,
and `Arch` is the reading a caller asks for.

The layer read as a design rather than as a description is a second set: a
`Design` is what such a reading is computed from, and `Draft`, `Plan`, `Price`
and `Drivers` are the four of them — the cut nobody has written yet (`--draft`),
what moving to a design would cost (`--plan`), what a cut costs in links
(`--price`) and what most constrains it (`--drivers`). None of them checks
anything and none of them writes.

The requirement model comes from the engine's `view_model`, which publishes what
the framework promises to keep stable, so nothing here learns the requirement
format; a specification that cannot be read at all is a sentence rather than a
traceback, because an optional layer must not die on the mandatory one's
configuration (ADR-0092).

A module of the engine rather than a plugin, for the reason the specification's
checker is one: a plugin is not something another module imports, and what a
layer's command is made of is written against this reading (ADR-0090).
"""

# file implements: FR-ARCH-010, CON-ARCH-010
# file implements: NFR-SPEC-010, CON-SPEC-030

from __future__ import annotations

import ast
import datetime
import json
import os
import re
import subprocess
from functools import cached_property
from pathlib import Path, PurePosixPath

# implements: IF-ARCH-020
# The record shape is the one module of this package the architecture checker
# cannot do without, and a hand install copies files one at a time
# (docs/install.md). The sentence is raised rather than printed: a module of
# the engine says what it is missing, and what that costs the run — the third
# exit code, and the loader's own report of a plugin that would not load —
# belongs to whoever was called.
try:
    from srs_cli.read import parse
except ImportError as absent:
    raise ImportError(
        "srs-dd/tools/srs_cli/read/parse.py: missing — the architecture checker reads the record "
        "shape through it, and the two travel together. Copy the engine's package "
        "from the framework clone, or re-run tools/srs_init.py to refresh "
        "the tooling."
    ) from absent
# srs-end: IF-ARCH-020

# Re-exported: the number lives in the record shape (ADR-0021), the one module
# every checker — this one, the specification's and the register's — must have.
__version__ = parse.__version__

# The project this package is installed in.
ROOT = Path(__file__).resolve().parents[4]

# Files in arch/ that hold no records.
SKIP_FILES = {"README.md", "90-map.md"}

# Loose enough to catch a heading that meant to be a record and failed, so that
# the identifier rule can say so instead of passing it over in silence.
RE_HEADING = re.compile(
    r"^###\s+([A-Za-z][A-Za-z0-9]*-\d+(?:-[A-Za-z0-9]+)*)\s*(?:[—–-]\s*)?(.*)$"  # noqa: RUF001 — either dash
)
RE_ID = re.compile(rf"^E-{parse.NUMBER}$")  # implements: INV-SPEC-080
# implements: IF-ARCH-050
RE_MOVE = re.compile(rf"^M-{parse.NUMBER}$")
# srs-end: IF-ARCH-050
# implements: IF-ARCH-110
RE_SHAPE = re.compile(rf"^S-{parse.NUMBER}$")
# srs-end: IF-ARCH-110

# implements: IF-ARCH-120
# The layer's own three words for what a shape record names, so that a producer writing that file
# from Swift, Kotlin or Go has one word for each and not a translation of Python's.
SYMBOL_KINDS = ("type", "operation", "state")
# srs-end: IF-ARCH-120

REQUIRED_KEYS = ("status", "carries", "requirements")
STATUSES = ("proposed", "partial", "built", "superseded", "withdrawn")
CANCELLED = ("superseded", "withdrawn")
REALIZED = ("implemented", "partial")

# implements: FR-ARCH-330
# An obligation is closed where it is `implemented`, which is not what realized
# means: a `partial` requirement is the obligation still open, and reading it as
# realized made this rule say "flip the status" to a part whose work on that
# obligation had just begun.
CLOSED = ("implemented",)
# srs-end: FR-ARCH-330

# implements: FR-ARCH-310, FR-ARCH-340
# Designed and not built: it names where its files will be and owns none of them (ADR-0042).
DESIGNED = ("proposed",)
NOT_OWNING = CANCELLED + DESIGNED
# srs-end: FR-ARCH-310, FR-ARCH-340

# implements: FR-ARCH-315
# Partly built: every file of the part written and an obligation it carries
# still open. Outside `NOT_OWNING` deliberately, which is the whole of what
# the status buys — the part owns what it carries and is held to it, where a
# design owns nothing and is exempt from `carrier-missing` (ADR-0072).
PARTLY = ("partial",)
# A record that is not built by its own account: what `element-built` and
# `shape-built` read, since each says the record is the last thing still
# calling the part unfinished.
UNBUILT = DESIGNED + PARTLY
# srs-end: FR-ARCH-315

# implements: FR-ARCH-320
# Approved and unbuilt: what a cut is designed against.
APPROVED = ("deferred",)
# srs-end: FR-ARCH-320

# implements: IF-ARCH-050
# A move's keys and statuses; the two closed ones have left the model (ADR-0043).
MOVE_KEYS = ("status", "from", "to", "moves", "adr")
MOVE_STATUSES = ("planned", "moving", "done", "abandoned")
MOVE_CLOSED = ("done", "abandoned")
# srs-end: IF-ARCH-050

# implements: IF-ARCH-110
# A shape's keys. The three required are what every rule below reads: the part it is inside, the
# obligations it answers for, and the state it is in. The four optional ones are the form itself —
# the symbols, the operations, the state it owns and what it is composed of — and a shape that
# names none of them is still a design, which is what the grain exists for (ADR-0053).
SHAPE_REQUIRED = ("status", "inside", "requirements")
SHAPE_KEYS = (*SHAPE_REQUIRED, "names", "shape", "owns", "holds")
# srs-end: IF-ARCH-110

# implements: FR-ARCH-1025, FR-ARCH-1015
# What a write of this layer has to know about each kind, keyed by the letter
# its identifier opens with: the word a message names it by, every key the
# standard declares for it, which of those hold a list, the statuses it takes,
# and the parts its prose is cut into. The layer's own facts, declared here
# beside the ones its checker reads, because a write that spelled them a
# second time would be the copy that drifts (ADR-0106).
#
# A key outside these is not an error to the checker — that tolerance is how a
# later version adds one — and it is refused at a write all the same: the
# checker reads what somebody wrote, and a write puts the key there, so a
# misspelling the checker would carry forward is a misspelling this is the
# last chance to catch.
WRITTEN = {
    "E": {
        "named": "element",
        "required": REQUIRED_KEYS,
        "keys": (*REQUIRED_KEYS, "depends_on", "interface", "protects", "units", "decisions", "superseded_by"),
        "lists": ("carries", "requirements", "depends_on", "protects", "units", "decisions"),
        "statuses": STATUSES,
    },
    "M": {
        "named": "move",
        "required": MOVE_KEYS,
        "keys": MOVE_KEYS,
        "lists": ("from", "to", "moves"),
        "statuses": MOVE_STATUSES,
    },
    "S": {
        "named": "shape",
        "required": SHAPE_REQUIRED,
        "keys": SHAPE_KEYS,
        "lists": ("requirements", "names", "shape", "owns", "holds"),
        "statuses": STATUSES,
    },
}
# The two parts every record of this layer carries: what it is responsible
# for, and why it is this way. Named as the specification names its own, so
# that whoever has rewritten a requirement's rationale needs nothing new here.
PROSE_PARTS = ("statement", "rationale")
# srs-end: FR-ARCH-1025, FR-ARCH-1015

# implements: IF-ARCH-030
# Published names: a project writes them into arch/arch-config.json, so one is never renamed and
# never given to a different rule.
RULES = (
    "element-cancelled",
    "carrier-unclaimed",
    "requirement-uncarried",
    "element-empty",
    "dependency-undeclared",
    "element-cycle",
    "carrier-missing",
    "requirement-unassigned",
    "element-built",
    "move-complete",
    "move-orphan",
    "dependency-forbidden",
    "interface-bypassed",
    "protects-uncarried",
    "element-ungrounded",
    "dependency-upward",
    "import-forbidden",
    "carrier-contested",
    "dependency-unpermitted",
    "unit-absent",
    "unit-unclaimed",
    "link-undeclared",
    "requirement-unshaped",
    "requirement-undesigned",
    "shape-empty",
    "state-contested",
    "shape-cycle",
    "symbol-missing",
    "symbol-unclaimed",
    "shape-bypassed",
    "shape-built",
)
# srs-end: IF-ARCH-030

# `warn` fails a --strict run, `report` is printed and fails nothing, `off` is not printed at all.
SEVERITIES = ("warn", "report", "off")

# implements: FR-ARCH-320
# What a rule costs where the project has not said: a backlog is a note, not a warning.
# implements: FR-ARCH-710, FR-ARCH-720, FR-ARCH-730
# The facts about units usually come from a repository this one does not own, so a
# disagreement with them is a conversation between two teams and not a build to fail;
# a project whose own pipeline produces them knows better and can price them up.
# implements: FR-ARCH-940
# A type nobody claimed is the backlog of adopting the grain, and a backlog is a note.
DEFAULT_SEVERITY = {
    "requirement-unassigned": "report",
    "unit-absent": "report",
    "unit-unclaimed": "report",
    "link-undeclared": "report",
    "symbol-unclaimed": "report",
}
# srs-end: FR-ARCH-940
# srs-end: FR-ARCH-710, FR-ARCH-720, FR-ARCH-730
# srs-end: FR-ARCH-320

# implements: FR-ARCH-240
# How the `requirements` field is kept. `written` is the author's claim and the default;
# `derived` counts as carried what the element owns, and the record's key becomes optional.
MODES = ("written", "derived")
# srs-end: FR-ARCH-240

# The ranking a driver is read by: an interface or an invariant constrains
# structure by construction, so the type breaks a tie on incoming links.
DRIVER_WEIGHT = {"IF": 0, "INV": 1, "CON": 2, "NFR": 3, "FR": 4}

# A rename line git prints has three fields; an identifier with an area has three segments.
RENAME_PARTS = 3
AREA_PARTS = 3

# A type the ranking does not name sorts behind every type it does.
UNWEIGHTED = 9

# A link as the model publishes it: the field it was written under, and its source.
LINK_PARTS = 2

# How many requirements a reading of the drivers prints, which is also how many
# seed a proposed cut: a design is worked against a few of them.
LEADING = 10

# The gap a draft leaves between the records it proposes, as the standard asks of
# a hand-written one; and how many identifiers a price names before it says the rest.
STEP = 10
NAMED = 12


class SetupError(Exception):
    """Something the layer could not be read through at all: the third exit code, never the second.

    Raised rather than printed: a module of the engine says what it cannot read,
    and what that costs the run — the stream the sentence goes to and the code
    the process ends on — belongs to whoever was called.
    """


# implements: IF-DB-010
# The name the core catches this layer's refusal by, as the register publishes
# its own: the third exit code is the third wherever the configuration is.
MISCONFIGURED = SetupError
# srs-end: IF-DB-010


class Layer:
    """Where one project keeps its architecture: the directory, its side files, its map."""

    def __init__(self, root: Path | None = None) -> None:
        """The layer of that project, or of the one this package is installed in."""
        self.root = root if root is not None else ROOT

    def __repr__(self) -> str:
        """The directory, so a failure in a lab says which layer was being read."""
        return f"Layer({self.arch})"

    @property
    def arch(self) -> Path:
        """The directory the records are written in."""
        return self.root / "arch"

    @property
    def grounds(self) -> Path:
        """The register beside it, where the project keeps one."""
        return self.root / "grounds"

    @property
    def config(self) -> Path:
        """The project's own pricing of the rules and the policies it declares."""
        return self.arch / "arch-config.json"

    @property
    def edges(self) -> Path:
        """The dependencies the project computed for the languages this checker does not read."""
        return self.arch / "edges.json"

    # implements: IF-ARCH-100
    @property
    def units(self) -> Path:
        """The facts the project supplied about what it ships."""
        return self.arch / "units.json"

    # srs-end: IF-ARCH-100

    # implements: IF-ARCH-120
    @property
    def symbols(self) -> Path:
        """The facts the project supplied about what its files declare."""
        return self.arch / "symbols.json"

    # srs-end: IF-ARCH-120

    # implements: CON-ARCH-020
    @property
    def map(self) -> Path:
        """The one generated file of the layer."""
        return self.arch / "90-map.md"

    # srs-end: CON-ARCH-020

    # implements: CON-ARCH-040
    # What the project calls code, asked of the specification's own configuration rather than kept a
    # second time here: one list already answers that question for the two-way check.
    @property
    def spec_config(self) -> Path:
        """The specification's own configuration, for the one question this layer asks of it."""
        return self.root / "specs" / "srs-config.json"

    # srs-end: CON-ARCH-040

    @property
    def present(self) -> bool:
        """Whether this project keeps an architecture layer at all."""
        return self.arch.is_dir()

    # implements: FR-ARCH-010
    def files(self) -> list[tuple[Path, str]]:
        """Every record file in the layer, subdirectories included."""
        if not self.present:
            return []
        found = []
        for current, directories, names in os.walk(self.arch):
            directories.sort()
            for name in sorted(names):
                if not name.endswith(".md") or name in SKIP_FILES:
                    continue
                full = Path(current, name)
                found.append((full, full.relative_to(self.root).as_posix()))
        return sorted(found, key=lambda pair: pair[1])

    # srs-end: FR-ARCH-010

    def holds(self, path: str) -> bool:
        """Whether the repository has that path at all, as a record writes it."""
        return (self.root / path.rstrip("/")).exists()

    # implements: CON-ARCH-040
    def code_extensions(self) -> set | None:
        """The extensions this project calls code, or nothing where it says nothing.

        Unknown means every file this checker does not read itself counts as
        possibly declaring, which leaves the reading of unread code concluding
        nothing rather than concluding it wrongly.
        """
        try:
            raw = json.loads(self.spec_config.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        value = raw.get("code_extensions")
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            return None
        return set(value)

    # srs-end: CON-ARCH-040


# implements: FR-ARCH-090
class Configuration:
    """What each rule costs, as the project set it, how the requirements are kept, and the policies it declares."""

    def __init__(self, data: dict | None = None) -> None:
        """The settings as they were read, over the defaults the standard declares."""
        self.data = {
            "rules": {},
            "requirements": "written",
            "forbidden": [],
            "layers": [],
            "forbidden_imports": [],
            "only": [],
            **(data or {}),
        }

    def __repr__(self) -> str:
        """What was priced away from the default, which is what a lab asserts on."""
        return f"Configuration({self.data['rules']})"

    @classmethod
    def load(cls, layer: Layer) -> Configuration:
        """What this project wrote, or every default where it wrote nothing."""
        if not layer.config.exists():
            return cls()
        try:
            raw = json.loads(layer.config.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise SetupError(f"arch/arch-config.json: {exc}") from exc
        if not isinstance(raw, dict):
            raise SetupError("arch/arch-config.json: the top level must be a JSON object")
        return cls(
            {
                "rules": cls._priced(raw),
                "requirements": cls._mode(raw),
                "forbidden": cls._forbidden(raw),
                "layers": cls._order(raw),
                "forbidden_imports": cls._banned(raw),
                "only": cls._only(raw),
            }
        )

    @staticmethod
    def _priced(raw: dict) -> dict:
        """What this project does with each rule it named, checked against the published names."""
        rules = raw.get("rules", {})
        if not isinstance(rules, dict):
            raise SetupError("arch/arch-config.json: `rules` must be an object")
        for name, severity in rules.items():
            if name not in RULES:
                raise SetupError(
                    f"arch/arch-config.json: unknown rule {name!r} — this checker publishes {', '.join(RULES)}"
                )
            if severity not in SEVERITIES:
                raise SetupError(
                    f"arch/arch-config.json: rule {name!r} is {severity!r}, expected {'/'.join(SEVERITIES)}"
                )
        return rules

    # implements: FR-ARCH-240
    @staticmethod
    def _mode(raw: dict) -> str:
        """How the `requirements` field is kept: the author's claim, or derived from what a part owns."""
        mode = raw.get("requirements", "written")
        if mode not in MODES:
            raise SetupError(f"arch/arch-config.json: `requirements` is {mode!r}, expected {'/'.join(MODES)}")
        return mode

    # srs-end: FR-ARCH-240

    # implements: IF-ARCH-060, FR-ARCH-480
    # What the project forbids: two ends and the sentence its failure prints. An entry that
    # resolves to nothing reads as enforced and enforces nothing, so it is refused here.
    @staticmethod
    def _forbidden(raw: dict) -> list:
        """The dependencies the project says must not exist."""
        forbidden = raw.get("forbidden", [])
        if not isinstance(forbidden, list):
            raise SetupError("arch/arch-config.json: `forbidden` must be a JSON list")
        for index, entry in enumerate(forbidden):
            where = f"arch/arch-config.json: forbidden entry {index:d}"
            if not isinstance(entry, dict):
                raise SetupError(f"{where} must be an object with `from`, `to` and `why`")
            for key in ("from", "to", "why"):
                value = entry.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise SetupError(f"{where}: `{key}` must be text")
            if entry["from"] == "*" and entry["to"] == "*":
                raise SetupError(f"{where} forbids every dependency, which is a typo for one side or the other")
            for key in ("from", "to"):
                if entry[key] != "*" and not RE_ID.match(entry[key]):
                    raise SetupError(f"{where}: `{key}` is {entry[key]!r}, expected an element identifier or *")
        return forbidden

    # srs-end: IF-ARCH-060, FR-ARCH-480

    # implements: IF-ARCH-070, FR-ARCH-600
    # The order of the cut, top down: the first group may lean on every other and the last on
    # none. A part named in two groups has no place in it — every edge touching that part would
    # be judged both ways — so the order is refused here rather than read as policy.
    @staticmethod
    def _order(raw: dict) -> list:
        """The groups of the declared order, top down."""
        layers = raw.get("layers", [])
        if not isinstance(layers, list) or not all(isinstance(group, list) for group in layers):
            raise SetupError("arch/arch-config.json: `layers` must be a JSON list of groups")
        placed: dict[str, int] = {}
        for index, group in enumerate(layers):
            for value in group:
                if not isinstance(value, str) or not RE_ID.match(value):
                    raise SetupError(
                        f"arch/arch-config.json: layers group {index:d} holds {value!r}, expected an element identifier"
                    )
                if value in placed:
                    raise SetupError(
                        f"arch/arch-config.json: {value} is in groups {placed[value]:d} and {index:d}, "
                        "so the order does not say where it stands"
                    )
                placed[value] = index
        return layers

    # srs-end: IF-ARCH-070, FR-ARCH-600

    # implements: IF-ARCH-080, FR-ARCH-620
    # What a part may not import: the part, the module and the sentence its failure prints. The
    # far end is outside this system, so `depends_on` has nothing to name and the policy lives
    # here beside the forbidden pairs.
    @staticmethod
    def _banned(raw: dict) -> list:
        """The modules a part may not import."""
        banned = raw.get("forbidden_imports", [])
        if not isinstance(banned, list):
            raise SetupError("arch/arch-config.json: `forbidden_imports` must be a JSON list")
        for index, entry in enumerate(banned):
            where = f"arch/arch-config.json: forbidden_imports entry {index:d}"
            if not isinstance(entry, dict):
                raise SetupError(f"{where} must be an object with `in`, `module` and `why`")
            for key in ("in", "module", "why"):
                value = entry.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise SetupError(f"{where}: `{key}` must be text")
            if not RE_ID.match(entry["in"]):
                raise SetupError(f"{where}: `in` is {entry['in']!r}, expected an element identifier")
        return banned

    # srs-end: IF-ARCH-080, FR-ARCH-620

    # implements: IF-ARCH-090, FR-ARCH-690
    # Who may reach a part, said once instead of as a prohibition per other part. An empty `from`
    # says nobody may, which is a prohibition with a wildcard and not an allow-list, so it is a
    # typo for the other form and is refused here.
    @staticmethod
    def _only(raw: dict) -> list:
        """Who may reach a part, where the project said only a few may."""
        only = raw.get("only", [])
        if not isinstance(only, list):
            raise SetupError("arch/arch-config.json: `only` must be a JSON list")
        for index, entry in enumerate(only):
            where = f"arch/arch-config.json: only entry {index:d}"
            if not isinstance(entry, dict):
                raise SetupError(f"{where} must be an object with `to`, `from` and `why`")
            for key in ("to", "why"):
                value = entry.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise SetupError(f"{where}: `{key}` must be text")
            if not RE_ID.match(entry["to"]):
                raise SetupError(f"{where}: `to` is {entry['to']!r}, expected an element identifier")
            reachers = entry.get("from")
            if not isinstance(reachers, list) or not reachers:
                raise SetupError(
                    f"{where}: `from` must be a non-empty list of element identifiers — an empty "
                    "one says no part may reach it, which is a prohibition"
                )
            for value in reachers:
                if not isinstance(value, str) or not RE_ID.match(value):
                    raise SetupError(f"{where}: `from` holds {value!r}, expected an element identifier")
        return only

    # srs-end: IF-ARCH-090, FR-ARCH-690

    @property
    def derived(self) -> bool:
        """Whether what a part carries is computed from what it owns rather than written down."""
        return self.data["requirements"] == "derived"

    @property
    def forbidden(self) -> list:
        """The dependencies the project forbids."""
        return self.data["forbidden"]

    @property
    def layers(self) -> list:
        """The groups of the declared order."""
        return self.data["layers"]

    @property
    def forbidden_imports(self) -> list:
        """The modules a part may not import."""
        return self.data["forbidden_imports"]

    @property
    def only(self) -> list:
        """Who may reach a part, where the project said."""
        return self.data["only"]

    def severity_of(self, rule: str) -> str:
        """What this project does with that rule's findings, or what the rule costs where it has not said."""
        return self.data["rules"].get(rule, DEFAULT_SEVERITY.get(rule, "warn"))

    # implements: FR-ARCH-650
    def placed(self) -> dict:
        """Which group of the declared order each element stands in, by its number in the file."""
        return {element: index for index, group in enumerate(self.layers) for element in group}

    # srs-end: FR-ARCH-650


# srs-end: FR-ARCH-090


# implements: FR-CI-290
# What the gate asks before it runs this layer's checker.
def kept(root: Path | None = None) -> bool:
    """Whether this project keeps an architecture layer: the directory beside the specification, configured or not."""
    return Layer(root).present


# srs-end: FR-CI-290


# implements: FR-VIEW-480
# As the register answers the same question: the fallback a key takes stays in
# the module that declares it, and the caller prints what came back.
def settings(root: Path | None = None) -> dict:
    """What this project's architecture layer is configured with, or nothing where it keeps none.

    Kept or not is the directory beside the specification, as it is for the
    register: a layer kept with no configuration of its own still answers with
    the fallbacks this format declares.
    """
    layer = Layer(root)
    if not layer.present:
        return {}
    return Configuration.load(layer).data


# srs-end: FR-VIEW-480


class Findings:
    """What one reading of the layer found: the errors, the warnings and the notes."""

    errors: list[str]
    warnings: list[str]
    reports: list[str]

    def __init__(self, configuration: Configuration) -> None:
        """A reading pricing its tunable findings the way this project asked."""
        self.configuration = configuration
        self.errors = []
        self.warnings = []
        self.reports = []

    def __repr__(self) -> str:
        """How much of each, which is what a lab asserts on."""
        return f"Findings(errors={len(self.errors)}, warnings={len(self.warnings)}, notes={len(self.reports)})"

    def error(self, text: str) -> None:
        """A breach the project cannot price away."""
        self.errors.append(text)

    def note(self, text: str) -> None:
        """Something said out loud that fails nothing."""
        self.reports.append(text)

    # implements: FR-ARCH-090
    def rule(self, rule: str, text: str) -> None:
        """One rule's finding, where the price the project set sends it."""
        severity = self.configuration.severity_of(rule)
        if severity == "off":
            return
        (self.warnings if severity == "warn" else self.reports).append(text)

    # srs-end: FR-ARCH-090


class Facts:
    """What a project supplied about itself, with the life its producer gave the reading.

    `facts` are nothing where there are none to use, which is both an absent
    file and one whose own stated life has run out: facts taken together are
    one reading of the system, and half a stale reading is not a fresher one.
    """

    where = "arch/facts.json"

    def __init__(self, raw: dict) -> None:
        """The reading that file holds: where it came from, when, and how long it stays true.

        The day comes out twice: as a date to compare, and as the file wrote it,
        which is what a sentence about those facts quotes back.
        """
        self.written = raw["taken"]
        self.source = raw["source"]
        self.taken = self._taken(raw)

    def __repr__(self) -> str:
        """Where the facts came from and when, which is what a lab asserts on."""
        return f"{type(self).__name__}({self.source}, {self.taken.isoformat()})"

    @classmethod
    def _text(cls, raw: dict, key: str, where: str) -> str:
        """One value the file has to carry as text."""
        value = raw.get(key)
        if not isinstance(value, str) or not value.strip():
            raise SetupError(f"{where}: `{key}` must be text")
        return value

    @classmethod
    def _taken(cls, raw: dict) -> datetime.date:
        """The day the reading was taken."""
        try:
            return datetime.date(*[int(part) for part in raw["taken"].split("-")])
        except (TypeError, ValueError) as exc:
            raise SetupError(f"{cls.where}: `taken` is {raw['taken']!r}, expected a date as YYYY-MM-DD") from exc

    @classmethod
    def _life(cls, raw: dict) -> int | None:
        """How long the producer says the reading stays true."""
        life = raw.get("life")
        if life is not None and (isinstance(life, bool) or not isinstance(life, int) or life < 0):
            raise SetupError(f"{cls.where}: `life` is {life!r}, expected a whole number of days")
        return life

    @classmethod
    def _read(cls, path: Path) -> dict | None:
        """The file as JSON, or nothing where the project supplied none."""
        if not path.exists():
            return None
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise SetupError(f"{cls.where}: {exc}") from exc
        if not isinstance(raw, dict):
            raise SetupError(f"{cls.where}: the top level must be a JSON object")
        for key in ("taken", "source"):
            cls._text(raw, key, cls.where)
        return raw

    def stale(self, today: datetime.date | None, what: str) -> str | None:
        """What the run has to say where the reading's own life has run out.

        A run that used nothing must not look like one that found nothing, the
        point the standard makes about reading the code.
        """
        if self.life is None:
            return None
        age = ((today or datetime.date.today()) - self.taken).days  # noqa: DTZ011 — the local day of whoever runs it
        if age <= self.life:
            return None
        return (
            f"the facts in {self.where}, taken from {self.source} on {self.written}, are "
            f"{age:d} days old and their producer says they stay true for {self.life:d}, so none of "
            f"them was used: {what}"
        )


# implements: IF-ARCH-100, FR-ARCH-750, FR-ARCH-740
class Units(Facts):
    """The facts the project supplied about its units: what it ships and what links what."""

    where = "arch/units.json"

    def __init__(self, raw: dict) -> None:
        """The units and the links that file holds, in the order the file is validated in."""
        super().__init__(raw)
        self.units = self._names(raw)
        self.links = self._links(raw)
        self.life = self._life(raw)

    @classmethod
    def read(cls, layer: Layer, today: datetime.date | None = None) -> tuple[Units | None, str | None]:
        """The facts to use, and what the run has to say where there are none.

        A shape this cannot read is a setup fault and is raised, not reported:
        nothing about the cut can be concluded from it either way.
        """
        raw = cls._read(layer.units)
        if raw is None:
            return None, None
        facts = cls(raw)
        note = facts.stale(today, "nothing here was compared with the units")
        return (None, note) if note else (facts, None)

    @classmethod
    def _names(cls, raw: dict) -> list[str]:
        """The units the project says it ships."""
        names = raw.get("units")
        if not isinstance(names, list) or any(not isinstance(name, str) or not name.strip() for name in names):
            raise SetupError(f"{cls.where}: `units` must be a JSON list of names")
        return sorted(set(names))

    @classmethod
    def _links(cls, raw: dict) -> list[tuple[str, str]]:
        """What the facts say links what."""
        links = raw.get("links", [])
        if not isinstance(links, list):
            raise SetupError(f"{cls.where}: `links` must be a JSON list")
        pairs = []
        for index, link in enumerate(links):
            where = f"{cls.where}: link {index:d}"
            if not isinstance(link, dict):
                raise SetupError(f"{where} must be an object with `from` and `to`")
            for key in ("from", "to"):
                cls._text(link, key, where)
            pairs.append((link["from"], link["to"]))
        return pairs


# srs-end: IF-ARCH-100, FR-ARCH-750, FR-ARCH-740


# implements: IF-ARCH-120, FR-ARCH-980
class Symbols(Facts):
    """The facts the project supplied about its symbols: what its files declare and what reaches what.

    Read exactly as the facts about units are, and for the same reasons.
    """

    where = "arch/symbols.json"

    def __init__(self, raw: dict) -> None:
        """The declarations and the crossings that file holds, in the order the file is validated in."""
        super().__init__(raw)
        self.symbols = self._declared(raw)
        self.entries = self._crossings(raw)
        self.life = self._life(raw)

    @classmethod
    def read(cls, layer: Layer, today: datetime.date | None = None) -> tuple[Symbols | None, str | None]:
        """The facts to use, and what the run has to say where there are none."""
        raw = cls._read(layer.symbols)
        if raw is None:
            return None, None
        facts = cls(raw)
        note = facts.stale(today, "no form here was compared with a symbol that file holds")
        return (None, note) if note else (facts, None)

    @classmethod
    def _declared(cls, raw: dict) -> list[dict]:
        """Every symbol the file says a part declares."""
        declared = raw.get("symbols")
        if not isinstance(declared, list):
            raise SetupError(f"{cls.where}: `symbols` must be a JSON list")
        symbols = []
        for index, item in enumerate(declared):
            where = f"{cls.where}: symbol {index:d}"
            if not isinstance(item, dict):
                raise SetupError(f"{where} must be an object with `name`, `kind` and `path`")
            for key in ("name", "path"):
                cls._text(item, key, where)
            if item.get("kind") not in SYMBOL_KINDS:
                raise SetupError(f"{where}: `kind` is {item.get('kind')!r}, expected one of {', '.join(SYMBOL_KINDS)}")
            operations = item.get("operations", [])
            if not isinstance(operations, list) or any(
                not isinstance(name, str) or not name.strip() for name in operations
            ):
                raise SetupError(f"{where}: `operations` must be a JSON list of names")
            symbols.append(
                {
                    "name": item["name"],
                    "kind": item["kind"],
                    "path": item["path"],
                    "operations": sorted(set(operations)),
                }
            )
        return symbols

    @classmethod
    def _crossings(cls, raw: dict) -> list[dict]:
        """Every name the file says one part reaches on another."""
        crossings = raw.get("entries", [])
        if not isinstance(crossings, list):
            raise SetupError(f"{cls.where}: `entries` must be a JSON list")
        entries = []
        for index, item in enumerate(crossings):
            where = f"{cls.where}: entry {index:d}"
            if not isinstance(item, dict):
                raise SetupError(f"{where} must be an object with `from`, `symbol` and `by`")
            for key in ("from", "symbol", "by"):
                cls._text(item, key, where)
            entries.append({"from": item["from"], "symbol": item["symbol"], "by": item["by"]})
        return entries


# srs-end: IF-ARCH-120, FR-ARCH-980


# implements: IF-ARCH-040
def read_edges(layer: Layer) -> list[tuple[str, str, str]]:
    """The edges the project computed, as [(from, to, via)]; no file means no edges.

    A shape this cannot read is a setup fault, not a finding, and an end that is
    an element identifier is refused — the file names files.
    """
    if not layer.edges.exists():
        return []
    where_file = "arch/edges.json"
    try:
        raw = json.loads(layer.edges.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SetupError(f"{where_file}: {exc}") from exc
    if not isinstance(raw, list):
        raise SetupError(f"{where_file}: the top level must be a JSON list")
    edges = []
    for index, entry in enumerate(raw):
        where = f"{where_file}: entry {index:d}"
        if not isinstance(entry, dict):
            raise SetupError(f"{where} must be an object with `from` and `to`")
        ends = []
        for key in ("from", "to"):
            value = entry.get(key)
            if not isinstance(value, str) or not value:
                raise SetupError(f"{where}: `{key}` must be a repository-relative file path")
            if RE_ID.match(value):
                raise SetupError(
                    f"{where}: `{key}` is {value} — the file names files, not elements; a part "
                    "depending on a part is written in `depends_on`"
                )
            ends.append(value.rstrip("/"))
        via = entry.get("via", "")
        if not isinstance(via, str):
            raise SetupError(f"{where}: `via` must be text")
        edges.append((ends[0], ends[1], via))
    return edges


# srs-end: IF-ARCH-040


def as_list(value: object) -> list:
    """A bracketed list as the parser left it, or a single value as a list of one."""
    if isinstance(value, list):
        return value
    if value is None or value == "":
        return []
    return [value]


class Record:
    """One record of the layer: a part, a move or a form, and what it declares.

    A wrapper rather than the parsed entry itself, because which of the three a
    record is is this layer's reading of the identifier, and the entry belongs
    to every checker that reads a block.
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
    def body(self) -> list[str]:
        """Everything written under the record, as the lines of it."""
        return self.entry.body

    def listed(self, key: str) -> list:
        """One field as the list of names it is read as."""
        return as_list(self.fields.get(key))

    @property
    def status(self) -> str | None:
        """The status it carries, or nothing where it carries none."""
        value = self.fields.get("status")
        return value if isinstance(value, str) else None

    @property
    def cancelled(self) -> bool:
        """Whether the record has been dissolved or superseded."""
        return self.status in CANCELLED

    @property
    def designed(self) -> bool:
        """Whether it is a design: it names where its files will be and owns none of them."""
        return self.status in DESIGNED

    @property
    def owning(self) -> bool:
        """Whether it owns the files it carries today."""
        return self.status not in NOT_OWNING

    @property
    def unbuilt(self) -> bool:
        """Whether the record itself says the part is not finished."""
        return self.status in UNBUILT

    @property
    def interface(self) -> str:
        """How the part says it is reached from outside, or nothing where it says nothing."""
        value = self.fields.get("interface")
        return value if isinstance(value, str) else ""

    @property
    def carries(self) -> list:
        """The paths the record claims, as written."""
        return self.listed("carries")

    @property
    def requirements(self) -> list:
        """The obligations the record names, which under `derived` may be none."""
        return self.listed("requirements")

    @property
    def depends_on(self) -> list:
        """The parts this one declares it leans on, as written."""
        return self.listed("depends_on")

    @property
    def inside(self) -> list:
        """The part a form is inside; exactly one, which a rule holds it to."""
        return self.listed("inside")

    @property
    def holds(self) -> list:
        """The forms a form is composed of."""
        return self.listed("holds")

    @property
    def names(self) -> list:
        """The symbols a form says its part declares."""
        return self.listed("names")

    @property
    def shape(self) -> list:
        """The operations a form may be entered by."""
        return self.listed("shape")

    @property
    def owns(self) -> list:
        """The state a form owns."""
        return self.listed("owns")

    def symbols_named(self) -> list:
        """The symbols one form record names, both the names it is and the state it owns."""
        return self.names + self.owns

    # implements: CON-ARCH-040
    def files(self, layer: Layer) -> list[str]:
        """Every file this record claims, a directory in `carries` standing for everything under it."""
        found = []
        for path in self.carries:
            full = layer.root / path
            if full.is_file():
                found.append(path)
            elif full.is_dir():
                for current, directories, names in os.walk(full):
                    directories[:] = [name for name in directories if not name.startswith(".")]
                    found.extend(Path(current, name).relative_to(layer.root).as_posix() for name in sorted(names))
        return found

    # srs-end: CON-ARCH-040

    # implements: FR-ARCH-270
    def citation(self) -> str:
        """The form an element is named in to a person — the one the viewer prints for a requirement."""
        return f"{self.id} — {self.title} ({self.status or '?'})"

    # srs-end: FR-ARCH-270


# implements: FR-ARCH-060
def owner_of(path: str, carried: object) -> str | None:
    """The carrier that covers a path: the path itself, or a directory above it, which owns what is under it."""
    if path in carried:
        return path
    parts = path.split("/")
    for depth in range(len(parts) - 1, 0, -1):
        prefix = "/".join(parts[:depth])
        if prefix in carried:
            return prefix
    return None


# srs-end: FR-ARCH-060


# implements: FR-ARCH-260
def element_of(path: str, owners: dict) -> str | None:
    """The one element that carries a path, or nothing."""
    carrier = owner_of(path, owners)
    if carrier is None or len(owners[carrier]) != 1:
        return None
    return owners[carrier][0]


# srs-end: FR-ARCH-260


def spec_order(model: dict) -> object:
    """A sort key placing identifiers the way the specification does.

    By type, then by the area order the project declared, then by number.
    """
    types = list(model.get("types") or ())
    areas = list(model.get("areas") or ())

    def key(identifier: str) -> tuple:
        parts = identifier.split("-")
        kind, area = parts[0], parts[1] if len(parts) >= AREA_PARTS else ""
        number = parts[-1]
        return (
            types.index(kind) if kind in types else len(types),
            areas.index(area) if area in areas else len(areas),
            int(number) if number.isdigit() else 0,
            identifier,
        )

    return key


# implements: FR-ARCH-020, FR-ARCH-360, FR-ARCH-780
class Records:
    """The records of one layer, by kind: the parts, the moves and the forms.

    Told apart by the prefix of the identifier, and a heading that is none of
    the three is reported where they are read and reaches no rule.
    """

    def __init__(
        self,
        elements: list[Record],
        moves: list[Record],
        shapes: list[Record],
        unread: list[str] | None = None,
        read: list[Record] | None = None,
    ) -> None:
        """Those records, with what could not be read where nobody was collecting it.

        `read` is every record the files held, in their own order and including
        the ones whose identifier is none of the three: a citation answers for
        what is written, and a heading that failed is still written.
        """
        self.elements = elements
        self.moves = moves
        self.shapes = shapes
        self.unread = unread or []
        self.held = read if read is not None else elements + moves + shapes

    def __repr__(self) -> str:
        """How many of each, which is what a lab asserts on."""
        return f"Records(elements={len(self.elements)}, moves={len(self.moves)}, shapes={len(self.shapes)})"

    @property
    def all(self) -> list[Record]:
        """Every record the layer holds, in the order the files present them."""
        return self.held

    # implements: FR-ARCH-010
    @classmethod
    def read(cls, layer: Layer, findings: Findings | None = None) -> Records:
        """Every record the layer holds, with what is wrong with the identifiers said out loud.

        Where nobody is collecting findings the problems are kept on the
        reading itself, which is what a printed reading counts to say how much
        it could not account for.
        """
        unread: list[str] = []
        sink = findings.errors if findings is not None else unread
        entries: list[parse.Entry] = []
        for full, relative in layer.files():
            try:
                text = full.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                sink.append(f"{relative} — cannot read the file: {exc}")
                continue
            entries.extend(parse.parse_entries(text, relative, sink, RE_HEADING))
        elements, moves, shapes, held = [], [], [], []
        for entry in entries:
            if RE_ID.match(entry.id):
                record = Record(entry, "E")
                elements.append(record)
            elif RE_MOVE.match(entry.id):
                record = Record(entry, "M")
                moves.append(record)
            elif RE_SHAPE.match(entry.id):
                record = Record(entry, "S")
                shapes.append(record)
            else:
                record = Record(entry, "?")
                sink.append(f"{entry.where} — identifier does not match E-<NNN>, M-<NNN> or S-<NNN>")
            held.append(record)
        return cls(elements, moves, shapes, unread, held)

    # srs-end: FR-ARCH-010

    @property
    def present(self) -> set:
        """The identifiers of the parts the layer carries."""
        return {record.id for record in self.elements}

    def ordered(self) -> list[Record]:
        """Every part, in the order identifiers are read in: by the number, never as text."""
        return sorted(self.elements, key=lambda record: parse.id_key(record.id))

    # implements: FR-ARCH-240, FR-ARCH-260, FR-ARCH-315, FR-ARCH-340
    def live_carriers(self) -> dict:
        """Every carrier an element owns, as carrier -> [elements], for a path to be resolved against.

        A cancelled element owns nothing, and a designed one does not own it yet
        (ADR-0042).
        """
        owners: dict[str, list[str]] = {}
        for record in self.elements:
            if not record.owning:
                continue
            for path in record.carries:
                owners.setdefault(path.rstrip("/"), []).append(record.id)
        return owners

    # srs-end: FR-ARCH-240, FR-ARCH-260, FR-ARCH-315, FR-ARCH-340

    # implements: FR-ARCH-240
    def carried_by(self, model: dict, configuration: Configuration) -> tuple[dict, dict]:
        """What each element carries, as ({id: written}, {id: derived}).

        The record's claim and the derivation's, kept apart because they are two
        claims (ADR-0025). The derived set is empty under `written`, and for an
        element that owns nothing.
        """
        written, derived = {}, {}
        for record in self.elements:
            written[record.id] = set(record.requirements)
            derived[record.id] = set()
        owners = self.live_carriers()
        if configuration.derived:
            for requirement in model["requirements"]:
                if requirement.get("status") not in REALIZED:
                    continue
                for path in requirement.get("code") or []:
                    for element in owners.get(owner_of(path, owners), ()):
                        derived[element].add(requirement["id"])
        return written, derived

    # srs-end: FR-ARCH-240

    def holdings(self, model: dict, configuration: Configuration) -> dict:
        """What each part answers for, both claims in one set, which is what most rules read."""
        written, derived = self.carried_by(model, configuration)
        return {identifier: written[identifier] | derived[identifier] for identifier in written}

    # implements: FR-ARCH-200, FR-ARCH-220
    def declared_dependencies(self) -> dict:
        """The graph the elements declare, live elements only, in one place.

        Two readings of `depends_on` would disagree about who is in the graph.
        Targets are kept as written.
        """
        return {record.id: set(record.depends_on) for record in self.elements if not record.cancelled}

    # srs-end: FR-ARCH-200, FR-ARCH-220

    # implements: FR-ARCH-650
    def sits_inside(self) -> dict:
        """For each element, the elements carrying a path above one of its own.

        A part nests inside another when a path it carries lies under a path the
        other carries. It is the relation the resolution of a path to a part
        reads downward, read upward here, so the two cannot disagree about what
        nests in what.
        """
        owners = self.live_carriers()
        inside = {}
        for record in self.elements:
            if not record.owning:
                continue
            above = set()
            for path in record.carries:
                pieces = path.rstrip("/").split("/")
                for depth in range(len(pieces) - 1, 0, -1):
                    for other in owners.get("/".join(pieces[:depth]), ()):
                        if other != record.id:
                            above.add(other)
            if above:
                inside[record.id] = sorted(above, key=parse.id_key)
        return inside

    # srs-end: FR-ARCH-650

    # implements: FR-ARCH-700
    def units_of(self) -> dict:
        """Which parts ship in each unit, computed from the names the parts claim.

        Written on the parts and nowhere else, so the two sides cannot disagree:
        a unit is a name, not a record, and what it holds is this.
        """
        held: dict[str, list[str]] = {}
        for record in self.elements:
            if record.cancelled:
                continue
            for name in record.listed("units"):
                held.setdefault(name, []).append(record.id)
        return {name: sorted(ids, key=parse.id_key) for name, ids in held.items()}

    # srs-end: FR-ARCH-700

    def shapes_of(self) -> dict:
        """Which forms each part holds, as element -> [forms], over the forms in force.

        A cancelled form holds nothing up: the part reads as it did before
        anybody wrote it.
        """
        held: dict[str, list[Record]] = {}
        for record in self.shapes:
            if record.cancelled:
                continue
            for name in record.inside:
                held.setdefault(name, []).append(record)
        return held

    # implements: FR-ARCH-270
    def cite(self, wanted: list[str]) -> tuple[str, str, int]:
        """Each record asked for, ready to paste, in the order asked.

        An identifier no record carries is named beside the answer and fails the
        run, in the same run as the rest.
        """
        known: dict[str, Record] = {}
        for record in self.all:
            known.setdefault(record.id, record)
        missing = [identifier for identifier in wanted if identifier not in known]
        named = [known[identifier].citation() for identifier in wanted if identifier in known]
        return (
            "\n".join(named),
            "\n".join(f"no element {identifier}" for identifier in missing),
            1 if missing else 0,
        )

    # srs-end: FR-ARCH-270


# srs-end: FR-ARCH-020, FR-ARCH-360, FR-ARCH-780


class Code:
    """What the project's own files say, as far as this checker can read them.

    One object because every reading of the code is of the same three things —
    the layer, the parts and the facts a project supplied for the languages this
    checker does not read — and because the walks are expensive enough to be
    worth doing once per run.
    """

    def __init__(self, layer: Layer, records: Records, facts: Symbols | None = None) -> None:
        """What the files of those parts say, with those facts standing in for what cannot be read."""
        self.layer = layer
        self.records = records
        self.facts = facts
        self._modules: tuple[dict, dict] | None = None
        self._symbols: tuple[list, list] | None = None

    def __repr__(self) -> str:
        """What is being read, which is what a lab asserts on."""
        return f"Code({self.layer.root})"

    # implements: FR-ARCH-200, INV-ARCH-020
    def modules(self) -> tuple[dict, dict]:
        """Every Python file the layer carries, as path -> element, plus the names that resolve.

        Which part a file belongs to is asked of the one resolution the layer's
        standard states — the most specific claim, and nobody where two claim it
        equally. Assigning it per record instead let the last record in the file
        win, so a part inside another owned its files or did not depending on the
        order the records were written in.

        Two maps, because a bare module name is not unique: a name two carried
        files answer to resolves to neither.
        """
        if self._modules is not None:
            return self._modules
        owners = self.records.live_carriers()
        carried = self._carried_python()
        by_path = {}
        for path in sorted(carried):
            element = element_of(path, owners)
            if element is not None:
                by_path[path] = element
        by_name: dict[str, list[str]] = {}
        for path in sorted(by_path):
            by_name.setdefault(Path(path).name[:-3], []).append(path)
        # A name two carried files answer to resolves to neither: reporting it against whichever
        # file was read last is how this rule would name an element the importer never touched.
        unique = {name: paths[0] for name, paths in by_name.items() if len(paths) == 1}
        self._modules = (by_path, unique)
        return self._modules

    def _carried_python(self) -> set:
        """Every Python file the parts in force carry, a directory standing for what is under it."""
        carried = set()
        for record in self.records.elements:
            if not record.owning:
                continue
            for path in record.carries:
                full = self.layer.root / path
                if full.is_file() and path.endswith(".py"):
                    carried.add(path)
                elif full.is_dir():
                    carried |= self._under(full)
        return carried

    def _under(self, directory: Path) -> set:
        """Every Python file under a directory a part carries, dotted directories left out."""
        found = set()
        for current, directories, names in os.walk(directory):
            directories[:] = [name for name in directories if not name.startswith(".")]
            found |= {
                Path(current, name).relative_to(self.layer.root).as_posix()
                for name in sorted(names)
                if name.endswith(".py")
            }
        return found

    # srs-end: FR-ARCH-200, INV-ARCH-020

    # implements: FR-ARCH-200
    def imports(self, path: str) -> list[str]:
        """The module names one file imports, as written."""
        try:
            tree = ast.parse((self.layer.root / path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SyntaxError):
            return []
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        return [name.split(".")[0] for name in names]

    # srs-end: FR-ARCH-200

    # implements: FR-ARCH-980
    def declarations_in(self, path: str) -> list[dict]:
        """Every symbol one Python file declares, in the layer's three words.

        A class is a type and its own body is read with it — a method as an
        operation and an assigned field as state, both under the dotted name a
        shape record owns them by. Nothing below the top level of the file or
        the top level of a class: a name declared inside a function is not
        something another part can reach, so the layer has nothing to say
        about it.
        """
        try:
            tree = ast.parse((self.layer.root / path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SyntaxError):
            return []
        found: list[dict] = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                self._read_class(node, "", path, found)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.append({"name": node.name, "kind": "operation", "path": path, "operations": []})
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                found.extend(
                    {"name": name, "kind": "state", "path": path, "operations": []} for name in self._assigned(node)
                )
        return found

    @staticmethod
    def _assigned(node: ast.Assign | ast.AnnAssign) -> list[str]:
        """The names one assignment binds at the level it stands on."""
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return [target.id for target in targets if isinstance(target, ast.Name)]

    @classmethod
    def _read_class(cls, node: ast.ClassDef, prefix: str, path: str, found: list[dict]) -> None:
        """One class, its operations and its state, under the dotted name a form owns them by."""
        functions = (ast.FunctionDef, ast.AsyncFunctionDef)
        name = prefix + node.name
        operations = sorted(child.name for child in node.body if isinstance(child, functions))
        found.append({"name": name, "kind": "type", "path": path, "operations": operations})
        for child in node.body:
            if isinstance(child, functions):
                found.append({"name": f"{name}.{child.name}", "kind": "operation", "path": path, "operations": []})
            elif isinstance(child, ast.ClassDef):
                cls._read_class(child, name + ".", path, found)
            elif isinstance(child, (ast.Assign, ast.AnnAssign)):
                found.extend(
                    {"name": f"{name}.{field}", "kind": "state", "path": path, "operations": []}
                    for field in cls._assigned(child)
                )

    def entries_in(self, path: str) -> list[dict]:
        """Every name one Python file reaches on another name, as the facts about symbols write it.

        What can be read without knowing a type: a name reached on a name — a
        module's or a type's own — and a name imported out of a module. A field
        reached through a variable holding an instance is not here, because
        nothing in the file says what that variable is; a project whose own
        tooling knows the types produces better entries into `arch/symbols.json`,
        which is the reason that file takes them at all.
        """
        try:
            tree = ast.parse((self.layer.root / path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SyntaxError):
            return []
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                found.append({"from": path, "symbol": node.value.id, "by": node.attr})
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.extend(
                    {"from": path, "symbol": node.module.split(".")[-1], "by": alias.name} for alias in node.names
                )
        return found

    def symbols(self) -> tuple[list[dict], list[dict]]:
        """What the run compared the forms against: (symbols, entries).

        A file in a language this checker reads is read, and the facts the
        project supplied cover every other file. Never the same file twice: a
        symbol held by two readings that disagree is the thing this split exists
        to prevent.
        """
        if self._symbols is not None:
            return self._symbols
        by_path, _names = self.modules()
        native = set(by_path)
        symbols: list[dict] = []
        entries: list[dict] = []
        for path in sorted(native):
            symbols.extend(self.declarations_in(path))
            entries.extend(self.entries_in(path))
        if self.facts:
            symbols.extend(item for item in self.facts.symbols if item["path"] not in native)
            entries.extend(item for item in self.facts.entries if item["from"] not in native)
        self._symbols = (symbols, entries)
        return self._symbols

    # srs-end: FR-ARCH-980

    # implements: CON-ARCH-030
    def by_part(self) -> dict:
        """The names each part's own files declare, as element -> names.

        A declaration in a file no element owns belongs to no part, and a form is
        never compared with it: the question this grain asks is what a part
        declares, and a name pooled over the project answers whether anybody
        anywhere declares it.
        """
        owners = self.records.live_carriers()
        symbols, _entries = self.symbols()
        found: dict[str, set] = {}
        for item in symbols:
            element = element_of(item["path"], owners)
            if element is not None:
                found.setdefault(element, set()).add(item["name"])
        return found

    def answered_by(self) -> dict:
        """Which operations each part's own types answer to, as (element, type) -> operations."""
        owners = self.records.live_carriers()
        symbols, _entries = self.symbols()
        answered = {}
        for item in symbols:
            if item.get("kind") == "type":
                element = element_of(item["path"], owners)
                answered[(element, item["name"])] = set(item.get("operations") or ())
        return answered

    def module_names(self) -> dict:
        """The module names each part's own files answer to, as element -> names.

        What an import reaches is the file and not a declaration inside it, so
        the entry read from `from x import y` names `x` — a name its part answers
        to and no symbol anybody declared. Read natively only: a project
        supplying facts writes the crossing it means into `entries`.
        """
        owners = self.records.live_carriers()
        _by_path, modules = self.modules()
        found: dict[str, set] = {}
        for name, path in modules.items():
            element = element_of(path, owners)
            if element is not None:
                found.setdefault(element, set()).add(name)
        return found

    @staticmethod
    def scope(record: Record, by_part: dict) -> set:
        """What was read from the files of the part a form is inside — the only code it is compared with."""
        names: set = set()
        for element in record.inside:
            names |= by_part.get(element, set())
        return names

    # srs-end: CON-ARCH-030

    # implements: CON-ARCH-040
    def unread(self) -> dict:
        """Per part, how many of its own code files this run did not read, as element -> count.

        A project that supplies facts about its symbols claims they are complete,
        as the facts about units are taken to be, so with that file there is
        nothing unread. Without it, a part carrying a file in a language this
        checker cannot read holds an absence nobody can prove — and a part is the
        grain, because a form names a symbol and not the file it expects it in.
        """
        if self.facts is not None:
            return {}
        extensions = self.layer.code_extensions()
        owners = self.records.live_carriers()
        native, _modules = self.modules()
        found = {}
        for record in self.records.elements:
            if not record.owning:
                continue
            count = 0
            for path in record.files(self.layer):
                if path in native or element_of(path, owners) != record.id:
                    continue
                if extensions is None or Path(path).suffix in extensions:
                    count += 1
            if count:
                found[record.id] = count
        return found

    # srs-end: CON-ARCH-040

    # implements: FR-ARCH-470, FR-ARCH-590
    def pairs(self, edges: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
        """Every dependency between two parts this checker can see, as (source, target, how).

        Three suppliers — the model a person declared, the imports of the one
        language read here, and the edges the project supplied — and `how` is
        what a finding prints, so a reader knows which of the three it came from.
        """
        declared = self.records.declared_dependencies()
        found = [
            (source, target, "the model declares it")
            for source in sorted(declared, key=parse.id_key)
            for target in sorted(declared[source], key=parse.id_key)
        ]
        by_path, unique = self.modules()
        for path in sorted(by_path):
            for name in self.imports(path):
                target_path = unique.get(name)
                if target_path is not None and by_path[target_path] != by_path[path]:
                    found.append((by_path[path], by_path[target_path], f"{path} imports {name}"))
        owners = self.records.live_carriers()
        for source, target_path, _via in edges:
            element, target = element_of(source, owners), element_of(target_path, owners)
            if element is not None and target is not None and element != target:
                found.append((element, target, f"{source} uses {target_path}"))
        return found

    # srs-end: FR-ARCH-470, FR-ARCH-590


class Clone:
    """The repository the layer is written in, as far as where a file went goes."""

    def __init__(self, root: Path | None = None) -> None:
        """The repository at that path, or the one this package is installed in."""
        self.root = root if root is not None else ROOT

    def __repr__(self) -> str:
        """The repository, so a failure in a lab says which tree was being read."""
        return f"Clone({self.root})"

    def _git(self, *arguments: str) -> str:
        """One git command in this repository, its output held rather than printed.

        quotePath off: a path outside ASCII would otherwise come back quoted and
        octal-escaped, and never equal the one the record wrote.
        """
        try:
            run = subprocess.run(  # noqa: S603 — git, by name, with no shell
                ["git", "-c", "core.quotePath=false", *arguments],  # noqa: S607 — found on the path
                capture_output=True,
                text=True,
                cwd=self.root,
                check=False,
            )
        except OSError:
            return ""
        return run.stdout if run.returncode == 0 else ""

    def where_it_went(self, path: str) -> str:
        """Where git says a path went, as a clause for a finding, or "" where it cannot tell.

        A rename in the tree, then in the history, then a deletion. Read-only,
        and silent without git — a finding must not depend on a tool that may be
        absent.
        """
        # Uncommitted: `R100\told\tnew` lines, against the index and the tree.
        for scope in (
            ["diff", "--name-status", "-M", "HEAD"],
            ["diff", "--name-status", "-M", "--cached"],
        ):
            for line in self._git(*scope).splitlines():
                parts = line.split("\t")
                if len(parts) == RENAME_PARTS and parts[0].startswith("R") and parts[1] == path:
                    return f"; renamed to {parts[2]} in the working tree"
        # The newest commit that touched the path, then its whole diff: a pathspec on the log
        # would report every rename as a deletion (git-log(1)).
        commit = self._git("log", "-1", "--format=%h", "--", path).strip()
        if commit:
            for line in self._git("show", "--name-status", "-M", "--format=", commit).splitlines():
                parts = line.split("\t")
                if parts[0].startswith("R") and len(parts) == RENAME_PARTS and parts[1] == path:
                    return f"; git renamed it to {parts[2]} in {commit}"
                if parts[0] == "D" and len(parts) == RENAME_PARTS - 1 and parts[1] == path:
                    return f"; git deleted it in {commit}"
        return ""


class Supplied:
    """What the project supplied for the languages and the systems this checker cannot read itself."""

    def __init__(
        self,
        edges: list[tuple[str, str, str]] | None = None,
        units: Units | None = None,
        symbols: Symbols | None = None,
        stale: str | None = None,
        stale_symbols: str | None = None,
    ) -> None:
        """Those edges and those facts, with what the run has to say where a reading was too old to use."""
        self.edges = edges or []
        self.units = units
        self.symbols = symbols
        self.stale = stale
        self.stale_symbols = stale_symbols

    def __repr__(self) -> str:
        """How much was supplied, which is what a lab asserts on."""
        return f"Supplied(edges={len(self.edges)}, units={self.units is not None}, symbols={self.symbols is not None})"


class Reading:
    """Everything one reading of the layer is computed from, and the findings it writes into.

    One object because every rule reads the same six things, and because the
    records and the walks over the code are read once per run and then asked
    of this.
    """

    def __init__(
        self,
        layer: Layer,
        configuration: Configuration,
        model: dict,
        findings: Findings,
        supplied: Supplied | None = None,
    ) -> None:
        """A reading of that layer against that model, priced the way this project asked."""
        self.layer = layer
        self.configuration = configuration
        self.model = model
        self.findings = findings
        self.supplied = supplied if supplied is not None else Supplied()
        self.records = Records.read(layer, findings)
        self.code = Code(layer, self.records, self.supplied.symbols)

    def __repr__(self) -> str:
        """What is being read, which is what a lab asserts on."""
        return f"Reading({self.layer.arch}, {self.records!r})"


class Rules:
    """What every rule over this layer reads, asked of the one reading they share."""

    def __init__(self, reading: Reading) -> None:
        """The rules of that reading."""
        self.reading = reading

    def __repr__(self) -> str:
        """What is being judged, which is what a lab asserts on."""
        return f"{type(self).__name__}({self.records!r})"

    @property
    def records(self) -> Records:
        """The records the layer holds."""
        return self.reading.records

    @property
    def model(self) -> dict:
        """The requirement model the records are judged against."""
        return self.reading.model

    @property
    def configuration(self) -> Configuration:
        """What this project prices each rule at, and the policies it declares."""
        return self.reading.configuration

    @property
    def findings(self) -> Findings:
        """Where this rule's findings go."""
        return self.reading.findings

    @property
    def layer(self) -> Layer:
        """Where the layer is."""
        return self.reading.layer

    @property
    def code(self) -> Code:
        """What the project's own files say."""
        return self.reading.code

    @property
    def edges(self) -> list[tuple[str, str, str]]:
        """The dependencies the project computed for what this checker cannot read."""
        return self.reading.supplied.edges

    @property
    def units(self) -> Units | None:
        """The facts the project supplied about its units, where it supplied any."""
        return self.reading.supplied.units

    @property
    def requirements(self) -> dict:
        """The requirements of the model, by identifier."""
        return {entry["id"]: entry for entry in self.model["requirements"]}

    def holdings(self) -> dict:
        """What each part answers for, both claims in one set."""
        return self.records.holdings(self.model, self.configuration)


# implements: FR-ARCH-030, FR-ARCH-040, FR-ARCH-050, FR-ARCH-080
class RecordRules(Rules):
    """Everything decidable from one part, the requirement model and the files the part claims."""

    def __init__(self, reading: Reading, clone: Clone | None = None) -> None:
        """Those rules over that reading, asking that repository where a file went."""
        super().__init__(reading)
        self.clone = clone if clone is not None else Clone(reading.layer.root)

    def shape(self) -> None:
        """An identifier used twice, a key absent, a status outside the five, an obligation that leads nowhere."""
        seen: dict[str, str] = {}
        known = self.requirements
        derived = self.configuration.derived
        computed = self.records.carried_by(self.model, self.configuration)[1]
        for record in self.records.elements:
            if record.id in seen:
                self.findings.error(f"{record.where} — {record.id} is already used at {seen[record.id]}")
                continue
            seen[record.id] = record.where
            self._keys(record, derived=derived)
            self._named(record, known)
            # Over what the element carries, not what it names: under `derived` a record naming
            # nothing may carry a dozen, and a dissolved part answers for nothing.
            carried = record.requirements or computed.get(record.id)
            if not carried and not record.cancelled and ("requirements" in record.fields or derived):
                self.findings.rule(
                    "element-empty",
                    f"{record.where} — {record.id} carries no requirement, so nothing says what it is for",
                )

    def _keys(self, record: Record, *, derived: bool) -> None:
        """The keys a part must carry, and the status vocabulary the standard names."""
        for key in REQUIRED_KEYS:
            # The standard requires the field only where it is written.
            if key == "requirements" and derived:
                continue
            if key not in record.fields:
                self.findings.error(f"{record.where} — required key {key!r} is missing")
        # implements: FR-ARCH-035
        # An error because every rule below reads the status, and the set is
        # named in the message, where its reader is being told the vocabulary
        # at the moment they got it wrong.
        status = record.fields.get("status")
        if status is not None and status not in STATUSES:
            self.findings.error(f"{record.where} — status {status!r} is not one of {', '.join(STATUSES)}")
        # srs-end: FR-ARCH-035

    def _named(self, record: Record, known: dict) -> None:
        """Every obligation the record names: that it exists, and that it has not been cancelled."""
        for identifier in record.requirements:
            requirement = known.get(identifier)
            if requirement is None:
                self.findings.error(
                    f"{record.where} — {record.id} names {identifier}, which the specification does not carry"
                )
                continue
            if requirement.get("status") in CANCELLED:
                self.findings.rule(
                    "element-cancelled",
                    f"{record.where} — {record.id} carries {identifier}, which is {requirement['status']}",
                )

    # srs-end: FR-ARCH-030, FR-ARCH-040, FR-ARCH-050, FR-ARCH-080

    # implements: FR-ARCH-230
    def dependencies_resolve(self) -> None:
        """A dependency names an element the layer carries.

        Its own walk after every record is read, since one declared further down
        the file would otherwise be reported absent.
        """
        present = self.records.present
        for record in self.records.elements:
            for target in record.depends_on:
                if target not in present:
                    self.findings.error(f"{record.where} — {record.id} depends on {target}, which no element carries")

    # srs-end: FR-ARCH-230

    # implements: FR-ARCH-060, FR-ARCH-070, FR-ARCH-315, FR-ARCH-320, FR-ARCH-340
    def ownership(self) -> None:
        """Three directions of the same decay.

        A file no part owns, a realized requirement no part carries, and an
        approved one no part has been designed for. `carried` is ownership of
        files, which a design has not got; `claimed` is which obligations a part
        answers for, which a design has (ADR-0042).
        """
        carried: set = set()
        claimed: set = set()
        written, computed = self.records.carried_by(self.model, self.configuration)
        for record in self.records.elements:
            if record.cancelled:
                continue
            if not record.designed:
                for path in record.carries:
                    carried.add(path.rstrip("/"))
            claimed.update(written[record.id])
            claimed.update(computed[record.id])
        for requirement in self.model["requirements"]:
            self._unanswered(requirement, claimed, carried)

    def _unanswered(self, requirement: dict, claimed: set, carried: set) -> None:
        """One requirement: whether a part answers for it, and whether its files are owned."""
        # implements: FR-ARCH-320
        # The only reading that says a design is unfinished before any code exists.
        if requirement.get("status") in APPROVED and requirement["id"] not in claimed:
            self.findings.rule(
                "requirement-unassigned",
                # implements: INV-SPEC-200
                f"{requirement['id']} is {requirement['status']} and no element answers for it",
                # srs-end: INV-SPEC-200
            )
        # srs-end: FR-ARCH-320
        if requirement.get("status") not in REALIZED:
            return
        if requirement["id"] not in claimed:
            self.findings.rule(
                "requirement-uncarried",
                # implements: INV-SPEC-200
                # The requirement, not the file of the specification it
                # stands in: this layer reports it and the specification is
                # where it is answered.
                f"{requirement['id']} is {requirement['status']} and no element carries it",
                # srs-end: INV-SPEC-200
            )
        for path in requirement.get("code") or []:
            if owner_of(path, carried) is None:
                self.findings.rule(
                    "carrier-unclaimed",
                    f"{path} — named by {requirement['id']} and carried by no element",
                )

    # srs-end: FR-ARCH-060, FR-ARCH-070, FR-ARCH-315, FR-ARCH-320, FR-ARCH-340

    # implements: FR-ARCH-640
    def contested(self) -> None:
        """A path that more than one element in force claims.

        The layer's standard gives such a path to none of them, which is the
        right answer and a silent one: every rule that needs an owner then says
        nothing about that file, and the silence reads as conformance. This says
        why it is silent.
        """
        owners = self.records.live_carriers()
        for path in sorted(owners):
            if len(owners[path]) > 1:
                named = " and ".join(sorted(owners[path], key=parse.id_key))
                self.findings.rule(
                    "carrier-contested",
                    f"{path} is carried by {named}, so it belongs to none of them",
                )

    # srs-end: FR-ARCH-640

    # implements: FR-ARCH-330
    def designed_built(self) -> None:
        """A part whose files all exist and whose obligations are all closed while its status says otherwise.

        Built, and only the record saying it is not (ADR-0042). Both statuses
        that say a part is unfinished, because both reach built through this
        day: a design whose code was written, and a part recorded as partly
        built whose last obligation has just closed (ADR-0072).

        Closed and not realized: a `partial` requirement is an obligation under
        way, so a part carrying one stays partly built however many of its files
        exist.
        """
        known = self.requirements
        holdings = self.holdings()
        for record in self.records.elements:
            if not record.unbuilt:
                continue
            carries = holdings[record.id]
            # A record carrying nothing is the empty-element finding, not this one.
            if not carries:
                continue
            if any(known.get(identifier, {}).get("status") not in CLOSED for identifier in carries):
                continue
            if not all(self.layer.holds(path) for path in record.carries):
                continue
            self.findings.rule(
                "element-built",
                f"{record.where} — {record.id} is {record.status}, and every file it carries exists "
                "and every requirement it carries is implemented",
            )

    # srs-end: FR-ARCH-330

    # implements: FR-ARCH-280, FR-ARCH-310
    def carriers_exist(self) -> None:
        """A path an element carries that nobody has, with where git says the file went.

        A designed part is exempt: its files are missing by construction (ADR-0042).
        """
        for record in self.records.elements:
            if record.cancelled or record.designed:
                continue
            for path in record.carries:
                clean = path.rstrip("/")
                if self.layer.holds(clean):
                    continue
                self.findings.rule(
                    "carrier-missing",
                    f"{record.where} — {record.id} carries {clean}, which does not exist"
                    f"{self.clone.where_it_went(clean)}",
                )

    # srs-end: FR-ARCH-280, FR-ARCH-310

    # implements: FR-ARCH-500
    def protects(self) -> None:
        """What a part was cut to keep: a subset of what it carries, and an existing requirement.

        Empty is ordinary and silent. An identifier the specification does not
        carry is an error for the reason an unresolvable name always is here; one
        the part does not itself carry is a claim about somebody else's boundary.
        """
        known = set(self.requirements)
        holdings = self.holdings()
        for record in self.records.elements:
            if record.cancelled:
                continue
            held = holdings[record.id]
            for identifier in record.listed("protects"):
                if identifier not in known:
                    self.findings.error(
                        f"{record.where} — {record.id} protects {identifier}, which the specification does not carry"
                    )
                elif identifier not in held:
                    self.findings.rule(
                        "protects-uncarried",
                        f"{record.where} — {record.id} protects {identifier} and does not carry it",
                    )

    # srs-end: FR-ARCH-500

    # implements: FR-ARCH-870
    def decisions(self) -> None:
        """A decision an element names and the specification does not hold.

        The layer records the cut; the decision records why this cut and not the
        neighbouring one, which the procedure has asked for since it was written
        and no key could point at. Resolved against the decisions the viewer
        publishes, by the identifier each record's own head carries, so the layer
        never learns where a project keeps them and the name of the file settles
        nothing — most projects name theirs without the identifier (ADR-0065).

        An error for the reason a move's `adr` is one: a name that leads nowhere
        is worse than no name, because a reader who follows it concludes the
        reason was recorded.
        """
        known = self.model.get("decisions") or {}
        for record in self.records.elements:
            for adr in record.listed("decisions"):
                if adr not in known:
                    self.findings.error(
                        f"{record.where} — {record.id} names {adr}, and the specification holds no "
                        "decision with that identifier"
                    )

    # srs-end: FR-ARCH-870

    # implements: FR-ARCH-560
    def grounded(self, rests: dict) -> None:
        """A part carrying a requirement that rests on ground the register has lost.

        `refuted` and `expired` only: `assumed` is the ordinary state of a
        register and would fire on everything.
        """
        if not rests:
            return
        for record in self.records.ordered():
            if record.cancelled:
                continue
            for identifier, hypothesis, status in stands_on(record, self.model, self.configuration, rests):
                if status not in ("refuted", "expired"):
                    continue
                self.findings.rule(
                    "element-ungrounded",
                    f"{record.where} — {record.id} carries {identifier}, which rests on {hypothesis} ({status})",
                )

    # srs-end: FR-ARCH-560


class DependencyRules(Rules):
    """The rules about what leans on what: the code against the model, and both against the project's policies."""

    # implements: FR-ARCH-200, FR-ARCH-260
    def conformance(self) -> None:
        """The declared model against the one the code has, one direction only.

        An edge the code has and the model does not. Two suppliers, the imports
        read here and the edges the project supplies, into one `seen` set, so a
        pair is reported once.
        """
        seen: set = set()
        self._from_imports(seen)
        self._from_edges(seen)

    def _undeclared(self, element: str, target: str, seen: set) -> bool:
        """Whether this pair is an edge the model does not declare, and one not reported yet."""
        declared = self.records.declared_dependencies()
        if target == element or target in declared.get(element, set()):
            return False
        if (element, target) in seen:
            return False
        seen.add((element, target))
        return True

    def _from_imports(self, seen: set) -> None:
        """Every edge the imports of the one language read here have and the model does not."""
        by_path, unique = self.code.modules()
        for path in sorted(by_path):
            element = by_path[path]
            for name in self.code.imports(path):
                target_path = unique.get(name)
                if target_path is None:
                    continue
                target = by_path[target_path]
                if self._undeclared(element, target, seen):
                    self.findings.rule(
                        "dependency-undeclared",
                        f"{path} — imports {name}, carried by {target}, and {element} does not declare it",
                    )

    # implements: FR-ARCH-260
    # An end no single live element carries resolves to nothing and the edge is left alone, as an
    # import that resolves to no carried module is: the rule speaks only about what it can prove.
    def _from_edges(self, seen: set) -> None:
        """Every edge the project supplied that the model does not declare."""
        owners = self.records.live_carriers()
        for source, target_path, via in self.edges:
            element, target = element_of(source, owners), element_of(target_path, owners)
            if element is None or target is None:
                continue
            if self._undeclared(element, target, seen):
                self.findings.rule(
                    "dependency-undeclared",
                    f"{source} — uses {target_path}, carried by {target}, and {element} does not "
                    f"declare it{f' ({via})' if via else ''}",
                )

    # srs-end: FR-ARCH-260

    # srs-end: FR-ARCH-200, FR-ARCH-260

    # implements: FR-ARCH-630
    def code_read(self) -> None:
        """Whether this run compared the declared model with anything at all.

        The checker reads one language itself and takes every other one from the
        edges a project supplies; with neither there is nothing that can ever
        disagree with the model, and a run with no findings then says only that
        nothing was read. Not a rule the project prices: it is not a finding
        about the cut but a statement about what the run proved, and a project
        able to switch it off would be switching off the line that says its
        conformance check never ran.
        """
        if self.edges:
            return
        by_path, _names = self.code.modules()
        if by_path:
            return
        self.findings.note(
            "no file an element carries is in a language this checker reads and "
            "arch/edges.json is absent, so the declared model was compared with nothing: "
            "no dependency was read from the code, which is not the same as finding none"
        )

    # srs-end: FR-ARCH-630

    # implements: FR-ARCH-710, FR-ARCH-720, FR-ARCH-730
    def units_declared(self) -> None:
        """The units the parts name against the units the project says it has, both ways, and the links.

        One direction for the links, as for the code: facts about a system show
        what happened or what is permitted and never that something cannot
        happen. A link whose end no part names is left alone — that unit has
        already been reported as unknown, and saying it twice would have a
        project price both away.
        """
        if self.units is None:
            return
        held = self.records.units_of()
        there = set(self.units.units)
        for name in sorted(held):
            if name not in there:
                self.findings.rule(
                    "unit-absent",
                    f"the unit {name} is named by {' and '.join(held[name])} and the facts do not hold it",
                )
        for name in sorted(there - set(held)):
            self.findings.rule("unit-unclaimed", f"the facts hold the unit {name} and no part names it")
        declared = self.records.declared_dependencies()
        for source, target in self.units.links:
            if source == target or source not in held or target not in held:
                continue
            if any(other in declared.get(element, ()) for element in held[source] for other in held[target]):
                continue
            self.findings.rule(
                "link-undeclared",
                f"the facts link the unit {source} to {target}, and none of {' and '.join(held[source])} "
                f"declares a dependency on any of {' and '.join(held[target])}",
            )

    # srs-end: FR-ARCH-710, FR-ARCH-720, FR-ARCH-730

    # implements: FR-ARCH-220
    def cycles(self) -> None:
        """Elements that depend on each other in a circle, each circle named once.

        A warning, where the same finding between requirements is an error:
        nothing here is broken by a circle. A dependency naming no element ends
        the path, not the walk.
        """
        declared = self.records.declared_dependencies()
        where = {record.id: record.where for record in self.records.elements}
        colour: dict[str, str] = {}
        stack: list[str] = []

        def walk(node: str) -> None:
            colour[node] = "grey"
            stack.append(node)
            for target in sorted(declared.get(node, ()), key=parse.id_key):
                # Cancelled or never declared: a path ends here, and the name stays out of the
                # walk's own bookkeeping so a circle is never reported through it.
                if target not in declared:
                    continue
                if colour.get(target) == "grey":
                    circle = stack[stack.index(target) :]
                    self.findings.rule("element-cycle", self._circle(circle, node, target, where))
                elif target not in colour:
                    walk(target)
            stack.pop()
            colour[node] = "black"

        for node in sorted(declared, key=parse.id_key):
            if node not in colour:
                walk(node)

    @staticmethod
    def _circle(circle: list[str], node: str, target: str, where: dict) -> str:
        """The sentence one circle is reported in.

        The degenerate circle has no "each other" in it, and is located at the
        element it is named from, since a circle has no line of its own.
        """
        if len(circle) == 1:
            return f"{where[node]} — {node} depends on itself"
        drawn = " → ".join([*circle, target])
        return f"{where[target]} — elements depend on each other in a circle: {drawn}"

    # srs-end: FR-ARCH-220

    # implements: FR-ARCH-470, FR-ARCH-480
    def forbidden(self) -> None:
        """Dependencies the project said must not exist, in the model and in the code alike.

        A prohibition naming an element no record defines is refused here rather
        than reported: the entry resolves to nothing, and the layer would be
        enforcing a policy about a part nobody has.
        """
        present = self.records.present
        for index, entry in enumerate(self.configuration.forbidden):
            for key in ("from", "to"):
                if entry[key] != "*" and entry[key] not in present:
                    self.findings.error(
                        f"arch/arch-config.json: forbidden entry {index:d} names {entry[key]} "
                        f"in `{key}`, which no element carries"
                    )
        if self.findings.errors:
            return

        def forbids(entry: dict, source: str, target: str) -> bool:
            return (entry["from"] in ("*", source)) and (entry["to"] in ("*", target))

        said: set = set()
        for source, target, how in self.code.pairs(self.edges):
            for entry in self.configuration.forbidden:
                if not forbids(entry, source, target) or (source, target, how) in said:
                    continue
                said.add((source, target, how))
                self.findings.rule(
                    "dependency-forbidden",
                    f"{source} depends on {target} and the project forbids it ({how}): {entry['why']}",
                )

    # srs-end: FR-ARCH-470, FR-ARCH-480

    # implements: FR-ARCH-590, FR-ARCH-600
    def layers(self) -> None:
        """A dependency that runs against the order of groups the project declared.

        An element in no group is outside the order and nothing is said about it:
        that is how an order is adopted on a cut that already exists, one group
        at a time. Within one group nothing is reported either — a group is the
        level, and a project that wants two of its parts separated puts each in a
        group of its own.
        """
        if not self.configuration.layers:
            return
        present = self.records.present
        place, unknown = {}, []
        for index, group in enumerate(self.configuration.layers):
            for element in group:
                if element not in present:
                    unknown.append(
                        f"arch/arch-config.json: layers group {index:d} names {element}, which no element carries"
                    )
                else:
                    place[element] = index
        if unknown:
            self.findings.errors.extend(unknown)
            return
        said: set = set()
        for source, target, how in self.code.pairs(self.edges):
            if source not in place or target not in place:
                continue
            if place[target] >= place[source] or (source, target, how) in said:
                continue
            said.add((source, target, how))
            self.findings.rule(
                "dependency-upward",
                f"{source} in group {place[source]:d} depends on {target} in group "
                f"{place[target]:d}, which the order puts above it ({how})",
            )

    # srs-end: FR-ARCH-590, FR-ARCH-600

    # implements: FR-ARCH-610, FR-ARCH-620
    def forbidden_imports(self) -> None:
        """A module a part may not import, where the language of its files can be read.

        The far end is outside the system, so there is no element to name and no
        edge to declare: this is policy about what a part may build with, and it
        is read from the imports the checker already reads for the model. An
        entry about a part nobody has resolves to nothing and fails the run, the
        way a prohibition naming no part does.
        """
        if not self.configuration.forbidden_imports:
            return
        present = self.records.present
        unknown = [
            f"arch/arch-config.json: forbidden_imports entry {index:d} names {entry['in']} in `in`, "
            "which no element carries"
            for index, entry in enumerate(self.configuration.forbidden_imports)
            if entry["in"] not in present
        ]
        if unknown:
            self.findings.errors.extend(unknown)
            return
        banned: dict[str, list[dict]] = {}
        for entry in self.configuration.forbidden_imports:
            banned.setdefault(entry["in"], []).append(entry)
        by_path, _names = self.code.modules()
        for path in sorted(by_path):
            entries = banned.get(by_path[path])
            if not entries:
                continue
            imported = set(self.code.imports(path))
            for entry in entries:
                if entry["module"] in imported:
                    self.findings.rule(
                        "import-forbidden",
                        f"{path} imports {entry['module']}, which {by_path[path]} may not: {entry['why']}",
                    )

    # srs-end: FR-ARCH-610, FR-ARCH-620

    # implements: FR-ARCH-680, FR-ARCH-690
    def only(self) -> None:
        """Who may reach a part, and the edges that come from anywhere else.

        The mirror of a prohibition: there the named pair is refused, here
        everything but the named few is. An entry about a part no record defines
        resolves to nothing and fails the run, the way a prohibition naming no
        part does.
        """
        if not self.configuration.only:
            return
        present = self.records.present
        unknown = [
            f"arch/arch-config.json: only entry {index:d} names {identifier}, which no element carries"
            for index, entry in enumerate(self.configuration.only)
            for identifier in [entry["to"], *list(entry["from"])]
            if identifier not in present
        ]
        if unknown:
            self.findings.errors.extend(unknown)
            return
        allowed: dict[str, list[dict]] = {}
        for entry in self.configuration.only:
            allowed.setdefault(entry["to"], []).append(entry)
        said: set = set()
        for source, target, how in self.code.pairs(self.edges):
            for entry in allowed.get(target, ()):
                if source in entry["from"] or (source, target, how) in said:
                    continue
                said.add((source, target, how))
                reachers = " and ".join(sorted(entry["from"], key=parse.id_key))
                self.findings.rule(
                    "dependency-unpermitted",
                    f"{source} depends on {target}, which only {reachers} may reach ({how}): {entry['why']}",
                )

    # srs-end: FR-ARCH-680, FR-ARCH-690

    # implements: FR-ARCH-490
    def interfaces(self) -> None:
        """A part entered by a name its own `interface` does not state.

        What crosses a boundary is what the other side writes down — a module it
        imports, a path it was given — so the comparison is against the names,
        not against the files. A part that declares no interface is left to the
        rule that names what nobody has said: saying it twice would have a
        project price both away.
        """
        faces = {record.id: record.interface for record in self.records.elements if not record.cancelled}
        faces = {identifier: face for identifier, face in faces.items() if face}
        by_path, unique = self.code.modules()
        for path in sorted(by_path):
            for name in self.code.imports(path):
                target_path = unique.get(name)
                if target_path is None:
                    continue
                target = by_path[target_path]
                if target == by_path[path] or target not in faces:
                    continue
                if not self._states(faces[target], name):
                    self.findings.rule(
                        "interface-bypassed",
                        f"{path} reaches {target} by `{name}`, which its interface does not state",
                    )
        owners = self.records.live_carriers()
        for source, target_path, _via in self.edges:
            element, target = element_of(source, owners), element_of(target_path, owners)
            if element is None or target is None or element == target or target not in faces:
                continue
            if not self._states(faces[target], target_path):
                self.findings.rule(
                    "interface-bypassed",
                    f"{source} reaches {target} by `{target_path}`, which its interface does not state",
                )

    @staticmethod
    def _states(face: str, name: str) -> bool:
        """Whether an interface states that name.

        As a name and not as a substring: a one-letter module would otherwise be
        found inside any word of the sentence, and the rule would pass for the
        wrong reason.
        """
        return re.search(rf"(?<![\w.]){re.escape(name)}(?![\w.])", face) is not None

    # srs-end: FR-ARCH-490


# implements: FR-ARCH-360, IF-ARCH-050
class MoveRules(Rules):
    """The rules about a redraw in progress: the record itself, its ends, and where it has got to."""

    def shape(self) -> None:
        """An identifier used twice, a required key absent, a status outside the four.

        The readings an element's record gets, and errors for the same reason
        (ADR-0043).
        """
        seen: dict[str, str] = {}
        for record in self.records.moves:
            if record.id in seen:
                self.findings.error(f"{record.where} — {record.id} is already used at {seen[record.id]}")
                continue
            seen[record.id] = record.where
            for key in MOVE_KEYS:
                if key not in record.fields:
                    self.findings.error(f"{record.where} — required key {key!r} is missing")
            status = record.fields.get("status")
            if status is not None and status not in MOVE_STATUSES:
                self.findings.error(f"{record.where} — status {status!r} is not one of {', '.join(MOVE_STATUSES)}")

    # srs-end: FR-ARCH-360, IF-ARCH-050

    # implements: FR-ARCH-370
    def resolve(self) -> None:
        """A move names parts and a decision that exist.

        The decision is resolved against the decisions the viewer publishes, by
        the identifier its own head carries, so the layer never learns where a
        project keeps them (ADR-0065).
        """
        present = self.records.present
        known = self.model.get("decisions") or {}
        for record in self.records.moves:
            for key in ("from", "to"):
                for target in record.listed(key):
                    if target not in present:
                        self.findings.error(
                            f"{record.where} — {record.id} names {target} in `{key}`, which no element carries"
                        )
            adr = record.fields.get("adr")
            if adr and adr not in known:
                self.findings.error(
                    f"{record.where} — {record.id} names {adr}, and the specification holds no "
                    "decision with that identifier"
                )

    # srs-end: FR-ARCH-370

    # implements: FR-ARCH-380, FR-ARCH-390
    def state(self) -> None:
        """Where a move in force has got to, read off what the elements at its ends claim.

        Claims and not ownership, since a move is carried out by editing records
        (ADR-0043). A path at both ends has not arrived; one at neither cannot be
        moved as written.
        """
        by_id = {record.id: record for record in self.records.elements}

        def claims(key: str, record: Record) -> dict:
            carriers: dict[str, list[str]] = {}
            for identifier in record.listed(key):
                element = by_id.get(identifier)
                if element is None:
                    continue
                for path in element.carries:
                    carriers.setdefault(path.rstrip("/"), []).append(identifier)
            return carriers

        for record in self.records.moves:
            if record.status in MOVE_CLOSED:
                continue
            leaving, arriving = claims("from", record), claims("to", record)
            paths = [path.rstrip("/") for path in record.listed("moves")]
            arrived = []
            for path in paths:
                at_to = owner_of(path, arriving) is not None
                at_from = owner_of(path, leaving) is not None
                if not at_to and not at_from:
                    self.findings.rule(
                        "move-orphan",
                        f"{record.where} — {record.id} moves {path}, which no element at either end carries",
                    )
                arrived.append(at_to and not at_from)
            if paths and all(arrived):
                self.findings.rule(
                    "move-complete",
                    f"{record.where} — {record.id} has every path it moves at "
                    f"{', '.join(record.listed('to')) or 'nothing'} and none at "
                    f"{', '.join(record.listed('from')) or 'nothing'}, and its status still says {record.status}",
                )

    # srs-end: FR-ARCH-380, FR-ARCH-390


class ShapeRules(Rules):
    """The rules about what a part is made of inside: the forms, and the symbols they name."""

    # implements: FR-ARCH-780, IF-ARCH-110
    def shape(self) -> None:
        """An identifier used twice, a required key absent, a status the standard does not name.

        The readings an element's record gets, and errors for the same reason:
        every rule below reads them.
        """
        seen: dict[str, str] = {}
        for record in self.records.shapes:
            if record.id in seen:
                self.findings.error(f"{record.where} — {record.id} is already used at {seen[record.id]}")
                continue
            seen[record.id] = record.where
            for key in SHAPE_REQUIRED:
                if key not in record.fields:
                    self.findings.error(f"{record.where} — required key {key!r} is missing")
            status = record.fields.get("status")
            if status is not None and status not in STATUSES:
                self.findings.error(f"{record.where} — status {status!r} is not one of {', '.join(STATUSES)}")

    # srs-end: FR-ARCH-780, IF-ARCH-110

    # implements: FR-ARCH-790
    def resolve(self) -> None:
        """`inside` and `holds`, both errors.

        The closure of a part's inside groups by the first and the circle walks
        the second, so a name that leads nowhere makes every rule below
        meaningless. Exactly one part, because two would make one form answer to
        both and the closure of each would read as satisfied (ADR-0053). A
        missing `inside` is already reported as a missing key.
        """
        known_elements = self.records.present
        known_shapes = {record.id for record in self.records.shapes}
        for record in self.records.shapes:
            if "inside" in record.fields:
                inside = record.inside
                if len(inside) != 1:
                    self.findings.error(
                        f"{record.where} — inside names {len(inside):d} elements, and a shape is inside exactly one"
                    )
                for name in inside:
                    if name not in known_elements:
                        self.findings.error(f"{record.where} — inside names {name}, which no element defines")
            for name in record.holds:
                if name not in known_shapes:
                    self.findings.error(f"{record.where} — holds names {name}, which no shape defines")

    # srs-end: FR-ARCH-790

    # implements: FR-ARCH-800, FR-ARCH-810
    def closure(self) -> None:
        """Every obligation a part carries, answered by some form inside it.

        The rule the grain exists for, and it reads no code at all: a form is
        designed from what its part carries, never from what the code turned out
        to be. Conditional on the part holding a form, because the grain is
        adopted a part at a time and a rule firing on every project that has not
        adopted it is a rule somebody prices to `off` (ADR-0053).

        Two rules rather than one with two prices: a built obligation nobody
        answers for is a warning, and an approved one nobody has designed for is
        the backlog of the design.
        """
        status = {entry["id"]: entry.get("status") for entry in self.model["requirements"]}
        holdings = self.holdings()
        held = self.records.shapes_of()
        for record in self.records.elements:
            if record.id not in held or record.cancelled:
                continue
            answered: set = set()
            for form in held[record.id]:
                answered |= set(form.requirements)
            for identifier in sorted(holdings[record.id] - answered, key=parse.id_key):
                if status.get(identifier) in REALIZED:
                    self.findings.rule(
                        "requirement-unshaped",
                        f"{record.where} — {record.id} carries {identifier} and no shape inside it answers for it",
                    )
                elif status.get(identifier) in APPROVED:
                    self.findings.rule(
                        "requirement-undesigned",
                        f"{record.where} — {record.id} carries {identifier} and no shape inside it is designed for it",
                    )

    # srs-end: FR-ARCH-800, FR-ARCH-810

    # implements: FR-ARCH-820
    def empty(self) -> None:
        """A form that answers for nothing.

        Either a form nobody needed or an obligation nobody wrote, and which of
        the two it is depends on what the project meant — so a warning. It is
        also the guard against what this grain invites: a record for every class
        in the part.
        """
        for record in self.records.shapes:
            if record.cancelled or record.requirements:
                continue
            inside = ", ".join(record.inside) or "no part"
            self.findings.rule(
                "shape-empty",
                f"{record.where} — {record.id} inside {inside} answers for no requirement, "
                "so nothing says what it is for",
            )

    # srs-end: FR-ARCH-820

    # implements: FR-ARCH-830
    def state_contested(self) -> None:
        """One piece of state with two owners.

        One field answering two questions whose owners differ: both answers are
        right, and the field cannot serve both without one of them drifting. The
        reading a contested path gets, at the grain where state lives.
        """
        owners: dict[str, list[str]] = {}
        for record in self.records.shapes:
            if record.cancelled:
                continue
            for state in record.owns:
                owners.setdefault(state, []).append(record.id)
        for state in sorted(owners):
            if len(owners[state]) > 1:
                named = " and ".join(sorted(owners[state], key=parse.id_key))
                self.findings.rule(
                    "state-contested",
                    f"{state} is owned by {named}, so one piece of state answers to more than one form",
                )

    # srs-end: FR-ARCH-830

    # implements: FR-ARCH-840
    def cycles(self) -> None:
        """Forms that hold each other in a circle.

        Either the form is wrong and two are one, or one `holds` is composition
        in name only. A warning, for the reason the element rule gives — nothing
        the checker computes is broken by a circle.
        """
        held: dict[str, list[str]] = {}
        where: dict[str, str] = {}
        for record in self.records.shapes:
            if record.cancelled:
                continue
            held[record.id] = record.holds
            where[record.id] = record.where
        colour: dict[str, str] = {}
        stack: list[str] = []

        def walk(node: str) -> None:
            colour[node] = "grey"
            stack.append(node)
            for target in sorted(held.get(node, ()), key=parse.id_key):
                if target not in held:
                    continue
                if colour.get(target) == "grey":
                    circle = stack[stack.index(target) :]
                    self.findings.rule("shape-cycle", self._circle(circle, node, target, where))
                elif target not in colour:
                    walk(target)
            stack.pop()
            colour[node] = "black"

        for node in sorted(held, key=parse.id_key):
            if node not in colour:
                walk(node)

    @staticmethod
    def _circle(circle: list[str], node: str, target: str, where: dict) -> str:
        """The sentence one circle of forms is reported in."""
        if len(circle) == 1:
            return f"{where[node]} — {node} holds itself"
        drawn = " → ".join([*circle, target])
        return f"{where[target]} — shapes hold each other in a circle: {drawn}"

    # srs-end: FR-ARCH-840

    # implements: FR-ARCH-930, FR-ARCH-935
    def symbols_declared(self) -> None:
        """A built form naming a symbol its own part does not declare.

        Renamed, or the facts are stale, and which of the two it is the checker
        cannot tell — so a warning. The reading a unit the model declares and the
        facts do not gets, at the grain of a symbol. Only a `built` form: a
        design naming what nobody has written yet is what `proposed` is for, a
        form recorded as partly built is in that position for the half of itself
        still being written, and the built-form rule is the one for both.

        Compared with the part's own files, and drawn only where every code file
        of that part was read. The second is what makes this an absence at all:
        reading a language natively is completeness per file, and a part whose
        other half is a language this checker cannot see has nothing anybody
        could call missing.
        """
        by_part = self.code.by_part()
        holes = self.code.unread()
        for record in self.records.shapes:
            if record.status != "built":
                continue
            inside = record.inside
            if any(holes.get(element) for element in inside):
                continue
            held = self.code.scope(record, by_part)
            for name in record.symbols_named():
                if name not in held:
                    self.findings.rule(
                        "symbol-missing",
                        f"{record.where} — {record.id} names {name} and no file "
                        f"{' or '.join(inside) or 'its part'} carries declares it",
                    )

    # srs-end: FR-ARCH-930, FR-ARCH-935

    # implements: FR-ARCH-940
    def symbols_claimed(self) -> None:
        """A type declared in a part that holds forms and named by none of them.

        The other direction of the rule above, kept apart because a form
        describing a symbol that is gone and a type nobody described are
        different problems. A type and not every symbol: told about every helper
        it ever wrote, a project would write a record for each, and the layer
        would become the retelling of the code the empty-form rule guards
        against.
        """
        held = self.records.shapes_of()
        owners = self.records.live_carriers()
        claimed = {}
        for identifier, forms in held.items():
            names: set = set()
            for record in forms:
                names |= set(record.names)
            claimed[identifier] = names
        symbols, _entries = self.code.symbols()
        for item in sorted(symbols, key=lambda item: (item["path"], item["name"])):
            if item.get("kind") != "type" or "." in item["name"]:
                continue
            element = element_of(item["path"], owners)
            if element is None or element not in claimed or item["name"] in claimed[element]:
                continue
            self.findings.rule(
                "symbol-unclaimed",
                f"{item['path']} declares the type {item['name']}, which {element} carries "
                "and no shape inside it names",
            )

    # srs-end: FR-ARCH-940

    # implements: FR-ARCH-950
    def entries(self) -> None:
        """A form reached from another part by a name its operations do not state.

        What gives `shape` teeth, and the reading a part reached by a name its
        interface does not state gets. Only where the form states its
        operations, the silence a part declaring no interface is left in; and
        only from outside the part, because a part reaching its own insides is
        how a part is built.

        The name reached has to be one the form's own part declares or answers
        to: matched on the bare name, an entry into a neighbour's class of the
        same name would be reported against a form whose code the caller never
        touched.
        """
        owners = self.records.live_carriers()
        by_part = self.code.by_part()
        modules = self.code.module_names()
        _symbols, entries = self.code.symbols()
        for record in self.records.shapes:
            if record.cancelled:
                continue
            operations = set(record.shape)
            if not operations:
                continue
            names = set(record.names)
            inside = record.inside
            reach = self.code.scope(record, by_part) | self.code.scope(record, modules)
            for entry in entries:
                if entry["symbol"] not in names or entry["by"] in operations:
                    continue
                if entry["symbol"] not in reach:
                    continue
                if element_of(entry["from"], owners) in inside:
                    continue
                self.findings.rule(
                    "shape-bypassed",
                    f"{record.where} — {record.id} is reached on {entry['symbol']}.{entry['by']} "
                    f"by {entry['from']}, and its shape does not state {entry['by']}",
                )

    # srs-end: FR-ARCH-950

    # implements: FR-ARCH-960
    def built(self) -> None:
        """A designed form whose every symbol exists.

        The code is written and only the status still says it is a design.
        Turning it is a person's act and the layer never does it (ADR-0042). A
        form naming no symbol is not reported: nothing could have been found, and
        a form designed down to its obligations alone is a legitimate design.

        Scoped to the part and deliberately not gated on its code being read
        whole: this concludes from what is there, so a part whose other half is a
        language this checker cannot read loses nothing by being asked, and
        gating it would drop the finding on the day the code is written.
        """
        by_part = self.code.by_part()
        for record in self.records.shapes:
            if not record.unbuilt:
                continue
            held = self.code.scope(record, by_part)
            named = record.symbols_named()
            if named and all(name in held for name in named):
                self.findings.rule(
                    "shape-built",
                    f"{record.where} — {record.id} is {record.status} and every symbol it names is declared",
                )

    # srs-end: FR-ARCH-960

    # implements: FR-ARCH-990
    def symbols_read(self) -> bool:
        """Whether this run compared the forms with anything at all, and whether it said so.

        With no file of those parts read, every rule about a symbol is silent,
        and silence reads as conformance — the trap this layer's standard names
        about `Warnings: 0`. Not a rule the project prices, for the reason the
        one about reading the code is not: switching it off would switch off the
        line saying the check never ran.

        A readable file of those parts and not a declaration found in one: a file
        read that declares nothing was read, and the rule above concludes an
        absence from it — the distinction the gate on an absence turns on, and
        the sentence this statement was always written in.
        """
        live = [record for record in self.records.shapes if not record.cancelled]
        if not live or self.code.facts is not None:
            return False
        holders: set = set()
        for record in live:
            holders |= set(record.inside)
        by_path, _modules = self.code.modules()
        if any(element in holders for element in by_path.values()):
            return False
        self.findings.note(
            f"the layer holds {len(live):d} shape(s) and this run read no declaration at all — no "
            f"file of the parts holding them is in a language this checker reads and {Symbols.where} "
            "is absent — so the forms were compared with nothing: no symbol was read "
            "from the code, which is not the same as finding none"
        )
        return True

    # srs-end: FR-ARCH-990

    # implements: FR-ARCH-995
    def parts_read(self) -> None:
        """Which parts holding forms this run could conclude no absence about.

        The gate on an absence leaves those forms unfalsifiable, and a run that
        said nothing about them would read as a run that found nothing — the trap
        the whole-run reading names, one grain down. Not a rule the project
        prices, for the reason that one is not.
        """
        holes = self.code.unread()
        held = self.records.shapes_of()
        for element in sorted(held, key=parse.id_key):
            count = holes.get(element)
            if not count:
                continue
            self.findings.note(
                f"{element} holds {len(held[element]):d} shape(s) and carries {count:d} file(s) in a "
                f"language this checker does not read, with {Symbols.where} absent, so no symbol of "
                "it could be read as missing"
            )

    # srs-end: FR-ARCH-995


# implements: FR-ARCH-010
def read_model() -> tuple[dict | None, str | None]:
    """The requirement model, through the module the engine publishes it from.

    The framework promises to keep that shape stable, so nothing here learns the
    requirement format; a specification that cannot be read at all comes back as
    a sentence, because an optional layer must not die on the mandatory one's
    configuration (ADR-0092).
    """
    try:
        from srs_cli.read import view_model  # noqa: PLC0415 — read at the call, so a layer never dies on an import
    except ImportError:
        return None, (
            "srs-dd/tools/srs_cli/read/view_model.py is not here — the architecture "
            "checker reads the requirement model through it"
        )
    return view_model.Model.published()


# srs-end: FR-ARCH-010


# implements: FR-ARCH-550
def read_grounds(layer: Layer) -> dict | None:
    """What each requirement rests on — `{requirement: [(hypothesis, status), …]}`.

    Nothing where the project keeps no register. Read through the register's own
    module of the engine: the format of a record is that layer's business and not
    this one's (ADR-0092). A bet that was retired is past, and a hypothesis a bet
    names and the register does not hold is the register's own finding to report,
    not this layer's.
    """
    if not layer.grounds.is_dir():
        return None
    try:
        from srs_cli.read import grounds  # noqa: PLC0415 — read at the call: the register is an optional layer
    except ImportError:
        return None
    records = grounds.Records.read(grounds.Register(layer.root))
    hypotheses = records.hypotheses
    rests: dict[str, list[tuple[str, str]]] = {}
    for record in records.ordered():
        if record.kind != "B" or record.fields.get("status") == "retired":
            continue
        for identifier in as_list(record.fields.get("requirement")):
            for pair in _stood_on(record, hypotheses):
                if pair not in rests.setdefault(identifier, []):
                    rests[identifier].append(pair)
    for pairs in rests.values():
        pairs.sort(key=lambda pair: parse.id_key(pair[0]))
    return rests


def _stood_on(bet: object, hypotheses: dict) -> list[tuple[str, str]]:
    """The hypotheses one bet names that the register holds, each with its state."""
    stood = []
    for name in bet.grounds():
        if name not in hypotheses:
            continue
        status = hypotheses[name].fields.get("status")
        if isinstance(status, list):
            status = status[0] if status else ""
        stood.append((name, status or "?"))
    return stood


# srs-end: FR-ARCH-550


# implements: FR-ARCH-550
def stands_on(record: Record, model: dict, configuration: Configuration, rests: dict) -> list[tuple[str, str, str]]:
    """The hypotheses the obligations of one element rest on, with their state.

    In the order the specification holds its requirements. Derived from that
    record alone, as this reading has always been: what one part stands on is
    asked of the part, and a path it claims resolves to it here whether or not a
    narrower claim exists elsewhere in the layer.
    """
    one = Records([record], [], [])
    written, computed = one.carried_by(model, configuration)
    order = spec_order(model)
    standing = []
    for identifier in sorted(written[record.id] | computed[record.id], key=order):
        standing.extend((identifier, hypothesis, status) for hypothesis, status in rests.get(identifier, ()))
    return standing


# srs-end: FR-ARCH-550


# implements: FR-ARCH-110, FR-ARCH-250, CON-ARCH-020
class Map:
    """The map, generated from the records and never edited by hand.

    Under `derived` an entry the record names is bold and one computed from what
    the element owns is plain, and the map says so above the table: the two are
    different claims, and a reader deciding whether a part answers for an
    obligation has to see which one they hold.
    """

    def __init__(self, records: Records, model: dict, configuration: Configuration) -> None:
        """The map of those records against that model, written the way this project keeps them."""
        self.records = records
        self.model = model
        self.configuration = configuration

    def __repr__(self) -> str:
        """What is being mapped, which is what a lab asserts on."""
        return f"Map({self.records!r})"

    def text(self) -> str:
        """The whole file, as it is written to the layer."""
        lines = self._head()
        lines += self._parts()
        lines += self._moving()
        lines += self._inside()
        return "\n".join(lines)

    def _head(self) -> list[str]:
        """The banner that says what wrote the file, and what the table is of."""
        lines = [
            "# The map",
            "",
            ("**Generated by `srs-dd/spec arch`. Do not edit by hand — run the command and commit the result.**"),
            "",
            "What each part of this project is, what it carries and what state it is in.",
            "",
        ]
        if self.configuration.derived:
            lines += [
                (
                    "Requirements are derived: an entry in **bold** is one the record names, "
                    "an entry in plain text one computed from what the element owns."
                ),
                "",
            ]
        return lines

    # implements: FR-ARCH-650
    def _parts(self) -> list[str]:
        """One row per part: where it sits, what it carries, and what it answers for."""
        known = {entry["id"]: entry for entry in self.model["requirements"]}
        _written, computed = self.records.carried_by(self.model, self.configuration)
        order = spec_order(self.model)
        inside, place = self.records.sits_inside(), self.configuration.placed()
        lines = ["| Element | Status | Where | Carries | Requirements |", "|---|---|---|---|---|"]
        carrying: set = set()
        for record in self.records.ordered():  # implements: INV-SPEC-090
            carries = ", ".join(f"`{path}`" for path in record.carries) or "—"
            named = record.requirements
            extra = sorted(computed[record.id] - set(named), key=order)
            shown = ", ".join([f"**{identifier}**" for identifier in named] + extra) or "—"
            held = set(named) | set(extra)
            carrying |= held
            live = sum(1 for identifier in held if known.get(identifier, {}).get("status") in REALIZED)
            where = (
                ", ".join(
                    [f"inside **{other}**" for other in inside.get(record.id, ())]
                    + ([f"level {place[record.id]:d}"] if record.id in place else [])
                )
                or "—"
            )
            lines.append(
                f"| **{record.id}** {record.title} | `{record.status or '?'}` | {where} | "
                f"{carries} | {shown} ({live:d} realized) |"
            )
        lines.append("")
        lines.append(
            f"{len(self.records.elements):d} elements, carrying {len(carrying):d} of the "
            f"{len(self.model['requirements']):d} requirements this specification holds."
        )
        lines.append("")
        return lines

    # srs-end: FR-ARCH-650

    # implements: FR-ARCH-400
    def _moving(self) -> list[str]:
        """What is being redrawn: only the moves in force, and no section where there are none (ADR-0043)."""
        live = [
            record
            for record in sorted(self.records.moves, key=lambda record: parse.id_key(record.id))
            if record.status not in MOVE_CLOSED
        ]
        if not live:
            return []
        lines = [
            "## What is moving",
            "",
            "| Move | Status | From | To | What moves |",
            "|---|---|---|---|---|",
        ]
        for record in live:
            moves = ", ".join(f"`{path}`" for path in record.listed("moves")) or "—"
            lines.append(
                f"| **{record.id}** {record.title} | `{record.status or '?'}` | "
                f"{', '.join(record.listed('from')) or '—'} | "
                f"{', '.join(record.listed('to')) or '—'} | {moves} |"
            )
        lines.append("")
        return lines

    # srs-end: FR-ARCH-400

    # implements: FR-ARCH-850
    def _inside(self) -> list[str]:
        """What each part is made of inside.

        No section where the layer holds no form, so a layer that has not adopted
        the grain reads exactly as it did (ADR-0053).
        """
        live = [
            record
            for record in sorted(self.records.shapes, key=lambda record: parse.id_key(record.id))
            if not record.cancelled
        ]
        if not live:
            return []
        lines = [
            "## What the parts are made of inside",
            "",
            "| Shape | Status | Inside | Answers for | Owns | Holds |",
            "|---|---|---|---|---|---|",
        ]
        lines.extend(
            self._form(record)
            for record in sorted(
                live,
                key=lambda record: (
                    parse.id_key(record.inside[0] if record.inside else "E-0"),
                    parse.id_key(record.id),
                ),
            )
        )
        lines.append("")
        return lines

    @staticmethod
    def _form(record: Record) -> str:
        """One row of the table of forms."""
        return (
            f"| **{record.id}** {record.title} | `{record.status or '?'}` | "
            f"{', '.join(f'**{name}**' for name in record.inside) or '—'} | "
            f"{', '.join(record.requirements) or '—'} | "
            f"{', '.join(f'`{name}`' for name in record.owns) or '—'} | "
            f"{', '.join(record.holds) or '—'} |"
        )

    # srs-end: FR-ARCH-850


# srs-end: FR-ARCH-110, FR-ARCH-250, CON-ARCH-020


# implements: FR-ARCH-100
class Audit:
    """Every rule of the layer, in the one order their findings are read in.

    One object because the rules read each other's work — a prohibition that
    resolves to nothing stops the pairs being judged at all — and because the
    order is itself a published fact: it is what a reader of a run sees.
    """

    def __init__(self, reading: Reading) -> None:
        """A judgement of that reading, by the four groups of rules it is made of."""
        self.reading = reading
        self.parts = RecordRules(reading)
        self.dependencies = DependencyRules(reading)
        self.moves = MoveRules(reading)
        self.forms = ShapeRules(reading)

    def __repr__(self) -> str:
        """What is being judged, which is what a lab asserts on."""
        return f"Audit({self.reading.records!r})"

    def judge(self) -> None:
        """Run every rule, in the order the findings of each are read in."""
        stale = self.reading.supplied.stale
        stale_symbols = self.reading.supplied.stale_symbols
        self.parts.shape()
        self.parts.dependencies_resolve()
        self.parts.ownership()
        self.parts.contested()
        self.parts.designed_built()
        self.parts.carriers_exist()
        self.dependencies.conformance()
        self.dependencies.code_read()
        self.dependencies.units_declared()
        # implements: FR-ARCH-740
        # Said with the findings rather than swallowed: a run that used no facts must not
        # read like one that found nothing wrong with them.
        if stale:
            self.reading.findings.note(stale)
        # srs-end: FR-ARCH-740
        self.dependencies.cycles()
        self.dependencies.forbidden()
        self.dependencies.layers()
        self.dependencies.forbidden_imports()
        self.dependencies.only()
        self.dependencies.interfaces()
        self.parts.protects()
        self.parts.grounded(read_grounds(self.reading.layer) or {})
        self.moves.shape()
        self.moves.resolve()
        self.moves.state()
        self.forms.shape()
        self.forms.resolve()
        self.forms.closure()
        self.forms.empty()
        self.forms.state_contested()
        self.forms.cycles()
        self.forms.symbols_declared()
        self.forms.symbols_claimed()
        self.forms.entries()
        self.forms.built()
        # The whole-run reading speaks alone: with no file of those parts read, every part
        # holding a form is in the list below and the sentence is the same one.
        if not self.forms.symbols_read():
            self.forms.parts_read()
        if stale_symbols:
            self.reading.findings.note(stale_symbols)
        self.parts.decisions()


# srs-end: FR-ARCH-100


class Design:
    """What a reading printed for a person is computed from, read once however many ask.

    The four readings below are the layer read as a design rather than as a
    description: the cut nobody has written yet, what moving to a design would
    cost, what a cut costs in links, and what most constrains it. None of them
    is a check and none of them writes — the difference between a design and
    what is built is the normal state of designing (ADR-0043).
    """

    def __init__(self, layer: Layer, configuration: Configuration, model: dict, supplied: Supplied) -> None:
        """The layer, its own pricing of the rules, the specification's model, and the facts beside the code."""
        self.layer = layer
        self.configuration = configuration
        self.model = model
        self.supplied = supplied

    def __repr__(self) -> str:
        """The layer being read, so a failure in a lab says which one."""
        return f"Design({self.layer.arch})"

    @cached_property
    def records(self) -> Records:
        """The records written in the layer. Three of the four readings need them, and one does not."""
        return Records.read(self.layer)

    @cached_property
    def order(self) -> object:
        """A sort key placing identifiers the way the specification does."""
        return spec_order(self.model)

    @cached_property
    def standing(self) -> list:
        """Every requirement the specification still holds, in the order it declares them."""
        return [entry for entry in self.model["requirements"] if entry.get("status") not in CANCELLED]

    @cached_property
    def incoming(self) -> dict:
        """Who links to each requirement, as the model publishes it."""
        return self.model.get("incoming", {})

    @cached_property
    def links(self) -> list:
        """Every link between two requirements, as pairs.

        Read off what the model publishes under `incoming` — the one place that
        holds them all, so no list of link fields is copied here.
        """
        pairs = []
        for target, named in sorted(self.incoming.items()):
            pairs.extend((entry[1], target) for entry in named if len(entry) == LINK_PARTS)
        return pairs

    def ranked(self, pool: list) -> list:
        """Those requirements, the most constrained first.

        Incoming links first — over this repository the ones that took part in
        an architecture decision carry three times as many — and the type as the
        tie-break, because an interface or an invariant constrains structure by
        construction.
        """
        return sorted(
            pool,
            key=lambda entry: (
                -len(self.incoming.get(entry["id"], [])),
                DRIVER_WEIGHT.get(entry["id"].split("-")[0], UNWEIGHTED),
                entry["id"],
            ),
        )

    def parts_cut(self) -> Price:
        """The cut the layer holds: one group per element in force, holding what it carries."""
        holdings = self.records.holdings(self.model, self.configuration)
        groups, titles = {}, {}
        for record in self.records.elements:
            if record.cancelled:
                continue
            groups[record.id] = holdings[record.id]
            titles[record.id] = record.title
        return Price(self, groups, "The parts the layer holds", titles)

    def areas_cut(self) -> Price:
        """The cut the specification already made: one group per area."""
        groups: dict = {}
        for requirement in self.standing:
            area = requirement.get("area") or requirement["id"].split("-")[1]
            groups.setdefault(area, set()).add(requirement["id"])
        return Price(self, groups, "The areas the specification declares")

    # implements: FR-ARCH-580
    def proposed_cut(self, seeds: list) -> Price:
        """A cut from the links themselves.

        Every requirement joins the driver it is nearest to over the links, a tie
        going to the lower identifier, and whatever no driver reaches forms the
        remainder. One walk from all the seeds at once, so the result is the same
        on every run.
        """
        neighbours: dict = {}
        for source, target in self.links:
            neighbours.setdefault(source, set()).add(target)
            neighbours.setdefault(target, set()).add(source)
        standing = [entry["id"] for entry in self.standing]
        nearest: dict = {}
        frontier = [(0, seed, seed) for seed in seeds if seed in set(standing)]
        while frontier:
            step: list = []
            for distance, seed, identifier in sorted(frontier):
                if identifier in nearest:
                    continue
                nearest[identifier] = seed
                step.extend(
                    (distance + 1, seed, other)
                    for other in sorted(neighbours.get(identifier, ()))
                    if other not in nearest
                )
            frontier = [item for item in step if item[2] not in nearest]
        groups: dict = {}
        for identifier in standing:
            groups.setdefault(nearest.get(identifier, "—"), set()).add(identifier)
        return Price(self, groups, "The cut the links suggest")

    # srs-end: FR-ARCH-580

    def seeds(self) -> list:
        """The drivers a proposed cut is grown from."""
        return [entry["id"] for entry in self.ranked(self.model["requirements"])[:LEADING]]


# implements: FR-ARCH-540
class Draft:
    """A cut to argue with, and never a cut.

    The files no part carries, grouped by the directory they sit in, each group
    written out as a record to rename, split, merge and paste in. The join is the
    checker's own — what `carrier-unclaimed` reports, read the other way round —
    so a project adopting the layer on a mature codebase starts from the
    specification's own answer instead of from a blank file.
    """

    def __init__(self, design: Design) -> None:
        """The draft the files of that design's layer make."""
        self.design = design

    def __repr__(self) -> str:
        """How many directories the draft grouped, which is what it says first."""
        return f"Draft({len(self.groups):d})"

    @cached_property
    def groups(self) -> dict:
        """The files no part carries and the requirements that name them, by directory."""
        carried = self.design.records.live_carriers()
        found: dict = {}
        for requirement in self.design.model["requirements"]:
            if requirement.get("status") not in REALIZED:
                continue
            for path in requirement.get("code") or []:
                if owner_of(path, carried) is not None:
                    continue
                group = found.setdefault(PurePosixPath(path).parent.as_posix(), {"files": [], "requirements": []})
                if path not in group["files"]:
                    group["files"].append(path)
                if requirement["id"] not in group["requirements"]:
                    group["requirements"].append(requirement["id"])
        return found

    @cached_property
    def first(self) -> int:
        """The number the first drafted record takes: a step past the highest the layer holds."""
        numbers = sorted(int(record.id.split("-")[1]) for record in self.design.records.elements) or [0]
        return numbers[-1] + STEP

    def text(self) -> str:
        """The draft as it is printed, or the one sentence that says there is nothing to draft."""
        said = []
        unread = self.design.records.unread
        if unread:
            said.append(
                f"{len(unread):d} record(s) could not be read and are not accounted for here; "
                "the checker names them.\n\n"
            )
        if not self.groups:
            said.append("Every file a realized requirement names is carried by a part: there is nothing to draft.\n")
            return "".join(said)
        said.append(
            f"A draft cut, printed and never written: {len(self.groups):d} "
            f"director{'y' if len(self.groups) == 1 else 'ies'} holding files no part carries.\n"
            "A part has a responsibility and a name, and neither is computable — rename, split and "
            "merge these, then write what survives with `srs-dd/spec arch --add E`.\n\n"
        )
        number = self.first
        for where in sorted(self.groups):
            said.append(self.record(where, number))
            number += STEP
        return "".join(said)

    def record(self, where: str, number: int) -> str:
        """One group written out as the record a person edits into the layer."""
        group = self.groups[where]
        files = ", ".join(sorted(group["files"]))
        held = ", ".join(sorted(group["requirements"], key=self.design.order))
        return (
            f"### E-{number:03d} — <what {where} is responsible for>\n\n"
            f"```yaml\nstatus: built\ncarries: [{files}]\n"
            f"requirements: [{held}]\n"
            "depends_on: []\ninterface: <how this part is reached from outside>\n```\n\n"
            '<One sentence: what this part answers for. An "and" in it is two parts.>\n\n'
        )


# srs-end: FR-ARCH-540


# implements: FR-ARCH-350
class Plan:
    """What moving to the designed parts and forms requires.

    Files changing hands with both ends named, obligations changing part, and the
    dependencies the design adds and drops. Printed and reported as nothing: the
    difference is the normal state of designing (ADR-0043).
    """

    def __init__(self, design: Design) -> None:
        """The plan that design's proposed records make."""
        self.design = design

    def __repr__(self) -> str:
        """How many records are designed and unbuilt, which is what the plan is about."""
        return f"Plan({len(self.parts) + len(self.forms):d})"

    @cached_property
    def parts(self) -> list:
        """The parts designed and not yet built, in the order a person reads identifiers."""
        return sorted(
            (record for record in self.design.records.elements if record.designed),
            key=lambda record: parse.id_key(record.id),
        )

    @cached_property
    def forms(self) -> list:
        """The forms designed and not yet built."""
        return sorted(
            (record for record in self.design.records.shapes if record.designed),
            key=lambda record: parse.id_key(record.id),
        )

    @cached_property
    def owners(self) -> dict:
        """Which part carries each path today. Built parts only: a design owns nothing yet."""
        return self.design.records.live_carriers()

    @cached_property
    def holdings(self) -> dict:
        """What each record carries, whether the record says so or the configuration computes it."""
        return self.design.records.holdings(self.design.model, self.design.configuration)

    @cached_property
    def holders(self) -> dict:
        """Which built part carries each obligation today."""
        found: dict = {}
        for record in self.design.records.elements:
            if record.cancelled or record.designed:
                continue
            for identifier in self.holdings[record.id]:
                found.setdefault(identifier, []).append(record.id)
        return found

    @cached_property
    def declared(self) -> dict:
        """The dependencies the records declare."""
        return self.design.records.declared_dependencies()

    @cached_property
    def titles(self) -> dict:
        """Each part's title, for naming the ones a design dissolves."""
        return {record.id: record.title for record in self.design.records.elements}

    def text(self) -> str:
        """The whole plan as it is printed, section by section."""
        said = self.notes()
        if not self.parts and not self.forms:
            said.append("No part and no form is designed and unbuilt, so there is nothing to move.\n")
            return "".join(said)
        said += self.moving() + self.forming() + self.dissolving()
        return "".join(said)

    def notes(self) -> list:
        """The records this run could not read, and what the rules say of a part it read half of."""
        said = []
        unread = self.design.records.unread
        if unread:
            said.append(
                f"{len(unread):d} record(s) could not be read and are not in this plan; the checker names them.\n"
            )
        # implements: FR-ARCH-995
        findings = Findings(self.design.configuration)
        ShapeRules(
            Reading(self.design.layer, self.design.configuration, self.design.model, findings, self.design.supplied)
        ).parts_read()
        said.extend(f"note: {text}\n" for text in findings.reports)
        # srs-end: FR-ARCH-995
        return said

    def moving(self) -> list:
        """Every designed part, with the files and the obligations that change hands."""
        said = [
            "What moving to the designed parts requires. Printed, never decided: the records stay the author's.\n"
            if self.parts
            else "No part is designed and unbuilt, so no file and no obligation changes hands.\n"
        ]
        for record in self.parts:
            said.append(f"\n{record.id} — {record.title}\n")
            said.extend(self.file(path) for path in record.carries)
            said.extend(
                self.holds(identifier) for identifier in sorted(self.holdings[record.id], key=self.design.order)
            )
            said.extend(
                f"    needs {target} — a dependency the built parts do not have\n"
                for target in sorted(self.declared.get(record.id, ()), key=parse.id_key)
            )
        return said

    def file(self, path: str) -> str:
        """One file of a design, with the part it leaves or the reason it leaves none."""
        clean = path.rstrip("/")
        # Absent before owned: a path nobody has changes no hands, and resolving it would
        # name the part carrying the directory above it as losing a file it never held.
        if not self.design.layer.holds(clean):
            return f"    file  {clean} — not in the repository yet\n"
        carrier = owner_of(clean, self.owners)
        if carrier is None:
            return f"    file  {clean} — no part owns it today\n"
        return f"    file  {clean} — from {', '.join(sorted(self.owners[carrier], key=parse.id_key))}\n"

    def holds(self, identifier: str) -> str:
        """One obligation of a design, with the part that answers for it today."""
        where = ", ".join(sorted(self.holders.get(identifier, ()), key=parse.id_key))
        return f"    holds {identifier} — {f'from {where}' if where else 'no part carries it today'}\n"

    # implements: FR-ARCH-970
    # The same question one grain down, and the one a design is read for: what it would cost to
    # get to the designed form. Printed with the parts, because a design is commonly both.
    def forming(self) -> list:
        """Every designed form, with the symbols, the operations and the state it is missing."""
        if not self.forms:
            return []
        code = Code(self.design.layer, self.design.records, self.design.supplied.symbols)
        by_part = code.by_part()
        holes = code.unread()
        answered = code.answered_by()
        owned = self.state_owners()
        said = ["\nWhat moving to the designed forms requires.\n"]
        for record in self.forms:
            said.append(f"\n{record.id} — {record.title}\n")
            said.extend(self.symbols(record, code.scope(record, by_part), holes))
            said.extend(self.answers(record, answered))
            said.extend(self.state(record, owned))
        return said

    @staticmethod
    def symbols(record: Record, held: set, holes: dict) -> list:
        """The symbols this form names that its own part does not declare yet."""
        # implements: CON-ARCH-040
        # Nothing is said to be missing from a part this run read only half of: the plan is
        # read to decide what to write, and a function it calls absent is there.
        if any(holes.get(element) for element in record.inside):
            return []
        # srs-end: CON-ARCH-040
        return [
            f"    symbol {name} — {' or '.join(record.inside) or 'its part'} does not declare it yet\n"
            for name in record.symbols_named()
            if name not in held
        ]

    @staticmethod
    def answers(record: Record, answered: dict) -> list:
        """The operations this form names that its own types do not answer to yet."""
        said = []
        for operation in record.shape:
            missing = [
                name
                for name in record.names
                if not any(operation in answered.get((element, name), ()) for element in record.inside)
            ]
            if missing:
                said.append(f"    answers {operation} — {', '.join(missing)} does not answer to it yet\n")
        return said

    def state_owners(self) -> dict:
        """Which form owns each piece of state today."""
        found: dict = {}
        for record in self.design.records.shapes:
            if record.cancelled:
                continue
            for state in record.owns:
                found.setdefault(state, []).append(record.id)
        return found

    @staticmethod
    def state(record: Record, owned: dict) -> list:
        """The state this form claims that another form owns today."""
        said = []
        for state in record.owns:
            others = [identifier for identifier in owned.get(state, ()) if identifier != record.id]
            if others:
                said.append(f"    state  {state} — owned by {', '.join(sorted(others, key=parse.id_key))} today\n")
        return said

    # srs-end: FR-ARCH-970

    def dissolving(self) -> list:
        """A built part the design claims every file of is being dissolved, and its edges go with it."""
        claimed: dict = {}
        for record in self.parts:
            for path in record.carries:
                claimed.setdefault(path.rstrip("/"), []).append(record.id)
        gone = []
        for record in self.design.records.elements:
            if record.cancelled or record.designed:
                continue
            paths = [path.rstrip("/") for path in record.carries]
            if paths and all(owner_of(path, claimed) is not None for path in paths):
                gone.append(record.id)
        if not gone:
            return []
        said = ["\nFalls away:\n"]
        for identifier in sorted(gone, key=parse.id_key):
            said.append(
                f"    {identifier} — {self.titles.get(identifier, identifier)} keeps no file of its own "
                "under the design\n"
            )
            said.extend(
                f"    {identifier} → {target} — the dependency goes with it\n"
                for target in sorted(self.declared.get(identifier, ()), key=parse.id_key)
            )
        return said


# srs-end: FR-ARCH-350


# implements: FR-ARCH-570
class Price:
    """What one cut costs: links with both ends inside a group, links leaving it, links arriving.

    A cut is {name: {requirement, …}}, and a requirement in no group is counted
    once at the end, because a cut that covers less than the specification is the
    first thing to say.
    """

    def __init__(self, design: Design, groups: dict, title: str, titles: dict | None = None) -> None:
        """That cut, under that title, with the names a reader is shown beside each group."""
        self.design = design
        self.groups = groups
        self.title = title
        self.titles = titles or {}

    def __repr__(self) -> str:
        """The title, which is what this reading of a cut is called."""
        return f"Price({self.title})"

    @cached_property
    def member(self) -> dict:
        """Which group each requirement is in."""
        return {identifier: name for name, held in self.groups.items() for identifier in held}

    @cached_property
    def rows(self) -> dict:
        """Per group: links with both ends inside it, links leaving it, links arriving."""
        counted = {name: {"inside": 0, "out": 0, "in": 0} for name in self.groups}
        for source, target in self.design.links:
            here, there = self.member.get(source), self.member.get(target)
            if here is None and there is None:
                continue
            if here == there:
                counted[here]["inside"] += 1
                continue
            if here is not None:
                counted[here]["out"] += 1
            if there is not None:
                counted[there]["in"] += 1
        return counted

    @cached_property
    def uncovered(self) -> list:
        """The requirements this cut covers nowhere, in the order a person reads identifiers."""
        return sorted(
            (entry["id"] for entry in self.design.standing if entry["id"] not in self.member),
            key=parse.id_key,
        )

    def text(self) -> str:
        """The price of this cut, widest group first.

        The reading is comparative, so the order is the one that puts the parts
        worth arguing about at the top.
        """
        # Distinct, not the sum: a requirement two parts both answer for is covered once, and
        # the sum would say the cut covers more than the specification holds.
        covered = len(set().union(*self.groups.values()) if self.groups else set())
        said = [
            (
                f"{self.title} — {len(self.groups):d} group(s), {covered:d} of "
                f"{len(self.design.standing):d} requirements covered.\n"
                "Links with both ends inside a group, then leaving it, then arriving.\n\n"
            )
        ]
        widest = sorted(self.groups, key=lambda named: (-len(self.groups[named]), named))
        said.extend(self.row(name) for name in widest)
        if self.uncovered:
            named = ", ".join(self.uncovered[:NAMED]) + (", …" if len(self.uncovered) > NAMED else "")
            said.append(f"\n{len(self.uncovered):d} requirement(s) in no group: {named}\n")
        return "".join(said)

    def row(self, name: str) -> str:
        """One group's line: what it holds, and the links inside, out and in."""
        count = self.rows[name]
        beside = f"   {self.titles[name]}" if name in self.titles else ""
        return (
            f"{name:<12} {len(self.groups[name]):4d} held · {count['inside']:4d} inside · "
            f"{count['out']:4d} out · {count['in']:4d} in{beside}\n"
        )


# srs-end: FR-ARCH-570


# implements: FR-ARCH-210, FR-ARCH-860
class Drivers:
    """The requirements that lead, by what makes a requirement drive structure.

    Over one part, the same ranking over the obligations that part carries: a part
    carrying eighty-one of them is not designed inside by reading all eighty-one
    (ADR-0053). Candidates for a person to accept: the trade-off nobody wrote
    down is not in the model to be found.
    """

    def __init__(self, design: Design, element: str | None = None) -> None:
        """The drivers of the whole cut, or the ones inside one part."""
        self.design = design
        self.element = element

    def __repr__(self) -> str:
        """The part this ranking is over, or the cut as a whole."""
        return f"Drivers({self.element or 'the cut'})"

    @cached_property
    def record(self) -> Record | None:
        """The part asked about, or nothing — including where none was asked about."""
        if self.element is None:
            return None
        return next((record for record in self.design.records.elements if record.id == self.element), None)

    def report(self) -> tuple[str, str, int]:
        """The ranking, or the refusal where the layer holds no part of that name."""
        if self.element is not None and self.record is None:
            return "", f"no element {self.element}\nusage: srs-dd/spec arch --drivers [E-NNN]", 2
        return self.text().rstrip("\n"), "", 0

    def text(self) -> str:
        """The ranked requirements, the most constrained first, under the heading of the question asked."""
        pool = self.design.model["requirements"]
        said = []
        if self.record is None:
            said.append(
                "Architectural drivers, most constrained first. A design is worked against a few of "
                "these, not all of them.\n\n"
            )
        else:
            carries = self.design.records.holdings(self.design.model, self.design.configuration)
            pool = [entry for entry in pool if entry["id"] in (carries.get(self.element) or set())]
            said.append(
                f"What most constrains the form inside {self.element} — {self.record.title}, of the "
                f"{len(pool):d} obligation(s) it carries.\nA form is designed against a few of these, "
                "not all of them.\n\n"
            )
        said.extend(
            f"{entry['id']} — {entry['title']} ({entry['path']}, {entry['status']})\n"
            f"    {len(self.design.incoming.get(entry['id'], [])):d} incoming, "
            f"type {entry['id'].split('-')[0]}\n"
            for entry in self.design.ranked(pool)[:LEADING]
        )
        return "".join(said)


# srs-end: FR-ARCH-210, FR-ARCH-860


# implements: FR-ARCH-100, IF-ARCH-020
class Arch:
    """The architecture layer as a caller asks for it: the check, and the parts named to a person.

    Every reading answers with what a caller redirects, what belongs beside it,
    and the number the run ends on. A project that keeps no layer is a call that
    could not run rather than one that failed.
    """

    def __init__(self, layer: Layer | None = None) -> None:
        """The readings of that layer, or of the one this package is installed in."""
        self.layer = layer if layer is not None else Layer()

    def __repr__(self) -> str:
        """The layer being read."""
        return f"Arch({self.layer.arch})"

    def absent(self) -> tuple[str, str, int]:
        """The refusal where this project keeps no layer at all.

        The layer is optional, and a project without it is told so rather than
        shown a traceback.
        """
        return (
            "",
            (
                f"arch/ directory not found: {self.layer.arch}\nThe architecture layer is optional; "
                "install it with tools/srs_init.py --arch yes."
            ),
            2,
        )

    def read(self) -> tuple[Configuration, dict, list, Units | None, str | None, Symbols | None, str | None]:
        """Everything a reading of this layer is computed from, or the fault that stopped it."""
        configuration = Configuration.load(self.layer)
        model, problem = read_model()
        if problem:
            raise SetupError(problem)
        edges = read_edges(self.layer)
        # implements: FR-ARCH-740, FR-ARCH-750
        units, stale = Units.read(self.layer)
        # srs-end: FR-ARCH-740, FR-ARCH-750
        # implements: IF-ARCH-120
        symbols, stale_symbols = Symbols.read(self.layer)
        # srs-end: IF-ARCH-120
        return configuration, model, edges, units, stale, symbols, stale_symbols

    def report(self, *, write: bool = True, strict: bool = False) -> tuple[str, str, int]:
        """The check of the layer, rule by rule, and the map rewritten unless it was asked not to be."""
        if not self.layer.present:
            return self.absent()
        try:
            configuration, model, edges, units, stale, symbols, stale_symbols = self.read()
        except SetupError as exc:
            return "", str(exc), 2
        findings = Findings(configuration)
        supplied = Supplied(edges, units, symbols, stale, stale_symbols)
        reading = Reading(self.layer, configuration, model, findings, supplied)
        records = reading.records
        Audit(reading).judge()
        said = [f"warning: {text}" for text in findings.warnings]
        said += [f"note: {text}" for text in findings.reports]
        said += [f"error: {text}" for text in findings.errors]
        counted = (f" Moves: {len(records.moves):d}." if records.moves else "") + (
            f" Shapes: {len(records.shapes):d}." if records.shapes else ""
        )
        if findings.errors:
            said.append("")
            said.append(
                f"Elements: {len(records.elements):d}.{counted} "
                f"Errors: {len(findings.errors):d}. (srs_arch {__version__})"
            )
            return "\n".join(said), "", 1
        if write:
            self.layer.map.write_text(Map(records, model, configuration).text(), encoding="utf-8")
        said.append(
            f"Elements: {len(records.elements):d}.{counted} Errors: 0. "
            f"Warnings: {len(findings.warnings):d}."
            f"{' Map rewritten: arch/90-map.md.' if write else ''} (srs_arch {__version__})"
        )
        if strict and findings.warnings:
            said.append(f"strict mode: {len(findings.warnings):d} warning(s) treated as errors.")
            return "\n".join(said), "", 1
        return "\n".join(said), "", 0

    # implements: FR-ARCH-270
    def citations(self, wanted: list[str]) -> tuple[str, str, int]:
        """Name these parts as a person is told them, one line each."""
        if not self.layer.present:
            return self.absent()
        return Records.read(self.layer).cite(wanted)

    # srs-end: FR-ARCH-270

    def design(self) -> tuple[Design | None, tuple[str, str, int] | None]:
        """Everything a printed reading is computed from, or the refusal that stopped it.

        A layer the project does not keep, and a specification that cannot be
        read at all, are calls that could not run rather than calls that failed.
        """
        if not self.layer.present:
            return None, self.absent()
        try:
            configuration, model, edges, units, stale, symbols, stale_symbols = self.read()
        except SetupError as exc:
            return None, ("", str(exc), 2)
        supplied = Supplied(edges, units, symbols, stale, stale_symbols)
        return Design(self.layer, configuration, model, supplied), None

    # implements: FR-ARCH-540
    def draft(self) -> tuple[str, str, int]:
        """The cut proposed from the files no part carries."""
        design, refused = self.design()
        if refused is not None:
            return refused
        return Draft(design).text().rstrip("\n"), "", 0

    # srs-end: FR-ARCH-540

    # implements: FR-ARCH-350
    def plan(self) -> tuple[str, str, int]:
        """What moving to the designed parts and forms requires."""
        design, refused = self.design()
        if refused is not None:
            return refused
        return Plan(design).text().rstrip("\n"), "", 0

    # srs-end: FR-ARCH-350

    # implements: FR-ARCH-570, FR-ARCH-580
    def price(self, kind: str) -> tuple[str, str, int]:
        """What a cut costs: the parts the layer holds, the areas the specification declares, or one proposed."""
        design, refused = self.design()
        if refused is not None:
            return refused
        if kind == "areas":
            return design.areas_cut().text().rstrip("\n"), "", 0
        if kind == "proposed":
            seeds = design.seeds()
            said = (
                f"A cut proposed from the links, seeded by the drivers: {', '.join(seeds)}.\n"
                "Printed, never written — a part has a responsibility and a name, and neither is "
                "computable.\n\n"
            ) + design.proposed_cut(seeds).text()
            return said.rstrip("\n"), "", 0
        return design.parts_cut().text().rstrip("\n"), "", 0

    # srs-end: FR-ARCH-570, FR-ARCH-580

    # implements: FR-ARCH-210, FR-ARCH-860
    def drivers(self, element: str | None = None) -> tuple[str, str, int]:
        """The requirements that most constrain the cut, or the ones inside one part."""
        design, refused = self.design()
        if refused is not None:
            return refused
        return Drivers(design, element).report()

    # srs-end: FR-ARCH-210, FR-ARCH-860


# srs-end: FR-ARCH-100, IF-ARCH-020
