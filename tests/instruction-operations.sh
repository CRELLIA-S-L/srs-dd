#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# An instruction names the operation, not the file behind it: nothing the
# framework writes to a reader tells them to run a file the command reaches.
#
# file verifies: INV-SPEC-180
#
# Which files the command reaches is the tooling it is part of, read off the
# directory, so a module added to it is covered the day it lands. A bare path is
# not an instruction — a file inventory, a statement about what a tool
# prints, a `code` field all name a file as their subject — so what is
# refused is an invocation: the path with an interpreter or a shell in front
# of it, or standing alone as a line of a script. The installer is read for
# the same reason the documents are: what it prints after a run is read and
# followed. The tooling itself is not read: a comment inside a module
# describing how something is invoked reaches nobody who is not there already.
set -eo pipefail
cd "${1:-$(dirname "$0")/..}"

python3 - <<'PY'
import glob
import io
import os
import re
import sys
import tempfile

TOOLING = os.path.join("srs-dd", "tools")
# Every file of the framework's tooling in a project, which is now the engine's
# package whole: the command reaches all of it, and there is no tool beside it
# left for a plugin to name (ADR-0094). Read off the directory rather than off
# the plugins, which is what the ways they used to reach a tool were read from;
# the guard below is what says when this has fallen behind the engine rather
# than when nothing is wrong.


def reached(root):
    """The files of the tooling the command performs an operation through."""
    here = os.path.join(root, TOOLING)
    return {os.path.relpath(path, root).replace(os.sep, "/")
            for path in glob.glob(os.path.join(here, "**", "*.py"), recursive=True)
            if "__pycache__" not in path}


def instructing(root):
    """Everything the framework writes for somebody to read and follow."""
    def over(pattern):
        return glob.glob(os.path.join(root, pattern))
    files = (over("AGENTS.md") + over("README.md") + over("CONTRIBUTING.md")
             + over("CHANGELOG.md") + over("skeleton/AGENTS.md") + over("srs-dd/*.md")
             + over("docs/*.md") + over(".claude/skills/*/SKILL.md") + over("ci/*")
             + over(".githooks/*") + over(".github/workflows/*.yml")
             + over("CLAUDE.md") + over("skeleton/CLAUDE.md") + over("tools/srs_init.py")
             + over("tests/skill-instructions/*.txt") + over("tests/guide-parity/*.txt")
             + over("tests/eval/scenarios/*/prompt.md"))
    return sorted(path for path in files if os.path.isfile(path))


def read(path):
    """The text of a file, and of the changelog only its newest section: the
    notes of a release are followed, the notes of one that shipped are a
    record of what was true then and are not rewritten."""
    with io.open(path, encoding="utf-8") as handle:
        text = handle.read()
    if os.path.basename(path) != "CHANGELOG.md":
        return text
    first = text.find("\n## [")
    second = text.find("\n## [", first + 1)
    return text if second < 0 else text[:second]


# A file that lists paths one per line, where a path alone on a line is an
# inventory and not a command: the fixtures that hold a procedure to the files
# it must name are written that way, under a heading that says so.
INVENTORIES = (os.path.join("tests", "skill-instructions"),
               os.path.join("tests", "guide-parity"))


def told(text, tools, bare=True):
    """The lines that tell a reader to run one of these files, each with the
    call that was written."""
    # An invocation: an interpreter, a shell, `exec`, the start of a step or a
    # list item, and — outside an inventory — the start of a line.
    ways = [r"python3?", r"sh", r"bash", r"exec", r"^\s*[-*]\s*", r"\|\s*"]
    if bare:
        ways.append(r"^")
    call = re.compile(r"(?:%s)\s*(%s)(?![\w./-])"
                      % ("|".join(ways), "|".join(re.escape(tool) for tool in sorted(tools))), re.M)
    return [(match.group(1), match.start()) for match in call.finditer(text)]


def problems(root):
    tools = reached(root)
    if not tools:
        sys.exit("instruction-operations: no file of the tooling found under "
                 "srs-dd/tools/; the engine moved, and this suite is reading nothing")
    found = []
    for path in instructing(root):
        text = read(path)
        bare = not any(os.path.dirname(os.path.relpath(path, root)) == where for where in INVENTORIES)
        for call, at in told(text, tools, bare):
            line = text.count("\n", 0, at) + 1
            found.append((os.path.relpath(path, root), line, call))
    return found


# --- Negation first, on a lab: an instruction naming a tool is red, the same
# --- path as the subject of a sentence is not, and a tool no operation reaches
# --- is nobody's business here.
lab = tempfile.mkdtemp()
os.makedirs(os.path.join(lab, TOOLING, "srs_cli", "read"))
os.makedirs(os.path.join(lab, "docs"))
with io.open(os.path.join(lab, TOOLING, "srs_cli", "read", "check.py"), "w", encoding="utf-8") as handle:
    handle.write("class Checker:\n    pass\n")
with io.open(os.path.join(lab, "README.md"), "w", encoding="utf-8") as handle:
    handle.write("Run `python3 srs-dd/tools/srs_cli/read/check.py` first.\n")
with io.open(os.path.join(lab, "docs", "install.md"), "w", encoding="utf-8") as handle:
    handle.write("The installer copies `srs-dd/tools/srs_cli/read/check.py` into the project,\n"
                 "and `python3 srs-dd/tools/srs_init.py path/to/project` puts it there.\n")
with io.open(os.path.join(lab, "CHANGELOG.md"), "w", encoding="utf-8") as handle:
    handle.write("# Changelog\n\n## [0.2.0]\n\nAfter upgrading, run `srs-dd/spec check`.\n"
                 "\n## [0.1.0]\n\nAfter upgrading, run `python3 srs-dd/tools/srs_cli/read/check.py`.\n")
assert reached(lab) == {"srs-dd/tools/srs_cli/read/check.py"}, reached(lab)
assert problems(lab) == [("README.md", 1, "srs-dd/tools/srs_cli/read/check.py")], problems(lab)
print("instruction-operations: an instruction naming a file of the tooling is red, the same "
      "path as a subject is not, and a release that shipped is not read again")

# --- Then the repository.
found = problems(".")
for path, line, call in found:
    sys.stderr.write("instruction-operations: %s:%d tells the reader to run %s — name the "
                     "command's operation instead (INV-SPEC-180)\n" % (path, line, call))
if found:
    sys.exit(1)
sys.stdout.write("instruction-operations: nothing the framework writes to a reader tells it to "
                 "run a file the command reaches (%d files read, %d of the tooling)\n"
                 % (len(instructing(".")), len(reached("."))))
PY
