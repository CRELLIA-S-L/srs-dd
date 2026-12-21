#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""Install, adopt, or upgrade the SRS-DD skeleton in a target repository.

Run from a clone of the framework repository:

    python3 tools/srs_init.py ../my-project
    python3 tools/srs_init.py ../my-project --defaults --ci github

Three modes, detected from the target and overridable with `--mode fresh|adopt`:
**fresh**, no specification, lays out the whole skeleton; **adopt**, a specification
without `specs/srs-config.json`, validates it first and installs tooling only;
**upgrade**, a configuration present, refreshes the tooling and prints the version
transition with the changelog notes.

Everything the framework owns lives under srs-dd/ and is rewritten whole by every
upgrade; the hook, the pipelines, the guides and .gitattributes are starters written
once, bar the region of AGENTS.md between the markers. A project's requirements are
never touched. `--dry-run` writes nothing and prints the list a real run would
produce. Interactive unless `--defaults`; the specification's language arrives as word
lists, or through the `srs-init` skill.

Exit codes: 0 success · 1 checker errors in the target, or a failure after adopt's
point of no return · 2 refused before any change · 3 adopt refused or rolled back.
"""

# file implements: NFR-SPEC-010, CON-SPEC-030

import sys

# A cached module is validated by (mtime, size) alone, so a version string that changes
# without changing the size can be served stale. This line stays above the import.
sys.dont_write_bytecode = True

import argparse                                            # noqa: E402
import datetime                                            # noqa: E402
import json                                                # noqa: E402
import os                                                  # noqa: E402
import re                                                  # noqa: E402
import subprocess                                          # noqa: E402

# The shipped tools live in the framework's directory, two doors down from
# this installer, which never ships.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                os.pardir, "srs-dd", "tools"))
from srs_cli.read.check import (DEFAULTS, DEFAULT_AREAS,    # noqa: E402
                                __version__,
                                Checker, Project, Specification,
                                RE_ANNOTATION, RE_END, TYPES, RE_AREA_NAME,
                                SKIP_FILES, SKIP_DIRS)
from srs_cli.ops.base import Repository                    # noqa: E402
from srs_cli.read import parse as srs_parse                # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PLACEHOLDER_NAME = "<Your Project Name>"
# implements: IF-SPEC-040
RE_AREA = RE_AREA_NAME
# Composed from TYPES and the area grammar, not from the pattern the checker
# builds out of a configuration, which is bound to that project's own areas.
RE_STRICT_ID = re.compile(r"^(?:%s)-%s-%s$"   # implements: INV-SPEC-080
                          % ("|".join(TYPES), srs_parse.AREA, srs_parse.NUMBER))
# srs-end: IF-SPEC-040
RE_VERSION = re.compile(r'^__version__\s*=\s*"([^"]+)"', re.M)

# What an adopt that crashed under 0.25.0 or earlier left in a target: the
# checker it copied in to validate the existing specification before writing
# anything. Nothing writes it now — the validation reads the target in this
# process — and the name is kept because such a directory is still ours.
ADOPT_LEFTOVER = ".srs_check_adopt.py"
# The checker's wording for the one key a specification written before 0.26.0
# cannot carry. Defined in srs-dd/tools/srs_cli/read/check.py; what holds
# this copy to it is the adopt in tests/installer-smoke.sh, which has
# nothing else wrong.
MISSING_DATE = "required key 'created' is missing"

# Starter files a target edits into its own specification. Deliberately not specs/,
# which holds this framework's own requirements.
# implements: CON-SPEC-020
SKELETON = "skeleton"
# srs-end: CON-SPEC-020

# Where a target upgrades from when this clone has no remote of its own.
DEFAULT_FRAMEWORK_URL = "https://github.com/CRELLIA-S-L/srs-dd.git"

# What the specification skeleton is made of. Anything else under
# skeleton/specs/ in the framework clone is not ours to ship.
SKELETON_SUFFIXES = (".md", ".json", ".gitkeep")

# implements: FR-INIT-320
# The framework's directory in a target, rewritten whole by every upgrade; here it is
# the source the installer copies (ADR-0039).
SRS_DIR = "srs-dd"
SRS_TOOLS = os.path.join(SRS_DIR, "tools")
# implements: FR-INIT-420
# The command and the package behind it. Read as a directory rather than
# listed by name: the set of operations is written in that directory and
# nowhere else, so a list here would be a second place for the same fact,
# and the day it drifted an operation would stop arriving with nothing
# anywhere to say so.
COMMAND = os.path.join(SRS_DIR, "spec")
ENGINE = os.path.join(SRS_TOOLS, "srs_cli")
# srs-end: FR-INIT-420
SPEC_STANDARD = os.path.join(SRS_DIR, "standard.md")
METHOD = os.path.join(SRS_DIR, "method.md")
GUIDE_SOURCE = os.path.join(SRS_DIR, "guide.md")
DIR_README = os.path.join(SRS_DIR, "README.md")
# Copied into every target with the tools, whatever layers it keeps.
DIR_FILES = (DIR_README, os.path.join(SRS_DIR, "LICENSE"), SPEC_STANDARD,
             METHOD, GUIDE_SOURCE)
# srs-end: FR-INIT-320
# implements: FR-INIT-370
# The one place of the framework's inside a file of the project's: the
# region of AGENTS.md between these lines holds the framework's guide.
REGION_BEGIN = "<!-- srs-dd -->"
REGION_END = "<!-- /srs-dd -->"
# srs-end: FR-INIT-370
# The decision template, kept beside the decisions it shapes so this repository's
# authors see the copy a target gets.
# implements: INV-SKILL-010
ADR_TEMPLATE = os.path.join("specs", "adr", "template.md")
# srs-end: INV-SKILL-010

# The register is optional, and its presence in a target is read from the configuration
# on disk — the only answer that cannot disagree with itself.
GROUNDS_STANDARD = os.path.join(SRS_DIR, "grounds.md")
GROUNDS_CONFIG = os.path.join("grounds", "grounds-config.json")
GROUNDS_TOOLS = (os.path.join("srs_cli", "read", "grounds.py"),
                 os.path.join("srs_cli", "ops", "grounds.py"))
GROUNDS_SKILLS = ("srs-bet",)

# The architecture layer: optional in the same way, its presence read from
# its own configuration file for the same reason (ADR-0023).
ARCH_STANDARD = os.path.join(SRS_DIR, "arch.md")
ARCH_CONFIG = os.path.join("arch", "arch-config.json")
ARCH_TOOLS = (os.path.join("srs_cli", "read", "arch.py"),
              os.path.join("srs_cli", "read", "arch_doc.py"),
              os.path.join("srs_cli", "ops", "arch.py"),
              os.path.join("srs_cli", "ops", "arch_doc.py"))
ARCH_SKILLS = ("srs-arch", "srs-arch-harvest", "srs-arch-audit")

# implements: FR-INIT-330, FR-INIT-340
# How the installer tells its own file from the project's: the token with the version
# stamped in, since the bare name turns up in ordinary prose (FR-INIT-320).
MARKER_TOKEN = "SRS-DD-VERSION"
# srs-end: FR-INIT-330, FR-INIT-340
# A whole line of the agent guide, so a project that states no width
# gets no bullet rather than an empty one (FR-INIT-220).
WIDTH_TOKEN = "<SRS-DD-WIDTH-LINE>\n"
WIDTH_LINE = ("- **Line width** — this project's code stays inside %d "
              "columns.\n")
# What an annotation becomes on the way out: the line stays, so a traceback from a
# target names the same number, and the identifier does not travel.
ANNOTATION_REMOVED = "annotation removed on install"
MARKER = "SRS-DD-" + __version__
RE_MARKER = re.compile(r"SRS-DD-\d+\.\d+\.\d+")

# Nothing of the framework's travels outside the engine's package any more: the
# viewer's flags were the last of it, and every reading they spelled is an
# operation of the command. A layer's own tools are the two tuples above, until
# they go the same way.
TOOLS = ()

# Skills shipped to targets; srs-init and srs-release stay framework-only, and this
# tuple is where that is kept.
# implements: FR-SKILL-060, FR-SKILL-070, FR-SKILL-080, FR-SKILL-100
# implements: FR-SKILL-110, FR-SKILL-630, FR-SKILL-640, FR-SKILL-650
# implements: FR-SKILL-660, FR-SKILL-820
SKILLS = ("srs", "srs-new", "srs-audit", "srs-harvest", "srs-upgrade",
          "srs-baseline", "srs-check", "srs-page", "srs-commit",
          "srs-build", "srs-review", "srs-drive")
# srs-end: FR-SKILL-060
# One marker for the whole block: a block ends at the first `srs-end:` naming
# any one of its requirements (Annotations, srs-dd/standard.md), and the nine
# above do not fit a line the width rule allows.

# Service spec files adopt lays down when (and only when) absent.
ADOPT_SERVICE_FILES = ("00-glossary.md", "91-open-issues.md", "92-baselines.md")

# implements: FR-CI-050
CI_TEMPLATES = {
    "github": (os.path.join("ci", "github-workflow.yml"),
               os.path.join(".github", "workflows", "srs.yml")),
    "gitlab": (os.path.join("ci", "gitlab-ci.yml"), ".gitlab-ci.yml"),
}
# srs-end: FR-CI-050

# implements: FR-CI-180
# The starters this writes call the gate and hold none of its steps: the hook
# here, and the pipelines in CI_FILES above.
HOOK_SRC = os.path.join("ci", "pre-commit")
HOOK_DST = os.path.join(".githooks", "pre-commit")
# srs-end: FR-CI-180
# implements: FR-INIT-300
# The hook managers the report knows: what says one is in use, the configuration it
# runs on commit, and the command that makes git run it. What to add is in GATE_LINES.
HOOK_MANAGERS = (
    ("the pre-commit framework", ".pre-commit-config.yaml", ".pre-commit-config.yaml",
     "pre-commit install"),
    ("husky", ".husky", os.path.join(".husky", "pre-commit"), "npx husky"),
    ("lefthook", "lefthook.yml", "lefthook.yml", "lefthook install"),
    ("lefthook", ".lefthook.yml", ".lefthook.yml", "lefthook install"),
)
GATE_CALL = "srs-dd/spec gate --staged"
GATE_LINES = {
    ".pre-commit-config.yaml": (
        "Add to its repos: list",
        "  - repo: local\n"
        "    hooks:\n"
        "      - id: srs-gate\n"
        "        name: SRS-DD gate\n"
        "        entry: " + GATE_CALL + "\n"
        "        language: system\n"
        "        pass_filenames: false\n"),
    "lefthook.yml": (
        "Add to it",
        "  pre-commit:\n"
        "    commands:\n"
        "      srs-gate:\n"
        "        run: " + GATE_CALL + "\n"),
}
GATE_LINES[".lefthook.yml"] = GATE_LINES["lefthook.yml"]
# srs-end: FR-INIT-300

PLACEHOLDER_REQ = """# Functional requirements — %(area_low)s

<!-- The requirement below is a placeholder demonstrating the format.
     Replace it with your project's first real requirement. -->

### FR-%(area)s-010 — Example: greet the user on first launch

```yaml
status: deferred
verification: D
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
exempt: [unlinked]
created: %(today)s
```

When the application is launched for the first time, the system
**%(verb)s** display a greeting that names the product.

**%(marker)s.** A placeholder showing the shape of a requirement: metadata
above, one bolded modal verb, rationale below. Delete it once you have
real requirements.

The `exempt` line excuses this one requirement from the `unlinked` rule,
which reports a requirement no link touches — true of the first one in any
project, and of almost none after that. Delete the line along with the
placeholder; the rules a project can tune this way are listed in the
Configuration section of `srs-dd/standard.md`.
"""


def parse_args():
    parser = argparse.ArgumentParser(
        description="Install, adopt, or upgrade the SRS-DD skeleton in a "
                    "target repository. Exit codes: 0 ok; 1 checker errors "
                    "or partial completion after adopt's point of no "
                    "return; 2 refused before any change; 3 adopt rolled "
                    "back, target untouched.")
    parser.add_argument("target", help="target repository root")
    parser.add_argument("--mode", choices=("fresh", "adopt"), default=None,
                        help="override fresh/adopt detection (upgrade is "
                             "always chosen when specs/srs-config.json "
                             "exists)")
    parser.add_argument("--defaults", action="store_true",
                        help="non-interactive: answer every remaining "
                             "question with its default")
    parser.add_argument("--dry-run", dest="dry_run", action="store_true",
                        help="write nothing at all; print the same "
                             "created/refreshed/skipped list the real run "
                             "would produce. In adopt mode the existing "
                             "specification is not validated — that needs "
                             "the checker inside the target — but the real "
                             "run validates before touching anything")
    parser.add_argument("--period", choices=("month", "quarter", "year"),
                        default=None,
                        help="the unit the grounds dashboard counts "
                             "unclaimed arrivals in")
    parser.add_argument("--arch", choices=("yes", "no"), default=None,
                        help="install the architecture layer: the parts the "
                             "system is made of and what each one carries")
    parser.add_argument("--grounds", choices=("yes", "no"), default=None,
                        help="install the grounds register: the hypotheses "
                             "the requirements rest on. Declined, nothing "
                             "of it is written")
    parser.add_argument("--ci", choices=("github", "gitlab", "both", "none"),
                        default=None, help="which CI template(s) to install")
    parser.add_argument("--line-width", dest="line_width", default=None,
                        help="the line width the project's code follows; "
                             "found by whoever runs the install, not by "
                             "this tool")
    parser.add_argument("--name", help="project name")
    parser.add_argument("--areas", help="comma-separated requirement areas")
    parser.add_argument("--code-roots", dest="code_roots",
                        help="comma-separated production code roots")
    parser.add_argument("--test-roots", dest="test_roots",
                        help="comma-separated test roots")
    parser.add_argument("--extensions", help="comma-separated source file "
                                             "extensions (with dots)")
    parser.add_argument("--modal-verbs", dest="modal_verbs",
                        help="comma-separated modal verbs of the lexicon")
    parser.add_argument("--negation-words", dest="negation_words",
                        help="comma-separated negation words of the lexicon")
    parser.add_argument("--rationale-markers", dest="rationale_markers",
                        help="comma-separated rationale markers of the lexicon")
    return parser.parse_args()


def split_list(text):
    return [item.strip() for item in text.split(",") if item.strip()]


def ask(prompt, default, batch):
    if batch:
        return default
    sys.stdout.write("%s [%s]: " % (prompt, default))
    sys.stdout.flush()
    answer = sys.stdin.readline()
    if not answer:          # EOF — behave like --defaults from here on
        return default
    answer = answer.strip()
    return answer or default


# implements: FR-INIT-100
def is_inside(path, ancestor):
    """True when path is the ancestor or lies anywhere below it, compared by inode while
    walking up so neither symlinks nor case variations bypass the refusal."""
    probe = os.path.realpath(os.path.abspath(path))
    while True:
        try:
            if os.path.exists(probe) and os.path.samefile(probe, ancestor):
                return True
        except OSError:
            pass
        parent = os.path.dirname(probe)
        if parent == probe:
            return False
        probe = parent
# srs-end: FR-INIT-100


# implements: FR-INIT-420, FR-GND-280, FR-ARCH-120
# An operation of an optional layer is of that layer, so its module travels
# with the layer and not with the engine: a project that declined one would
# otherwise carry the code of a layer it said no to, and — worse — the
# command would list it an operation it cannot perform, which is the one
# thing an agent reading `srs-dd/spec` must not be told. The layers' own
# tuples are where that fact already lives, so the walk reads them.
LAYER_OPS = frozenset(os.path.join(SRS_TOOLS, name)
                      for name in GROUNDS_TOOLS + ARCH_TOOLS)


def engine_files():
    """Every module of the engine that travels with it, relative to this repository
    and in a fixed order. What an import left beside them is not a module and does
    not travel, and neither does an operation of a layer: that one is copied where
    the layer is."""
    found = []
    for root, dirs, names in os.walk(os.path.join(ROOT, ENGINE)):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        found += [rel for rel in
                  (os.path.relpath(os.path.join(root, name), ROOT)
                   for name in sorted(names) if name.endswith(".py"))
                  if rel not in LAYER_OPS]
    return found
# srs-end: FR-INIT-420, FR-GND-280, FR-ARCH-120


# implements: FR-INIT-190
def outbound(raw, rel):
    """The bytes a file leaves this repository as — every path that puts one of our files
    into a target goes through here."""
    # Stamped byte-level, so an unrelated file is never decoded; threading the version
    # through six substitution maps would leave the seventh unstamped.
    if MARKER_TOKEN.encode("utf-8") in raw:
        raw = raw.replace(MARKER_TOKEN.encode("utf-8"),
                          MARKER.encode("utf-8"))
    # implements: FR-INIT-180
    # The shipped tooling carries this framework's annotations, and they
    # are what CON-SPEC-020 forbids travelling: in a target declaring an
    # area this framework also uses, an `implements:` line naming one of
    # our requirements resolves to *their* requirement under that number.
    # Stripped here rather than in the source, because the two-way check
    # those lines exist for is checked in this repository.
    # Everything under the tools' directory is code of ours, the engine's
    # package included, and so is the command beside it — which has no
    # extension, and was the one file of the tooling a test on the suffix
    # did not reach.
    if rel.startswith(SRS_TOOLS + os.sep) or rel == COMMAND:
        raw = strip_decisions(strip_annotations(raw.decode("utf-8"))).encode("utf-8")
    # srs-end: FR-INIT-180
    return raw
# srs-end: FR-INIT-190


# implements: FR-INIT-220
def substitutions(name, settings):
    """What a template's placeholders become on the way into a target, asked by both install
    paths so a marker filled in by one and not the other never reaches a project."""
    out = {}
    if name:
        out[PLACEHOLDER_NAME] = name
    # Always answered, never left standing: the line is filled in where the
    # project stated a width and removed where it did not.
    out[WIDTH_TOKEN] = (WIDTH_LINE % settings["line_width"]
                        if settings.get("line_width") else "")
    return out
# srs-end: FR-INIT-220


# A citation of one of this framework's decisions, as the shipped tooling carries it:
# the numbers in brackets after the sentence they support.
RE_DECISION = re.compile(r" ?\(ADR-\d{4}(?:,\s*ADR-\d{4})*\)")


# implements: FR-INIT-260
def strip_decisions(text):
    """Takes this framework's decision numbers out of the shipped tooling, leaving the
    sentence they supported: in a target the number points at nothing, or at the project's
    own decision, which is worse."""
    return RE_DECISION.sub("", text)
# srs-end: FR-INIT-260


# implements: FR-INIT-180
def strip_annotations(text):
    """Takes this framework's traceability annotations out of a file, leaving the line where
    it was, so a traceback from a target names the same number.

    Exactly what the checker would have read as a claim: a line carrying `srs-ignore` is an
    example, and the checker's own two are where a target reads the format at all.
    """
    lines = text.split("\n")
    for index, line in enumerate(lines):
        if "srs-ignore" in line:
            continue
        lines[index] = RE_END.sub(ANNOTATION_REMOVED, RE_ANNOTATION.sub(ANNOTATION_REMOVED, line))
    return "\n".join(lines)
# srs-end: FR-INIT-180


class Installer(object):
    def __init__(self, target, dry_run=False):
        self.target = target
        # Classify exactly as a real run would, then stop short of the
        # write. The lists still fill, so summary() needs no special case.
        self.dry_run = dry_run
        self.created = []
        self.refreshed = []
        self.skipped = []
        self.moved = []
        self.notes = []
        # The optional layers this run installs, which the disk does not
        # answer for under --dry-run: nothing has been written yet, and the
        # guide's region is computed from what the target will keep.
        self.layers = set()

    # implements: FR-INIT-330, FR-INIT-340
    def carries_marker(self, dst_rel):
        """Whether the target's copy of this file is one of ours. The
        marker is how the installer tells its own files from a
        project's; a file without it is never overwritten. Any version
        counts — the question is who wrote the file, not when."""
        try:
            with open(os.path.join(self.target, dst_rel), "r",
                      encoding="utf-8", errors="replace") as handle:
                return RE_MARKER.search(handle.read()) is not None
        except OSError:
            return False

    # srs-end: FR-INIT-330, FR-INIT-340

    # implements: FR-INIT-470
    def against_shipped(self, dst_rel, content):
        """What a skipped file of ours still says, as a clause for its line.

        Empty for a file that carries no marker of ours: it is the project's
        own work and there is nothing of this version to compare it with. The
        marker's version is set aside on both sides, because every release
        restamps it and a comparison counting it calls every file changed.
        """
        try:
            with open(os.path.join(self.target, dst_rel), "r",
                      encoding="utf-8", errors="replace") as handle:
                theirs = handle.read()
        except OSError:
            return ""
        if not RE_MARKER.search(theirs):
            return ""
        ours = content if isinstance(content, str) else content.decode("utf-8", "replace")
        same = RE_MARKER.sub("SRS-DD", theirs) == RE_MARKER.sub("SRS-DD", ours)
        return ", same as what ships" if same else ", differs from what ships"

    # srs-end: FR-INIT-470

    def put(self, dst_rel, content, tooling, executable=False, starter=False):
        """Writes one file. `content` is str (utf-8) or bytes.

        Three kinds of file, told apart by place and not by marker. What is
        under srs-dd/ is the framework's — `tooling` — and is written on
        every run, created or refreshed. A `starter` is the project's from
        the moment it exists — the hook, the pipelines, the guides,
        .gitattributes — written once and never again. Everything else is
        specification content, the project's, never overwritten.
        """
        dst = os.path.join(self.target, dst_rel)
        exists = os.path.exists(dst)
        if exists:
            # implements: FR-INIT-290, FR-INIT-360
            if starter:
                # implements: FR-INIT-470
                self.skipped.append("%s (the project's file — never rewritten%s)"
                                    % (dst_rel, self.against_shipped(dst_rel, content)))
                # srs-end: FR-INIT-470
                return
            # srs-end: FR-INIT-290, FR-INIT-360
            # implements: FR-INIT-270
            if tooling:
                self.refreshed.append(dst_rel)
            # srs-end: FR-INIT-270
            else:
                # implements: FR-INIT-470
                self.skipped.append("%s (specification content, never overwritten%s)"
                                    % (dst_rel, self.against_shipped(dst_rel, content)))
                # srs-end: FR-INIT-470
                return
        else:
            self.created.append(dst_rel)
        if self.dry_run:
            return
        directory = os.path.dirname(dst)
        if directory:
            os.makedirs(directory, exist_ok=True)
        mode = "w" if isinstance(content, str) else "wb"
        kwargs = {"encoding": "utf-8"} if isinstance(content, str) else {}
        with open(dst, mode, **kwargs) as handle:
            handle.write(content)
        if executable:
            os.chmod(dst, 0o755)

    def copy(self, src_rel, dst_rel, tooling, substitute=None,
             executable=False, starter=False):
        src = os.path.join(ROOT, src_rel)
        with open(src, "rb") as handle:
            raw = handle.read()
        # Stamped and stripped here rather than at the call sites: every
        # file the installer writes arrives through this method.
        raw = outbound(raw, dst_rel)
        if substitute:
            text = raw.decode("utf-8")
            for old, new in substitute.items():
                text = text.replace(old, new)
            self.put(dst_rel, text, tooling, executable=executable,
                     starter=starter)
        else:
            self.put(dst_rel, raw, tooling, executable=executable,
                     starter=starter)


    def summary(self):
        lines = []
        for label, items in (("created", self.created),
                             ("refreshed", self.refreshed),
                             ("moved", self.moved),
                             ("skipped", self.skipped)):
            if items:
                lines.append("%s:" % label)
                lines.extend("  %s" % item for item in items)
        return "\n".join(lines) if lines else "nothing to do"

    # implements: FR-INIT-380
    def note_foreign(self):
        """Every path under the framework's directory this run did not
        write. Reported and never deleted: `SRS-DD-ART-030` reserves deleting
        a file it did not create for the user's word, and a path here is
        both at once — in a place declared ours, and somebody else's."""
        ours = {item.split(" ")[0].replace(os.sep, "/")
                for item in self.created + self.refreshed + self.skipped + self.moved}
        base = os.path.join(self.target, SRS_DIR)
        found = []
        for root, dirs, names in os.walk(base):
            # A directory whose name begins with a dot holds a tool's
            # working state rather than anybody's text, and naming it would
            # be noise on every run.
            dirs[:] = [name for name in dirs if not name.startswith(".")]
            for name in sorted(names):
                rel = os.path.relpath(os.path.join(root, name), self.target)
                if rel.replace(os.sep, "/") not in ours:
                    found.append(rel.replace(os.sep, "/"))
        # implements: FR-INIT-460
        # The marker is who wrote the file, so the walk's one sentence is two:
        # a path of ours an earlier version wrote is retired, and reading it as
        # a stranger's work is what leaves a dead tool in a project for ever.
        retired, strangers = [], []
        for rel in sorted(found):
            (retired if self.carries_marker(rel) else strangers).append(rel)
        if retired:
            self.notes.append(
                "these are the framework's, written by an earlier version, and this one "
                "no longer ships:\n%s\n"
                "Nothing here was deleted — a hook or a script of yours may still call one, and "
                "`srs-dd/spec <operation>` performs what each of them did."
                % "\n".join("  " + f for f in retired))
        # srs-end: FR-INIT-460
        if strangers:
            self.notes.append(
                "these are under %s/ and are not the framework's:\n%s\n"
                "That directory is the framework's and this run rewrote what it owns "
                "there; nothing else in it was touched." % (SRS_DIR, "\n".join("  " + f for f in strangers)))
    # srs-end: FR-INIT-380

    def print_notes(self):
        self.note_foreign()
        for note in self.notes:
            sys.stdout.write("\nNote: %s\n" % note)

    def gitattributes_hint(self):
        """The LF-pinning hint matters only when the target has its own
        .gitattributes we will never touch."""
        for item in self.skipped:
            if item.startswith(".gitattributes (the project's file") \
                    and not calls_pins(self.target):
                sys.stdout.write(
                    "\nHint: your .gitattributes was kept; consider adding\n"
                    "  specs/90-traceability.md text eol=lf\n"
                    "and, for a layer you keep, grounds/90-dashboard.md or\n"
                    "arch/90-map.md the same way, so autocrlf cannot break\n"
                    "the CI freshness gate.\n")


# implements: FR-INIT-010
def scan_target_spec(target):
    """Scans the target's specs/ directory.

    Returns (raw_md_count, strict_requirement_count, areas):
    raw_md_count counts every .md under specs/ with no filtering at all;
    the requirement parse applies the checker's SKIP sets; only strictly
    valid identifiers (framework TYPES, uppercase area, 3 digits) count
    as requirements and contribute areas.
    """
    specs_dir = os.path.join(target, "specs")
    if not os.path.isdir(specs_dir):
        return 0, 0, []

    raw_md = 0
    for current, _dirs, files in os.walk(specs_dir):
        raw_md += sum(1 for name in files if name.endswith(".md"))

    strict = []
    for current, dirs, files in os.walk(specs_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith(".md") or name in SKIP_FILES:
                continue
            full = os.path.join(current, name)
            rel = os.path.relpath(full, target)
            for req in Specification().parse_file(full, rel, []):
                if RE_STRICT_ID.match(req.id):
                    strict.append(req)
    areas = sorted({req.id.split("-")[1] for req in strict})
    return raw_md, len(strict), areas
# srs-end: FR-INIT-010


def skeleton_src(rel):
    """Where a specs/-relative payload file lives in the framework clone.

    Everything comes from skeleton/, except the decision template, which
    has one canonical copy under specs/ and would otherwise have to be
    maintained twice.
    """
    if rel == ADR_TEMPLATE:
        return rel
    return os.path.join(SKELETON, rel)


def collect_spec_skeleton():
    """(source, destination) pairs of the skeleton copied into fresh
    targets, destinations being specs/-relative.

    Only skeleton file types travel: a maintainer who generated
    something under skeleton/specs/ in their clone must not have it land
    in every target they install afterwards.
    """
    result = []
    base = os.path.join(ROOT, SKELETON, "specs")
    for current, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in sorted(files):
            if not name.endswith(SKELETON_SUFFIXES):
                continue
            src = os.path.relpath(os.path.join(current, name), ROOT)
            dst = os.path.relpath(os.path.join(current, name),
                                  os.path.join(ROOT, SKELETON))
            result.append((src, dst))
    result.append((ADR_TEMPLATE, ADR_TEMPLATE))
    return sorted(result, key=lambda pair: pair[1])


# implements: FR-INIT-290
def install_ci(installer, choice):
    """A starter pipeline for each service this run chose, written only
    where the project has none: once it exists it is the project's."""
    keys = {"github": ("github",), "gitlab": ("gitlab",),
            "both": ("github", "gitlab"), "none": (), None: ()}[choice]
    for key in keys:
        src, dst = CI_TEMPLATES[key]
        installer.copy(src, dst, tooling=True, starter=True)
# srs-end: FR-INIT-290


# implements: FR-INIT-320
def install_tools(installer):
    """The directory's constant part: the tools that have not moved into the
    engine yet, and the files every project gets whatever layers it keeps.
    The engine travels with them, the checker among its modules."""
    for name in TOOLS:
        rel = os.path.join(SRS_TOOLS, name)
        installer.copy(rel, rel, tooling=True)
    for rel in DIR_FILES:
        installer.copy(rel, rel, tooling=True)
    # implements: FR-INIT-420, FR-INIT-430
    # The engine travels with the tools, and the command keeps the mode it
    # has here: it is reached by its own shebang as well as through the
    # interpreter, and a copy without the bit works one way only.
    for rel in engine_files():
        installer.copy(rel, rel, tooling=True)
    installer.copy(COMMAND, COMMAND, tooling=True, executable=True)
    # srs-end: FR-INIT-420, FR-INIT-430
# srs-end: FR-INIT-320


def install_skills(installer, substitute):
    for skill in SKILLS:
        rel = os.path.join(".claude", "skills", skill, "SKILL.md")
        if os.path.exists(os.path.join(ROOT, rel)):
            installer.copy(rel, rel, tooling=True, substitute=substitute)


# implements: FR-GND-290
def has_grounds(target):
    """Whether this project carries the register."""
    return os.path.exists(os.path.join(target, GROUNDS_CONFIG))
# srs-end: FR-GND-290


def collect_grounds_skeleton():
    """(source, destination) pairs of the register skeleton; its standard comes from
    grounds/, one canonical copy kept in the place it describes."""
    result = []
    base = os.path.join(ROOT, SKELETON, "grounds")
    for name in sorted(os.listdir(base)):
        if name.endswith(SKELETON_SUFFIXES):
            result.append((os.path.join(SKELETON, "grounds", name),
                           os.path.join("grounds", name)))
    # The configuration is written rather than copied: it carries a choice.
    result = [pair for pair in result if pair[1] != GROUNDS_CONFIG]
    result.append((GROUNDS_STANDARD, GROUNDS_STANDARD))
    return sorted(result, key=lambda pair: pair[1])


def grounds_config_json(period):
    """The register's configuration, with the one answer the install takes."""
    return ('{\n'
            '  "rules": {},\n'
            '  "period": "%s"\n'
            '}\n' % period)


# implements: FR-GND-280, FR-GND-300, FR-GND-320
def install_grounds(installer, substitute=None, period="quarter"):
    """The register, its checker and its procedure — all or none: declined, this writes
    nothing, so a target that said no is byte-for-byte one never asked."""
    installer.layers.add("grounds")
    installer.put(GROUNDS_CONFIG, grounds_config_json(period), tooling=False)
    for src, dst in collect_grounds_skeleton():
        installer.copy(src, dst, tooling=dst == GROUNDS_STANDARD,
                       substitute=substitute)
    for name in GROUNDS_TOOLS:
        rel = os.path.join(SRS_TOOLS, name)
        installer.copy(rel, rel, tooling=True)
    for skill in GROUNDS_SKILLS:
        rel = os.path.join(".claude", "skills", skill, "SKILL.md")
        if os.path.exists(os.path.join(ROOT, rel)):
            installer.copy(rel, rel, tooling=True, substitute=substitute)
# srs-end: FR-GND-280, FR-GND-300, FR-GND-320


# implements: FR-INIT-170
def undated_hint(target):
    """Says that an undated specification can be dated, and runs nothing: nothing else here
    writes a requirement block unasked, and a project wanting no dates is not in error."""
    specs_dir = os.path.join(target, "specs")
    if not os.path.isdir(specs_dir):
        return
    seen, undated = 0, 0
    for current, dirs, files in os.walk(specs_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith(".md") or name in SKIP_FILES:
                continue
            full = os.path.join(current, name)
            for req in Specification().parse_file(full, os.path.relpath(full, target), []):
                if not RE_STRICT_ID.match(req.id):
                    continue
                seen += 1
                if not req.meta.get("created"):
                    undated += 1
    if not undated:
        return
    sys.stdout.write(
        "\n%d of %d requirements carry no `created` date. One command "
        "writes\nthe date each first appeared, read from this repository's "
        "own history:\n  srs-dd/spec dates --dry-run   to see what it would "
        "write\n  srs-dd/spec dates             to write it\n" % (undated, seen))
# srs-end: FR-INIT-170


# implements: FR-ARCH-130
def has_arch(target):
    """Whether this project carries the architecture layer."""
    return os.path.exists(os.path.join(target, ARCH_CONFIG))
# srs-end: FR-ARCH-130


def collect_arch_skeleton():
    """(source, destination) pairs of the layer skeleton; its standard comes from arch/, one
    canonical copy kept in the place it describes."""
    result = []
    base = os.path.join(ROOT, SKELETON, "arch")
    if os.path.isdir(base):
        for name in sorted(os.listdir(base)):
            if name.endswith(SKELETON_SUFFIXES):
                result.append((os.path.join(SKELETON, "arch", name),
                               os.path.join("arch", name)))
    result.append((ARCH_STANDARD, ARCH_STANDARD))
    return sorted(result, key=lambda pair: pair[1])


def arch_config_json():
    """The layer's configuration. Every rule at its default; a project
    lowers what it wants lowered while it is still describing its parts."""
    return '{\n  "rules": {}\n}\n'


# implements: FR-ARCH-120, FR-ARCH-140, FR-ARCH-150
def install_arch(installer, substitute=None):
    """The layer, its checker and its procedure — all or none: declined, this writes
    nothing at all."""
    installer.layers.add("arch")
    installer.put(ARCH_CONFIG, arch_config_json(), tooling=False)
    for src, dst in collect_arch_skeleton():
        installer.copy(src, dst, tooling=dst == ARCH_STANDARD,
                       substitute=substitute)
    for name in ARCH_TOOLS:
        rel = os.path.join(SRS_TOOLS, name)
        installer.copy(rel, rel, tooling=True)
    for skill in ARCH_SKILLS:
        rel = os.path.join(".claude", "skills", skill, "SKILL.md")
        if os.path.exists(os.path.join(ROOT, rel)):
            installer.copy(rel, rel, tooling=True, substitute=substitute)
# srs-end: FR-ARCH-120, FR-ARCH-140, FR-ARCH-150


# implements: FR-ARCH-140
def run_target_arch(target):
    """The target's own architecture checker, on what was just installed: it writes the map a
    gate compares, and a first commit without one would fail that gate.

    Not `--strict`: a project that has just installed the layer owns no parts yet.

    Keyed on the layer's own module of the engine, which travels only where the
    project keeps the layer, and run through the target's own command: the
    checker is a module now and the operation is how a project runs it.
    """
    if not os.path.exists(os.path.join(target, SRS_TOOLS, "srs_cli", "read", "arch.py")):
        return 0
    sys.stdout.write("\nRunning the architecture checker in the target:\n")
    sys.stdout.flush()
    return subprocess.call([sys.executable, os.path.join(target, COMMAND), "arch"])
# srs-end: FR-ARCH-140


# implements: FR-GND-300
def run_target_grounds(target):
    """The target's own grounds checker, on what was just installed: it writes the dashboard
    a gate compares, and a first commit without one would fail that gate.

    Keyed on the register's own module of the engine, for the reason the layer's
    is, and run through the target's own command."""
    if not os.path.exists(os.path.join(target, SRS_TOOLS, "srs_cli", "read", "grounds.py")):
        return 0
    sys.stdout.write("\nRunning the grounds checker in the target:\n")
    sys.stdout.flush()
    # Not `--strict`: an expired hypothesis is the most ordinary state a register can be in,
    # and an install reporting failure over one is an install nobody believes.
    return subprocess.call([sys.executable, os.path.join(target, COMMAND), "grounds"])
# srs-end: FR-GND-300


def describe_hooks(target):
    """What the target already runs on commit: `core.hooksPath` decides where git looks, so
    an existing hook may live anywhere and pointing the setting elsewhere would silence it."""
    info = {"active": "", "framework": "", "config": "", "install": ""}
    try:
        # One question to git rather than two guesses: --git-path resolves core.hooksPath and a
        # worktree's shared hooks directory at once.
        out = subprocess.check_output(
            ["git", "-C", target, "rev-parse", "--git-path", "hooks"],
            stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return info                 # no git, no repository, no hooks
    # Relative to the target, since git ran there; join keeps an
    # absolute answer absolute.
    hooks_dir = out.decode("utf-8", "replace").strip()
    # lexists: a dangling symlink at that path is still something git
    # will try to run.
    if os.path.lexists(os.path.join(target, hooks_dir, "pre-commit")):
        info["active"] = os.path.join(hooks_dir, "pre-commit")
    # A hook manager's own file is a shim that calls its configuration,
    # so the configuration is what says whether the gate runs (FR-INIT-300).
    for name, presence, config, install in HOOK_MANAGERS:
        if os.path.exists(os.path.join(target, presence)):
            info["framework"] = "%s (%s)" % (name, config)
            info["config"] = config
            info["install"] = install
            break
    return info


def runs_starter_path(target, active):
    """Whether the hook git runs is the one at .githooks/pre-commit, which core.hooksPath may
    spell three ways."""
    return bool(active) and (
        os.path.realpath(os.path.join(target, active))
        == os.path.realpath(os.path.join(target, HOOK_DST)))


# implements: FR-INIT-080, FR-INIT-290
def install_hook(installer, hooks):
    """The starter hook, written only where nothing runs on commit and nothing is at
    .githooks/pre-commit; a project with a hook keeps it and is told what to call."""
    if hooks["framework"]:
        return
    if hooks["active"] and not runs_starter_path(installer.target,
                                                  hooks["active"]):
        return
    installer.copy(HOOK_SRC, HOOK_DST, tooling=True, starter=True,
                   executable=True)
# srs-end: FR-INIT-080, FR-INIT-290


def calls_gate(target, rel):
    """Whether a file calls the gate at all: the one line that a hook, a
    manager's configuration or a pipeline holds of ours.

    Either spelling counts. A project installed before the command existed
    calls the tool by its path, and that hook runs the same gate — told to
    add a step it already has, somebody adds a second one."""
    try:
        with open(os.path.join(target, rel), "r", encoding="utf-8",
                  errors="replace") as handle:
            text = handle.read()
            return "srs-dd/spec gate" in text or "srs-dd/tools/srs_gate.py" in text
    except OSError:
        return False


# implements: FR-INIT-080, FR-INIT-300
def report_hook(installer, hooks):
    """Whether git runs a pre-commit hook, whether it or the manager's configuration calls
    the gate, and what to add where it does not."""
    target = installer.target
    active = hooks["active"]
    if runs_starter_path(target, active):
        # The starter is what git runs; a manager's configuration lying
        # beside it runs nothing on commit and is not what is read.
        active = HOOK_DST
        hooks = dict(hooks, framework="", config="")
    managed = ", managed by %s" % hooks["framework"] if hooks["framework"] else ""
    read = hooks["config"] or active
    lines = ["\nPre-commit gate:"]
    if active:
        lines.append("  git already runs %s on commit%s." % (active, managed))
    elif hooks["framework"]:
        lines.append("  git runs no pre-commit hook: %s is configured but not "
                     "installed here — run: %s" % (hooks["framework"], hooks["install"]))
    else:
        lines.append("  git runs no pre-commit hook.")
        if os.path.exists(os.path.join(target, HOOK_DST)):
            lines.append("  Activate %s (one-time, in this repository):\n"
                         "    git config core.hooksPath .githooks" % HOOK_DST)
    if read:
        if calls_gate(target, read):
            lines.append("  %s calls the gate." % read)
        elif read in GATE_LINES:
            intro, block = GATE_LINES[read]
            lines.append("  %s does not call the gate. %s:\n%s"
                         % (read, intro, block.rstrip("\n")))
        else:
            lines.append("  %s does not call the gate. Add to it:\n"
                         "    %s" % (read, GATE_CALL))
    if active and active != HOOK_DST and not hooks["framework"]:
        lines.append("  Pointing core.hooksPath at .githooks would disable it, "
                     "so no hook was written.")
    sys.stdout.write("\n".join(lines) + "\n")
# srs-end: FR-INIT-080, FR-INIT-300


# implements: FR-INIT-310
def report_pipelines(target):
    """Whether any GitHub workflow or the GitLab file calls the gate, and the step to add
    where none does; any workflow will do."""
    workflows = sorted(
        os.path.join(".github", "workflows", name)
        for name in (os.listdir(os.path.join(target, ".github", "workflows"))
                     if os.path.isdir(os.path.join(target, ".github", "workflows")) else ())
        if name.endswith((".yml", ".yaml")))
    gitlab = ".gitlab-ci.yml" if os.path.exists(os.path.join(target, ".gitlab-ci.yml")) else ""
    lines = ["\nPipeline gate:"]
    if not workflows and not gitlab:
        lines.append("  no pipeline for GitHub or GitLab was found; one on another "
                     "service is yours to read for a step that runs: srs-dd/spec gate")
    if workflows:
        calling = [w for w in workflows if calls_gate(target, w)]
        if calling:
            lines.append("  %s calls the gate." % calling[0])
        else:
            lines.append("  no workflow under .github/workflows/ calls the gate. "
                         "Add a step to one of them, after checkout and setup-python:\n"
                         "    - run: srs-dd/spec gate")
    if gitlab:
        if calls_gate(target, gitlab):
            lines.append("  %s calls the gate." % gitlab)
        else:
            lines.append("  %s does not call the gate. Add a job:\n"
                         "    srs-gate:\n      image: python:3.14\n      script:\n"
                         "        - srs-dd/spec gate" % gitlab)
    sys.stdout.write("\n".join(lines) + "\n")
# srs-end: FR-INIT-310


# implements: FR-INIT-400
def names_procedure(text, skill):
    """Whether a text names a procedure: the name not run into a longer token, so that
    `srs-dd/tools/srs_cli/read/grounds.py` is a path and `srs-build` is a name."""
    return re.search(r"(?<![\w/-])" + re.escape(skill) + r"(?![\w-])", text) is not None


def report_agent_procedures(installer, target):
    """Which procedures the per-agent entry file this framework ships names and the target's
    does not. The file is the project's from the moment it exists (`FR-INIT-360`), so a
    project installed before a procedure was named there has no other route to the line."""
    doc = "CLAUDE.md"
    path = os.path.join(target, doc)
    if doc in installer.created or not os.path.exists(path):
        return
    with open(os.path.join(ROOT, SKELETON, doc), encoding="utf-8") as handle:
        ours = handle.read()
    with open(path, encoding="utf-8") as handle:
        theirs = handle.read()
    missing = [skill for skill in SKILLS
               if names_procedure(ours, skill) and not names_procedure(theirs, skill)]
    lines = ["\nPer-agent guide:"]
    if not missing:
        lines.append("  %s names every procedure %s/%s does." % (doc, SKELETON, doc))
    else:
        lines.append("  %s does not name %s. The lines %s/%s carries for them:"
                     % (doc, ", ".join(missing), SKELETON, doc))
        for line in ours.splitlines():
            if any(names_procedure(line, skill) for skill in missing):
                lines.append("    %s" % line.strip())
    sys.stdout.write("\n".join(lines) + "\n")
# srs-end: FR-INIT-400


# implements: FR-INIT-405
def report_to_agent():
    """What the agent that ran the command is told. The guide lands in the middle of
    that session — on disk, and not in its context — so a pointer at the file is the
    one thing this report cannot leave to the next session, and the rules that bind
    before the next commit are named here rather than only there."""
    sys.stdout.write(
        "\nIf you are the agent that ran this: read AGENTS.md before your next act.\n"
        "Four of its rules bind this session already:\n"
        "  - nothing sensitive is committed, whatever the repository's visibility\n"
        "  - a requirement is offered to the maintainer, never written on your own\n"
        "  - a record named to a person carries its title and status, from\n"
        "    srs-dd/spec cite <ID>\u2026\n"
        "  - the procedure the project names for an act is the one used\n")
# srs-end: FR-INIT-405


def report_wiring(installer, target):
    report_hook(installer, describe_hooks(target))
    report_pipelines(target)
    report_agent_procedures(installer, target)


# implements: FR-INIT-360
def install_agent_docs(installer, substitute):
    """The target's agent guides come from skeleton/ and are the project's from the moment
    they exist: written where absent, never rewritten. The region is what stays current."""
    # implements: FR-SKILL-970
    # The starter's region is the guide verbatim (INV-SKILL-010), so the
    # copy puts this target's region in its place as the file is written.
    # Otherwise the refresh below would rewrite a file created a line ago,
    # and a dry run — which cannot refresh a guide it has not written —
    # would report a shorter list than the run it is predicting.
    guide = Guide.shipped()
    substitute = dict(substitute or {})
    substitute[guide.text] = guide.for_installer(installer)
    # srs-end: FR-SKILL-970
    for doc in ("CLAUDE.md", "AGENTS.md"):
        src = os.path.join(SKELETON, doc)
        if os.path.exists(os.path.join(ROOT, src)):
            installer.copy(src, doc, tooling=False, substitute=substitute,
                           starter=True)
    refresh_guide_region(installer)
# srs-end: FR-INIT-360


# implements: FR-SKILL-970
# Which lines of the guide belong to an optional layer is written at the end
# of the line, in the guide itself: the prose stays where it is written, and
# a line reworded by somebody who never heard of this rule keeps its mark.
# This is the one place that says how a project is asked whether it keeps a
# layer, and `tests/docs-content.sh` holds the names here to the marks there.
GUIDE_LAYERS = {"grounds": has_grounds, "arch": has_arch}


class Guide:
    """The framework's region of a project's guide.

    The text is the state: read once, then asked for the region one target
    gets. A line marked for a layer that target does not keep is left out,
    because the region is read as the list of what can be run here and an
    agent has no cheap way to find out that a line of its guide is wrong.
    The mark itself never travels — a project reads prose, not bookkeeping.
    """

    MARK = "<!-- srs-dd:%s -->"

    def __init__(self, text):
        self.text = text

    @classmethod
    def shipped(cls):
        """The guide as this repository holds it."""
        with open(os.path.join(ROOT, GUIDE_SOURCE), "r",
                  encoding="utf-8") as handle:
            return cls(handle.read().strip("\n"))

    def for_installer(self, installer):
        """The region this run leaves in that target.

        A layer is kept where the target already carries it or this run is
        adding it; the second half is what --dry-run needs, since under it
        the layer's own configuration file is never written.
        """
        return self.without(name for name, kept in GUIDE_LAYERS.items()
                            if not kept(installer.target)
                            and name not in installer.layers)

    def without(self, layers):
        """The text with every line of those layers gone and every mark taken off the rest.

        No layer named — a project keeping both — drops nothing, and the
        marks still come off: they are ours and no project reads them.
        """
        absent = [self.MARK % name for name in layers]
        kept = []
        for line in self.text.split("\n"):
            if any(line.endswith(mark) for mark in absent):
                continue
            for name in GUIDE_LAYERS:
                line = line.replace(" " + self.MARK % name, "")
            kept.append(line)
        return "\n".join(kept)
# srs-end: FR-SKILL-970


# implements: FR-INIT-370, FR-SKILL-440
def region_bounds(text):
    """Where the framework's region starts and ends, or None: a border is a line holding
    nothing but the marker, so a marker written into a sentence is not one. The end is the
    start of its line, so an indented border keeps its indentation."""
    begin = None
    offset = 0
    for line in text.splitlines(True):
        bare = line.strip()
        if begin is None:
            if bare == REGION_BEGIN:
                begin = offset + line.index(REGION_BEGIN) + len(REGION_BEGIN)
        elif bare == REGION_END:
            return begin, offset
        offset += len(line)
    return None


def refresh_guide_region(installer):
    """Rewrites the framework's region of the target's AGENTS.md and nothing outside it; a
    guide without the region is reported with what to add."""
    path = os.path.join(installer.target, "AGENTS.md")
    try:
        # newline="" keeps the file's own endings: a guide written with CRLF would otherwise be
        # rewritten whole.
        with open(path, "r", encoding="utf-8", newline="") as handle:
            text = handle.read()
    except OSError:
        return
    bounds = region_bounds(text)
    if bounds is None:
        installer.notes.append(
            "AGENTS.md carries no region %s … %s, so the framework's rules "
            "in it are whatever it holds today. Add the two lines where the "
            "rules should stand; the next run fills the region from %s."
            % (REGION_BEGIN, REGION_END, GUIDE_SOURCE))
        return
    guide = Guide.shipped().for_installer(installer)
    # The region is written with the endings the file already uses, so the
    # guide does not arrive as the one block of LF in a CRLF document.
    eol = "\r\n" if "\r\n" in text else "\n"
    body = eol.join(guide.split("\n"))
    begin, end = bounds
    fresh = text[:begin] + eol + body + eol + text[end:]
    if fresh == text:
        return
    installer.refreshed.append("AGENTS.md (the region %s … %s)"
                               % (REGION_BEGIN, REGION_END))
    if installer.dry_run:
        return
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(fresh)
# srs-end: FR-INIT-370, FR-SKILL-440


def calls_pins(target):
    """Whether the target's .gitattributes pins the matrix to LF."""
    try:
        with open(os.path.join(target, ".gitattributes"), "r",
                  encoding="utf-8", errors="replace") as handle:
            return "specs/90-traceability.md" in handle.read()
    except OSError:
        return False


# implements: FR-INIT-070
def dry_run_notice(extra=""):
    sys.stdout.write("\nDry run: nothing was written.%s Re-run without "
                     "--dry-run to apply.\n" % (" " + extra if extra else ""))
# srs-end: FR-INIT-070


def run_target_checker(target):
    """The target's own command, on what was just installed: the checker is a module of
    the engine now, and the operation is how a project runs it."""
    sys.stdout.write("\nRunning the checker in the target:\n")
    sys.stdout.flush()      # keep parent/child output ordered when piped
    return subprocess.call([sys.executable, os.path.join(target, COMMAND), "check"])


# implements: FR-INIT-200
def read_target_config(target):
    """The target's own configuration, for the answers its install took; unreadable is not a
    failure here, since everything taken from it has a fallback."""
    path = os.path.join(target, "specs", "srs-config.json")
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}
# srs-end: FR-INIT-200


# implements: FR-INIT-200
def guide_answers(target):
    """(name, settings) for filling the agent guides on an upgrade, each with an honest
    fallback: both come from a hand-edited file and are about to be interpolated, and
    neither is worth refusing an upgrade over — the run says what it disbelieved."""
    cfg = read_target_config(target)
    name = cfg.get("project_name")
    if name is not None and not isinstance(name, str):
        sys.stdout.write("Note: `project_name` in specs/srs-config.json is "
                         "not a string; the directory name is used for the "
                         "agent guides instead.\n")
        name = None
    width = cfg.get("line_width")
    if width is not None and (isinstance(width, bool)
                              or not isinstance(width, int)):
        sys.stdout.write("Note: `line_width` in specs/srs-config.json is not "
                         "a whole number; the agent guides state no width.\n")
        width = None
    # A guide titled after the directory beats one nothing refreshes at all,
    # which is what a project installed before the name was recorded gets.
    return (name or os.path.basename(os.path.abspath(target)),
            {"line_width": width})
# srs-end: FR-INIT-200


def read_target_version(target):
    """The framework version a target is on, read from its own tooling: the parser from
    0.15.0 on, the checker before that. Reporting a 0.14.0 project as unversioned would
    drop the version transition and the upgrade notes.

    Every place the parser has lived is looked in, oldest layout last: a target
    is read as it was installed, and it was installed by an older framework
    than the one reading it."""
    for home in (SRS_TOOLS, "tools"):
        for name in (os.path.join("srs_cli", "read", "parse.py"),
                     os.path.join("srs_cli", "parse.py"),
                     "srs_parse.py", "srs_check.py"):
            path = os.path.join(target, home, name)
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    text = handle.read()
            except OSError:
                continue
            match = RE_VERSION.search(text)
            if match:
                return match.group(1)
    return None


def version_tuple(text):
    parts = tuple(int(p) for p in text.split("."))
    return parts + (0,) * (3 - len(parts))


# implements: FR-INIT-110
def print_version_transition(old):
    """Returns True when upgrade notes for all versions should print."""
    if old is None:
        sys.stdout.write("checker (unversioned) → %s\n" % __version__)
        return True
    try:
        old_t, new_t = version_tuple(old), version_tuple(__version__)
    except ValueError:
        sys.stdout.write("checker %s → %s (versions not comparable)\n"
                         % (old, __version__))
        return True
    if old_t == new_t:
        sys.stdout.write("checker already at %s\n" % __version__)
    elif old_t > new_t:
        sys.stdout.write("warning: downgrading checker %s → %s\n"
                         % (old, __version__))
    else:
        sys.stdout.write("checker %s → %s\n" % (old, __version__))
    return False
# srs-end: FR-INIT-110


def changelog_sections(headings):
    """{version: {heading: [lines]}} for the `### <heading>` blocks named, by the format
    contract in CHANGELOG.md's header; a missing or unparseable file is an empty result."""
    path = os.path.join(ROOT, "CHANGELOG.md")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().split("\n")
    except OSError:
        return {}
    re_section = re.compile(r"^## \[(\d+\.\d+\.\d+)\]")
    wanted = set("### %s" % h for h in headings)
    found = {}
    version = None
    heading = None
    for line in lines:
        match = re_section.match(line)
        if match:
            version, heading = match.group(1), None
            continue
        if line.startswith("### "):
            heading = line.strip() if (version is not None
                                       and line.strip() in wanted) else None
            continue
        if line.startswith("## "):
            heading = None
            continue
        if heading and line.strip():
            found.setdefault(version, {}).setdefault(
                heading[4:], []).append(line)
    return found


def crossed_versions(collected, old_version, show_all):
    """The versions an upgrade steps over, oldest first, and a caveat."""
    if show_all:
        return sorted(collected, key=version_tuple), \
            " (target version unknown — showing all)"
    try:
        old_t = version_tuple(old_version)
    except ValueError:
        return [], ""
    return sorted((v for v in collected if version_tuple(v) > old_t),
                  key=version_tuple), ""


def one_line(bullet, width=76):
    """A bullet reduced to its first sentence, or to one cut line: whole entries would be a
    wall of text, and a raw first line ends mid-sentence."""
    text = " ".join(part.strip() for part in bullet).strip()
    stop = text.find(". ")
    if 0 < stop <= width:
        return text[:stop + 1]
    if len(text) <= width:
        return text
    cut = text.rfind(" ", 0, width)
    return text[:cut if cut > 0 else width].rstrip(",;:") + "…"


def bullets(lines):
    """Groups the lines of a section into its `- ` entries."""
    entries = []
    for line in lines:
        if line.lstrip().startswith("- ") and not line.startswith("  "):
            entries.append([line.lstrip()[2:]])
        elif entries:
            entries[-1].append(line)
    return entries


# implements: FR-INIT-160
def print_whats_new(old_version, show_all):
    """What the crossed versions added and changed, one line per entry."""
    collected = changelog_sections(("Added", "Changed"))
    if not collected:
        return
    relevant, caveat = crossed_versions(collected, old_version, show_all)
    if not relevant:
        return
    sys.stdout.write("\nWhat is new%s:\n" % caveat)
    for version in relevant:
        sys.stdout.write("[%s]\n" % version)
        for heading in ("Added", "Changed"):
            for bullet in bullets(collected[version].get(heading, [])):
                sys.stdout.write("  %s %s\n"
                                 % ("+" if heading == "Added" else "~",
                                    one_line(bullet)))
    sys.stdout.write("  Full text: CHANGELOG.md in the framework "
                     "repository.\n")
# srs-end: FR-INIT-160


# implements: FR-INIT-110
def print_upgrade_notes(old_version, show_all):
    """Prints CHANGELOG 'Upgrade notes' blocks newer than old_version."""
    collected = changelog_sections(("Upgrade notes",))
    if not collected:
        return
    relevant, caveat = crossed_versions(collected, old_version, show_all)
    if not relevant:
        return
    sys.stdout.write("\nUpgrade notes%s:\n" % caveat)
    for version in relevant:
        sys.stdout.write("[%s]\n" % version)
        for line in collected[version].get("Upgrade notes", []):
            sys.stdout.write("%s\n" % line)
    sys.stdout.write("\n")
# srs-end: FR-INIT-110


# implements: FR-INIT-090
def collect_settings(args, batch, area_default):
    """Prompts/flags for everything except the project name."""
    areas = split_list(args.areas) if args.areas else split_list(
        ask("Requirement areas (comma-separated)",
            ", ".join(area_default), batch))
    for area in areas:
        if not RE_AREA.match(area):
            sys.stderr.write(
                "Invalid area %r: uppercase letters and digits, beginning with "
                "a letter, its words joined by single underscores — it is "
                "interpolated into the identifier grammar.\n" % area)
            return None
        # implements: FR-INIT-350
        # An area grouped into a folder the checker skips would vanish without a word.
        if area.lower() in SKIP_DIRS:
            sys.stderr.write(
                "Invalid area %r: its folder, specs/%s/, is one the checker "
                "skips, so the area grouped there would vanish.\n"
                % (area, area.lower()))
            return None
        # srs-end: FR-INIT-350
    if not areas:
        sys.stderr.write("At least one area is required.\n")
        return None

    def listed(flag_value, prompt, default):
        if flag_value:
            return split_list(flag_value)
        return split_list(ask(prompt, ", ".join(default), batch))

    settings = {
        "areas": areas,
        "code_roots": listed(args.code_roots, "Production code roots",
                             DEFAULTS["code_roots"]),
        "test_roots": listed(args.test_roots, "Test roots",
                             DEFAULTS["test_roots"]),
        "code_extensions": listed(args.extensions, "Source file extensions",
                                  DEFAULTS["code_extensions"]),
        "modal_verbs": listed(args.modal_verbs, "Lexicon: modal verbs",
                              DEFAULTS["modal_verbs"]),
        "negation_words": listed(args.negation_words,
                                 "Lexicon: negation words",
                                 DEFAULTS["negation_words"]),
        "rationale_markers": listed(args.rationale_markers,
                                    "Lexicon: rationale markers",
                                    DEFAULTS["rationale_markers"]),
    }
    ci_choice = args.ci or ("none" if batch else ask(
        "CI template (github/gitlab/both/none)", "none", batch))
    if ci_choice not in ("github", "gitlab", "both", "none"):
        sys.stderr.write("Unknown CI choice %r.\n" % ci_choice)
        return None
    settings["ci"] = ci_choice
    # implements: FR-GND-280
    grounds = args.grounds or ("no" if batch else ask(
        "Keep a grounds register — the hypotheses the requirements rest "
        "on? (yes/no)", "no", batch))
    if grounds not in ("yes", "no"):
        sys.stderr.write("Unknown answer %r for the grounds register.\n"
                         % grounds)
        return None
    settings["grounds"] = grounds == "yes"
    # srs-end: FR-GND-280
    # implements: FR-ARCH-120
    arch = args.arch or ("no" if batch else ask(
        "Keep an architecture layer — the parts the system is made of? "
        "(yes/no)", "no", batch))
    if arch not in ("yes", "no"):
        sys.stderr.write("Unknown answer %r for the architecture layer.\n"
                         % arch)
        return None
    settings["arch"] = arch == "yes"
    # srs-end: FR-ARCH-120
    # implements: FR-GND-480
    # What counts as "lately" is the project's rhythm, and the dashboard
    # counts arrivals in it. Asked only where the register is wanted.
    period = args.period
    if settings["grounds"] and not period:
        period = "quarter" if batch else ask(
            "Count unclaimed arrivals by (month/quarter/year)", "quarter",
            batch)
    if period and period not in ("month", "quarter", "year"):
        sys.stderr.write("Unknown period %r.\n" % period)
        return None
    if period and not settings["grounds"]:
        # The setting belongs to a register there is not going to be: said rather than dropped,
        # since a flag that does nothing silently is one somebody believes worked.
        sys.stdout.write(
            "Note: --period sets the grounds dashboard's calendar unit and "
            "this install takes no register, so it has nothing to set.\n")
    settings["period"] = period or "quarter"
    # srs-end: FR-GND-480

    # implements: FR-INIT-210
    # Taken as given: which file a project states this in differs by toolchain, and a
    # heuristic here would be wrong quietly.
    width = args.line_width
    if width is not None:
        try:
            width = int(width)
        except ValueError:
            width = 0
        if width < 1:
            sys.stderr.write("--line-width takes a positive number of "
                             "columns.\n")
            return None
    settings["line_width"] = width
    return settings
    # srs-end: FR-INIT-210
# srs-end: FR-INIT-090


# implements: FR-INIT-140
def framework_url():
    """The address a target upgrades from: this clone's own remote, so a fork sends its
    targets back to itself. SSH is rewritten to HTTPS — the upgrading machine has no keys
    of this maintainer's."""
    try:
        remotes = subprocess.check_output(
            ["git", "-C", ROOT, "remote"],
            stderr=subprocess.DEVNULL).decode("utf-8").split()
        # `origin` where it exists: the alphabetically first remote is nobody's idea of the
        # canonical source.
        chosen = "origin" if "origin" in remotes else remotes[0]
        url = subprocess.check_output(
            ["git", "-C", ROOT, "remote", "get-url", chosen],
            stderr=subprocess.DEVNULL).decode("utf-8").strip()
    except (OSError, subprocess.CalledProcessError, IndexError):
        return DEFAULT_FRAMEWORK_URL
    match = re.match(r"^(?:ssh://)?git@([^:/]+)[:/](.+)$", url)
    if match:
        url = "https://%s/%s" % (match.group(1), match.group(2))
    return url or DEFAULT_FRAMEWORK_URL
# srs-end: FR-INIT-140


# implements: FR-INIT-140, FR-INIT-200, FR-CHK-210
def config_json(settings, adopting=False, name=None):
    # implements: IF-SPEC-060
    # An area is declared under its name as an object of that area's own
    # settings. The interview asks for the names and writes nothing under
    # them: what an area holds is a sentence in the project's own words, and
    # a sentence this installer invented would be the framework describing
    # somebody else's areas.
    config = {"areas": dict((area, {}) for area in settings["areas"])}
    # srs-end: IF-SPEC-060
    config.update(dict((key, settings[key]) for key in
                       ("code_roots", "test_roots", "code_extensions",
                        "modal_verbs", "negation_words", "rationale_markers")))
    config["framework_url"] = settings.get("framework_url") or framework_url()
    # The guides are filled in from this rather than copied, and an upgrade does not ask
    # again; absent where adoption never asked for a name.
    if name:
        config["project_name"] = name
    # Absent where the project states none: a width invented here would be
    # this framework formatting somebody else's code (FR-INIT-210).
    if settings.get("line_width"):
        config["line_width"] = settings["line_width"]
    if adopting:
        # A project arriving with code has files no requirement names yet, and reporting every
        # one is a wall rather than a queue, so adoption starts with the rule silenced (ADR-0014).
        config["rules"] = {"annotation-absent": "off"}
    return json.dumps(config, ensure_ascii=False, indent=2) + "\n"
# srs-end: FR-INIT-140, FR-INIT-200, FR-CHK-210


# implements: FR-INIT-020, FR-INIT-150
def run_fresh(args, target, batch):
    installer = Installer(target, dry_run=args.dry_run)
    name = args.name or ask("Project name", os.path.basename(target) or
                            "My Project", batch)
    settings = collect_settings(args, batch, list(DEFAULT_AREAS))
    if settings is None:
        return 2
    substitute = substitutions(name, settings)

    sys.stdout.write("\nInstalling into %s\n\n" % target)

    for src, dst in collect_spec_skeleton():
        installer.copy(src, dst, tooling=False, substitute=substitute)

    installer.put(os.path.join("specs", "srs-config.json"),
                  config_json(settings, name=name), tooling=False)

    area = settings["areas"][0]
    placeholder = PLACEHOLDER_REQ % {
        "area": area,
        "area_low": area.lower(),
        "verb": settings["modal_verbs"][0],
        "marker": settings["rationale_markers"][0],
        # The date the key requires, and the day the requirement is written is
        # the day it is installed.
        "today": datetime.date.today().isoformat(),
    }
    installer.put(os.path.join("specs", "10-fr-%s.md" % area.lower()),
                  placeholder, tooling=False)

    install_tools(installer)
    if settings["grounds"]:
        install_grounds(installer, substitute, settings["period"])
    if settings["arch"]:
        install_arch(installer, substitute)
    installer.copy(".gitattributes", ".gitattributes", tooling=False,
                   starter=True)
    install_skills(installer, substitute)
    install_agent_docs(installer, substitute)
    install_ci(installer, settings["ci"])
    install_hook(installer, describe_hooks(target))

    sys.stdout.write(installer.summary() + "\n")
    installer.print_notes()
    if args.dry_run:
        dry_run_notice()
        return 0
    installer.gitattributes_hint()
    sys.stdout.write("\nInstalled with srs_init (framework %s).\n"
                     % __version__)
    result = run_target_checker(target)
    # Said whatever the checker made of it: the dates are the thing missing,
    # so the run that needs the offer is never a clean one.
    undated_hint(target)
    if result == 0 and settings["grounds"]:
        result = run_target_grounds(target)
    if result == 0 and settings["arch"]:
        result = run_target_arch(target)
    report_to_agent()
    if result == 0:
        sys.stdout.write(
            "\nFirst steps:\n"
            "  1. Point your coding agent at AGENTS.md — a session that "
            "starts after\n"
            "     this reads it, and one already running has to be told. "
            "The\n"
            "     procedures it follows are in .claude/skills/:\n"
            "       srs          find the requirement a change belongs "
            "to, then code\n"
            "       srs-new      author one requirement through a "
            "dialog\n"
            "       srs-audit    specification against code, and whether "
            "tests prove it\n"
            "       srs-harvest  mine requirements out of code that has "
            "none yet\n"
            "       srs-upgrade  pick up a new framework version\n"
            "       srs-baseline freeze the specification at a "
            "milestone\n"
            "       srs-check    name and run the checks a change calls "
            "for\n"
            "       srs-page     read the specification as a page\n"
            "       srs-commit   prepare a commit of finished work\n"
            "       srs-build    build over several passes, against a "
            "list\n"
            "       srs-review   review finished work to two clean "
            "passes\n"
            "       srs-drive    work the backlog while the "
            "maintainer is away\n"
            "  2. Replace the placeholder requirement in "
            "specs/10-fr-%s.md; the\n"
            "     rules are in srs-dd/standard.md.\n"
            "  3. srs-dd/spec check — validates the specification and\n"
            "     regenerates the traceability matrix.\n"
            "  4. srs-dd/spec page — the same thing as a page.\n"
            "  For a new framework version: srs-dd/spec upgrade\n"
            % area.lower())
        report_wiring(installer, target)
    return result
# srs-end: FR-INIT-020, FR-INIT-150


# implements: FR-INIT-040
def install_adopt_files(installer, settings, substitute, target):
    """Everything adopt lays down beside the config, shared by the real run and by
    --dry-run. A README the project keeps under specs/ is its own and stays."""
    for service in ADOPT_SERVICE_FILES:
        rel = os.path.join("specs", service)
        if not os.path.exists(os.path.join(target, rel)):
            installer.copy(skeleton_src(rel), rel, tooling=False,
                           substitute=substitute)
    install_tools(installer)
    if settings["grounds"]:
        install_grounds(installer, substitute, settings["period"])
    if settings["arch"]:
        install_arch(installer, substitute)
    install_skills(installer, substitute)
    installer.copy(".gitattributes", ".gitattributes", tooling=False,
                   starter=True)
    install_agent_docs(installer, substitute)
    install_ci(installer, settings["ci"])
    install_hook(installer, describe_hooks(target))
# srs-end: FR-INIT-040


# implements: FR-INIT-030, FR-INIT-050
def run_adopt(args, target, batch, found_areas):
    installer = Installer(target, dry_run=args.dry_run)
    settings = collect_settings(args, batch, found_areas or list(DEFAULT_AREAS))
    if settings is None:
        return 2
    missing_areas = sorted(set(found_areas) - set(settings["areas"]))
    if missing_areas:
        sys.stdout.write(
            "warning: areas discovered in the spec but not in your list: "
            "%s — their requirements will fail identifier validation.\n"
            % ", ".join(missing_areas))

    docs_absent = [doc for doc in ("CLAUDE.md", "AGENTS.md")
                   if not os.path.exists(os.path.join(target, doc))]
    name = None
    if docs_absent:
        name = args.name or ask("Project name",
                                os.path.basename(target) or "My Project",
                                batch)
    substitute = substitutions(name, settings)

    specs_dir = os.path.join(target, "specs")
    tools_dir = os.path.join(target, SRS_TOOLS)
    config_path = os.path.join(specs_dir, "srs-config.json")
    leftover_path = os.path.join(tools_dir, ADOPT_LEFTOVER)

    if args.dry_run:
        # Skipped whole under --dry-run: the checker reads the configuration out of the
        # target, which only the real run writes, and that run validates before touching
        # anything else.
        installer.created.append(os.path.join("specs", "srs-config.json"))
        install_adopt_files(installer, settings, substitute, target)
        sys.stdout.write("\n" + installer.summary() + "\n")
        installer.print_notes()
        dry_run_notice("The existing specification was not validated "
                       "against the proposed configuration — the real "
                       "run does that first, and leaves the target "
                       "untouched if it fails.")
        return 0

    # A leftover from an adopt that crashed under an earlier version is ours
    # to remove — the single documented exception to the byte-identical
    # guarantee.
    if os.path.exists(leftover_path):
        os.remove(leftover_path)

    wrote_config = False
    committed = False       # flips True at the point of no return
    try:
        # The configuration is the one file written before the validation,
        # and the only thing the rollback below has to undo: nothing of the
        # tooling is copied until the specification has passed.
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(config_json(settings, adopting=True, name=name))
        wrote_config = True

        sys.stdout.write("Validating the existing specification against "
                         "the proposed configuration:\n")
        sys.stdout.flush()
        # The framework's own checker, over the target: nothing of ours is in
        # that repository yet, and a reading that takes the project it is
        # about writes no file the rollback would have to undo (ADR-0090).
        # implements: FR-INIT-410
        # Read as a value rather than streamed, because the one error a
        # specification written before 0.26.0 cannot help has to be told from
        # the rest: the date became a required key then (ADR-0073), and the
        # command that writes it is installed by the run being validated.
        text, aside, rc = Checker(Repository(target),
                                  Project(target)).report(write=False)
        output = ("%s\n" % aside if aside else "") + ("%s\n" % text if text else "")
        sys.stdout.write(output)
        sys.stdout.flush()
        errors = [line for line in output.splitlines()
                  if line.startswith("error: ")]
        if rc != 0 and errors and all(line.endswith(MISSING_DATE)
                                      for line in errors):
            sys.stdout.write(
                "\nEvery error above is a missing `created` date, which this "
                "version\nmade a required key. The install goes on; the "
                "command below writes them.\n")
            rc = 0
        # srs-end: FR-INIT-410
        if rc != 0:
            sys.stdout.write(
                "\nValidation failed — nothing was installed. Fix the "
                "specification or the lexicon and re-run (the srs-init "
                "agent skill can derive the lexicon for you).\n")
            return 3

        engine = os.path.join(target, ENGINE)
        if os.path.isdir(engine):
            old_version = read_target_version(target)
            sys.stdout.write(
                "\nAdopt will replace the existing %s/ (%s) with the "
                "framework engine %s; the old files remain in your git "
                "history.\n" % (ENGINE.replace(os.sep, "/"),
                                old_version or "unversioned", __version__))
            answer = ask("Replace %s/? (Y/n)" % ENGINE.replace(os.sep, "/"),
                         "Y", batch)
            if answer.strip().lower() in ("n", "no"):
                sys.stdout.write("Aborted by user; nothing was changed.\n")
                return 3
        committed = True                        # the point of no return
        installer.created.append(os.path.join("specs", "srs-config.json"))
    finally:
        if not committed:
            if wrote_config and os.path.exists(config_path):
                os.remove(config_path)

    # Past the point of no return: failures below keep the config and
    # whatever was written and report partial completion instead of rolling
    # back.
    try:
        install_adopt_files(installer, settings, substitute, target)

        sys.stdout.write("\n" + installer.summary() + "\n")
        installer.print_notes()
        installer.gitattributes_hint()
        sys.stdout.write("\nAdopted with srs_init (framework %s).\n"
                         % __version__)
    except Exception as exc:            # noqa: BLE001 — report, don't roll back
        sys.stdout.write("\n" + installer.summary() + "\n")
        sys.stdout.write(
            "\nPartial completion: the config is installed, but a later "
            "step failed: %s\nRe-run to finish (the target will be "
            "detected as initialized).\n" % exc)
        return 1

    result = run_target_checker(target)
    # Said whatever the checker made of it: the dates are the thing missing,
    # so the run that needs the offer is never a clean one.
    undated_hint(target)
    if result == 0 and settings["grounds"]:
        result = run_target_grounds(target)
    if result == 0 and settings["arch"]:
        result = run_target_arch(target)
    report_to_agent()
    if result == 0:
        sys.stdout.write(
            "\nNext steps: commit the regenerated "
            "specs/90-traceability.md together with the new tooling.\n")
        report_wiring(installer, target)
    return result
# srs-end: FR-INIT-030, FR-INIT-050


# The engine's modules sat directly in srs_cli/ while this release was being
# built, and an upgrade copies the current layout without touching what is
# no longer shipped: two copies of a reading is one a stale import could
# still find (ADR-0096). The names are listed rather than read off this
# repository, because what has to be removed is what an older version wrote
# and not what this one ships.
RETIRED_MODULES = {
    "command.py": "base", "output.py": "base", "registry.py": "base",
    "surface.py": "base", "tools.py": "base",
    "arch.py": "read", "arch_doc.py": "read", "check.py": "read",
    "grounds.py": "read", "parse.py": "read", "view.py": "read",
    "view_model.py": "read", "view_page.py": "read",
}


# implements: FR-INIT-450
def retired_modules(installer):
    """The engine's modules an earlier version left directly in srs_cli/, as
    (where it is, where this version writes it) — only where this run put the
    current copy there, and only where the file is ours by its marker.

    Read off what the run installed rather than off the target's disk: under
    --dry-run nothing has been written, and every target this is for has the
    module at the old path and nothing at the new one, so a disk reading would
    have the dry run list nothing the real run then removes."""
    written = set(installer.created) | set(installer.refreshed)
    found = []
    for name, home in sorted(RETIRED_MODULES.items()):
        old = os.path.join(SRS_TOOLS, "srs_cli", name)
        new = os.path.join(SRS_TOOLS, "srs_cli", home, name)
        if new not in written:
            continue
        path = os.path.join(installer.target, old)
        if not os.path.exists(path):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                if RE_MARKER.search(handle.read()):
                    found.append((old, new))
        except OSError:
            pass
    return found


def migrate_modules(installer, retired):
    """Deletes the engine's modules at the paths an earlier version wrote them to."""
    for old, new in retired:
        installer.moved.append("%s -> %s" % (old.replace(os.sep, "/"), new.replace(os.sep, "/")))
        if not installer.dry_run:
            os.remove(os.path.join(installer.target, old))
    if retired:
        installer.notes.append(
            "the engine's modules are now grouped into packages — the command "
            "in srs_cli/base/, the readings in srs_cli/read/ — and the copies "
            "at the old paths were removed.")
# srs-end: FR-INIT-450


# implements: FR-INIT-340
def old_layout_files(target):
    """What an earlier version wrote outside srs-dd/ and this one moves — the tools and the
    standards — only where the file is ours by its marker.

    A loose name only: `new_home` resolves one to srs-dd/tools/, and every tool
    this version ships is a module inside the engine's package, which no layout
    outside srs-dd/ ever held."""
    old = [os.path.join("tools", name)
           for name in TOOLS + GROUNDS_TOOLS + ARCH_TOOLS
           if os.sep not in name]
    old += [os.path.join("specs", "README.md"), os.path.join("grounds", "README.md"),
            os.path.join("arch", "README.md")]
    found = []
    for rel in old:
        path = os.path.join(target, rel)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    if RE_MARKER.search(handle.read()):
                        found.append(rel)
            except OSError:
                pass
    return found


def new_home(rel):
    name = os.path.basename(rel)
    if rel.startswith("tools" + os.sep):
        return os.path.join(SRS_TOOLS, name)
    return {"specs": SPEC_STANDARD, "grounds": GROUNDS_STANDARD,
            "arch": ARCH_STANDARD}[rel.split(os.sep)[0]]


def migrate_layout(installer, old):
    """Deletes the copies an earlier version left outside srs-dd/, once the directory holds
    the current files: two checkers is one the gate might still name."""
    for rel in old:
        installer.moved.append("%s -> %s" % (rel, new_home(rel)))
        if not installer.dry_run:
            os.remove(os.path.join(installer.target, rel))
    # An emptied tools/ is ours too; one the project uses stays.
    if old and not installer.dry_run:
        try:
            os.rmdir(os.path.join(installer.target, "tools"))
        except OSError:
            pass
    if old:
        installer.notes.append(
            "the framework's files now live under %s/; the hook, the "
            "pipelines and the guide call them there — the reports below "
            "say what each has to call." % SRS_DIR)
# srs-end: FR-INIT-340


# implements: FR-INIT-270
def run_upgrade(args, target):
    installer = Installer(target, dry_run=args.dry_run)
    sys.stdout.write("Initialized target detected — upgrade mode: "
                     "refreshing the tooling and the skills.\n")
    ignored = [flag for flag, value in (
        ("--mode", args.mode), ("--name", args.name),
        ("--areas", args.areas), ("--code-roots", args.code_roots),
        ("--test-roots", args.test_roots),
        ("--extensions", args.extensions),
        ("--modal-verbs", args.modal_verbs),
        ("--negation-words", args.negation_words),
        ("--rationale-markers", args.rationale_markers)) if value]
    if ignored:
        sys.stdout.write("Note: %s have no effect in upgrade mode — "
                         "edit specs/srs-config.json instead.\n"
                         % ", ".join(ignored))
    sys.stdout.write("\n")

    old_version = read_target_version(target)       # before the refresh
    # implements: FR-INIT-130
    # The upgrader owns the command; the three things it shows before
    # anything is written are printed from here.
    show_all = print_version_transition(old_version)
    print_whats_new(old_version, show_all)
    print_upgrade_notes(old_version, show_all)
    # srs-end: FR-INIT-130

    old = old_layout_files(target)
    install_tools(installer)
    installer.copy(".gitattributes", ".gitattributes", tooling=False,
                   starter=True)
    # implements: FR-GND-290
    # Refreshed where the register already is, added only when asked: an upgrade is what
    # every project runs, and a subsystem would arrive at projects that never heard of it.
    if has_grounds(target):
        if args.grounds == "no":
            sys.stdout.write(
                "Note: --grounds no does not remove a register that is "
                "already there; it is refreshed like the rest of the "
                "tooling. To be rid of it, delete grounds/, the "
                "register's checker and its operation — "
                "srs-dd/tools/srs_cli/read/grounds.py and "
                "srs-dd/tools/srs_cli/ops/grounds.py — and the srs-bet "
                "skill.\n")
        if args.period:
            # Same silence the note above exists to break: the register's
            # configuration is the project's and an upgrade never edits it.
            sys.stdout.write(
                "Note: --period sets the dashboard's calendar unit when a "
                "register is created, and this project already has one. To "
                "change it, edit `period` in grounds/grounds-config.json.\n")
        install_grounds(installer)
    elif args.grounds == "yes":
        sys.stdout.write("Adding the grounds register, as asked.\n")
        install_grounds(installer, period=args.period or "quarter")
    elif args.grounds is None:
        sys.stdout.write(
            "This project carries no grounds register. To add one: "
            "re-run with --grounds yes.\n")
    # srs-end: FR-GND-290
    # implements: FR-ARCH-130
    # The same promise for the architecture layer: refreshed where it is,
    # added only when this run was told to add it.
    if has_arch(target):
        if args.arch == "no":
            sys.stdout.write(
                "Note: --arch no does not remove a layer that is already "
                "there; it is refreshed like the rest of the tooling. To be "
                "rid of it, delete arch/, the layer's checker, its "
                "document and their operations — "
                "srs-dd/tools/srs_cli/read/arch.py, "
                "srs-dd/tools/srs_cli/read/arch_doc.py, "
                "srs-dd/tools/srs_cli/ops/arch.py and "
                "srs-dd/tools/srs_cli/ops/arch_doc.py — and the srs-arch "
                "skills.\n")
        install_arch(installer)
    elif args.arch == "yes":
        sys.stdout.write("Adding the architecture layer, as asked.\n")
        install_arch(installer)
    elif args.arch is None:
        sys.stdout.write(
            "This project carries no architecture layer. To add one: "
            "re-run with --arch yes.\n")
    # srs-end: FR-ARCH-130
    install_skills(installer, substitute=None)
    # implements: FR-INIT-200
    # Starters written only where absent and filled in rather than copied, so this needs the
    # answers the install took; the region is refreshed either way.
    install_agent_docs(installer, substitutions(*guide_answers(target)))
    # srs-end: FR-INIT-200
    # A pipeline starter only where this run asked for one; what the project already has is
    # its own, starter or not.
    install_ci(installer, args.ci)
    install_hook(installer, describe_hooks(target))
    migrate_layout(installer, old)
    migrate_modules(installer, retired_modules(installer))
    sys.stdout.write(installer.summary() + "\n")
    installer.print_notes()
    if args.dry_run:
        dry_run_notice()
        return 0
    installer.gitattributes_hint()
    result = run_target_checker(target)
    # Said whatever the checker made of it: the dates are the thing missing,
    # so the run that needs the offer is never a clean one.
    undated_hint(target)
    if result == 0 and has_grounds(target):
        result = run_target_grounds(target)
    if result == 0 and has_arch(target):
        result = run_target_arch(target)
    report_to_agent()
    if result == 0 and old_version != __version__:
        sys.stdout.write(
            "\nNext steps: commit the refreshed tooling and the "
            "regenerated specs/90-traceability.md.\n")
    if result == 0:
        report_wiring(installer, target)
    return result
# srs-end: FR-INIT-270


# implements: IF-CI-010
def main():
    args = parse_args()
    target = os.path.abspath(args.target)

    if is_inside(target, ROOT):
        sys.stderr.write(
            "Refusing to install into the framework repository itself "
            "(%s is inside %s).\n" % (target, ROOT))
        return 2
    if os.path.exists(target) and not os.path.isdir(target):
        sys.stderr.write("Target is not a directory: %s\n" % target)
        return 2

    # A target nothing can be written into is a refusal before anything
    # changed, not a PermissionError out of the first directory the payload
    # needs: that walk stops halfway, with whatever it had already copied in
    # place and no code saying so. A target that does not exist yet is made,
    # so the question is asked of the nearest directory above it that does.
    writable_root = target
    while not os.path.isdir(writable_root):
        parent = os.path.dirname(writable_root)
        if parent == writable_root:
            break
        writable_root = parent
    if not os.access(writable_root, os.W_OK):
        sys.stderr.write("Cannot write into %s: the target must be a writable "
                         "directory.\n" % writable_root)
        return 2

    # implements: FR-INIT-330
    # The one directory the installer rewrites without asking is the one
    # it must never touch when somebody else made it.
    if os.path.isdir(os.path.join(target, SRS_DIR)):
        try:
            with open(os.path.join(target, DIR_README), "r",
                      encoding="utf-8", errors="replace") as handle:
                ours = RE_MARKER.search(handle.read()) is not None
        except OSError:
            ours = False
        # A directory holding nothing, or nothing but the checker an adopt
        # under an earlier version left behind, is ours too: adopt removes
        # that file and carries on.
        leftover = {os.path.relpath(os.path.join(root, name), os.path.join(target, SRS_DIR))
                    for root, _dirs, names in os.walk(os.path.join(target, SRS_DIR))
                    for name in names}
        if leftover <= {os.path.join("tools", ADOPT_LEFTOVER)}:
            ours = True
        if not ours:
            sys.stderr.write(
                "%s/ exists in the target and carries no marker of the "
                "framework in its README.md: it is not ours, and the "
                "installer rewrites that directory whole. Move it and "
                "re-run; nothing was changed.\n" % SRS_DIR)
            return 2
    # srs-end: FR-INIT-330

    config_exists = os.path.exists(
        os.path.join(target, "specs", "srs-config.json"))
    if config_exists and args.mode:
        sys.stderr.write(
            "Target is initialized; drop --mode to run an upgrade, or "
            "remove specs/srs-config.json to re-initialize.\n")
        return 2
    if config_exists:
        return run_upgrade(args, target)

    raw_md, strict_count, found_areas = scan_target_spec(target)
    if args.mode == "fresh":
        mode = "fresh"
    elif args.mode == "adopt":
        if strict_count == 0:
            sys.stderr.write(
                "--mode adopt: no valid requirements found under specs/ — "
                "nothing to adopt.\n")
            return 2
        mode = "adopt"
    elif strict_count > 0:
        mode = "adopt"
    elif raw_md > 0:
        sys.stderr.write(
            "specs/ contains markdown but no requirements — refusing to "
            "guess; use --mode fresh or --mode adopt to disambiguate.\n")
        return 2
    else:
        mode = "fresh"

    batch = args.defaults
    if mode == "adopt":
        sys.stdout.write("Existing specification detected (%d requirements"
                         ", areas: %s) — adopt mode.\n\n"
                         % (strict_count, ", ".join(found_areas) or "—"))
        return run_adopt(args, target, batch, found_areas)
    return run_fresh(args, target, batch)
# srs-end: IF-CI-010


if __name__ == "__main__":
    sys.exit(main())
