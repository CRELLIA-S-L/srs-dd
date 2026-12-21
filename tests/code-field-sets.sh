#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# A requirement whose statement claims a set — every procedure, every Python
# tool, every command — names the whole set in its `code` field. An
# incomplete field is green forever: the checker proves the paths exist and
# never that they are all of them. Each set is derived from the repository
# here, so a file added to it is asked of the field on the day it lands.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# file implements: INV-SPEC-100
# file verifies: INV-SPEC-100
./srs-dd/spec model $WORK/srs-code-sets.json >/dev/null
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import glob, json, os, re, sys

with open(WORK + "/srs-code-sets.json", encoding="utf-8") as handle:
    fields = {r["id"]: r.get("code") or [] for r in json.load(handle)["requirements"]}


def skills(predicate=lambda text: True):
    found = set()
    for path in glob.glob(".claude/skills/*/SKILL.md"):
        with open(path, encoding="utf-8") as handle:
            if predicate(handle.read()):
                found.add(path)
    return found


def names_records(text):
    """A procedure that names a record to a person: by the operation that
    prints the citation, by a layer's switch for the same, or by pointing at
    the guide's rule for it."""
    return "spec cite" in text or "--cite" in text or "as `AGENTS.md` asks" in text


def prescribes_a_plural_call(text):
    """A procedure that prescribes a reading of several identifiers at once.
    The plural placeholder is how such a call is written over all of them, so
    a procedure that names the same reading one identifier at a time does not
    carry it and is not of this set."""
    return "<ID>…" in text


def handed_work_by_a_procedure():
    """A procedure another procedure hands work to, which is a moment rather
    than a request from the user: the caller names it in its own text, by path
    or by backticked name. The front matter is not read — it names the
    procedure itself and points at its neighbours — and neither is the guide,
    whose catalogue names every procedure there is; srs-arch-harvest, which
    only the guide's architecture line hands work to, is named here instead."""
    bodies = {}
    for path in glob.glob(".claude/skills/*/SKILL.md"):
        with open(path, encoding="utf-8") as handle:
            bodies[path] = handle.read().split("---", 2)[-1]
    found = {".claude/skills/srs-arch-harvest/SKILL.md"}
    for path in bodies:
        name = os.path.basename(os.path.dirname(path))
        for other, body in bodies.items():
            if other != path and (path in body or "`%s`" % name in body):
                found.add(path)
    return found


# A tool that has moved into the package is still one of the tools every rule
# below names, and is read off the directory rather than listed here: every tool
# is a reading of the engine's package (ADR-0094), which since ADR-0096 is the
# package `read`, and the package's own file is not one of them. The command's
# modules are in none of these sets — they are held to the floor and to the
# lint, and the rules below are about the tools.
tools_py = (set(glob.glob("tools/*.py"))
            | (set(glob.glob("srs-dd/tools/srs_cli/read/*.py"))
               - {"srs-dd/tools/srs_cli/read/__init__.py"}))
# Every operation the command performs is a module in one directory, and the
# only file in there that is not one is the package's own.
operations = set(glob.glob("srs-dd/tools/srs_cli/ops/*.py")) - {"srs-dd/tools/srs_cli/ops/__init__.py"}


def shipped_srs_dir():
    """Everything under srs-dd/ the installer copies, read off its own tuples, the
    source of the guide aside: it is the one file of ours whose text becomes part of
    the project's document, so a notice of ours in it would claim their file."""
    sys.path.insert(0, "tools")
    sys.dont_write_bytecode = True
    import srs_init
    tools = srs_init.TOOLS + srs_init.GROUNDS_TOOLS + srs_init.ARCH_TOOLS
    return ({os.path.join(srs_init.SRS_TOOLS, name).replace(os.sep, "/") for name in tools}
            | {path.replace(os.sep, "/") for path in srs_init.DIR_FILES}
            # The command and every module of the engine, read off the same
            # walk the installer copies them by.
            | {path.replace(os.sep, "/") for path in srs_init.engine_files()}
            | {srs_init.COMMAND.replace(os.sep, "/")}
            | {srs_init.GROUNDS_STANDARD.replace(os.sep, "/"),
               srs_init.ARCH_STANDARD.replace(os.sep, "/")}) - {srs_init.GUIDE_SOURCE.replace(os.sep, "/")}

# The requirement, the kind of path it claims, and the set of that kind it
# must name — the kind filters the field, so a guide beside the procedures
# in FR-SKILL-200's field is neither required nor in the way.
CLAIMS = (
    ("FR-SKILL-020", r"^\.claude/skills/", skills()),
    # srs-upgrade names `--cite` only to forbid it: the identifiers it relays
    # are the framework's, and the citation would find the project's own.
    ("FR-SKILL-200", r"^\.claude/skills/",
     skills(names_records) - {".claude/skills/srs-upgrade/SKILL.md"}),
    ("NFR-SPEC-010", r"^(srs-dd/)?tools/.*\.py$", tools_py),
    # Every procedure that prescribes the reading, and every procedure another
    # one hands work to: both fields also name the guides, which the kind
    # leaves out, since the guides are not procedures of this directory.
    ("FR-SKILL-980", r"^\.claude/skills/", skills(prescribes_a_plural_call)),
    ("FR-SKILL-800", r"^\.claude/skills/", handed_work_by_a_procedure()),
    # Every command: the Python tools less the module the checkers import,
    # and the local gate.
    ("CON-SPEC-030", r"^(srs-dd/)?tools/", (tools_py - {"srs-dd/tools/srs_cli/read/parse.py"}) | {"tools/ci_selftest.sh"}),
    # Every tool that reads an identifier's number, and every one that
    # orders identifiers: the grammar and the order are the parser's, and
    # whatever uses them is bound by the invariant — a plugin that holds a
    # command's code among them, which is why these two read the operations
    # as well as the tools.
    ("INV-SPEC-080", r"^(srs-dd/)?tools/",
     {p for p in tools_py | operations if "NUMBER" in open(p, encoding="utf-8").read()}),
    ("INV-SPEC-090", r"^(srs-dd/)?tools/",
     {p for p in tools_py | operations if "id_key" in open(p, encoding="utf-8").read()}),
    # Every file of the framework's own directory the installer copies: the
    # tools of the core and of both layers, the standards and the documents.
    # The source of the guide is excused by name — its text lands inside the
    # project's own AGENTS.md — and the skills are a directory in the field,
    # which the kind leaves out.
    ("FR-INIT-280", r"^srs-dd/", shipped_srs_dir()),
    # Every operation: the modules of the operations directory itself, which
    # is what the kind says — a file directly in it, so the library package
    # beside them is not of this kind and neither is the surface the two ways
    # of reaching a tool live on, both of which are in the same field.
    ("FR-DB-020", r"^srs-dd/tools/srs_cli/ops/[^/]+\.py$", operations),
)


def check(fields, claims):
    problems = []
    for rid, kind, wanted in claims:
        named = {path for path in fields.get(rid, []) if re.search(kind, path)}
        problems += ["%s claims %s and its code field does not name it" % (rid, path)
                     for path in sorted(wanted - named)]
        problems += ["%s names %s, which is not of the set it claims" % (rid, path)
                     for path in sorted(named - wanted)]
    return problems


# --- Negation first: a member left out and a path that does not belong are
# --- each reported; a path of another kind in the same field is neither.
lab = check({"R-1": ["tools/a.py", "tools/stray.py", "AGENTS.md"]},
            (("R-1", r"^tools/", {"tools/a.py", "tools/b.py"}),))
assert lab == ["R-1 claims tools/b.py and its code field does not name it",
               "R-1 names tools/stray.py, which is not of the set it claims"], lab
print("code-field-sets: a member the field leaves out and a path outside the set are each red")

found = check(fields, CLAIMS)
for line in found:
    print("  " + line)
if found:
    print("code-field-sets: %d problem(s)" % len(found))
    sys.exit(1)
print("code-field-sets: every field claiming a set names all of it (%s)"
      % ", ".join("%s %d" % (rid, len(wanted)) for rid, _kind, wanted in CLAIMS))
PY
