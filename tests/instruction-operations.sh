#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# An instruction names the operation, not the tool behind it: nothing the
# framework writes to a reader tells them to run a tool the command reaches.
#
# file verifies: INV-SPEC-180
#
# Which tools the command reaches is read off the operations themselves, so
# a tool that gains an operation is covered the day it does. A bare path is
# not an instruction — a file inventory, a statement about what a tool
# prints, a `code` field all name a file as their subject — so what is
# refused is an invocation: the path with an interpreter or a shell in front
# of it, or standing alone as a line of a script. The installer is read for
# the same reason the documents are: what it prints after a run is read and
# followed. The tools themselves are not: a usage line inside one describes
# how that file is invoked, and a reader who got there is past the door.
set -eo pipefail
cd "${1:-$(dirname "$0")/..}"

python3 - <<'PY'
import glob
import io
import os
import re
import sys
import tempfile

ENGINE = "srs-dd/tools/srs_cli/ops"
REACHED = re.compile(r"(?:delegate|spawn)\(\s*\"(srs_[a-z_]+)\"")


def reached(root):
    """The tools the command performs an operation through."""
    found = set()
    for path in sorted(glob.glob(os.path.join(root, ENGINE, "*.py"))):
        with io.open(path, encoding="utf-8") as handle:
            found |= set(REACHED.findall(handle.read()))
    return found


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


def told(text, tools):
    """The lines that tell a reader to run one of these tools, each with the
    call that was written."""
    # An invocation: an interpreter, a shell, `exec`, the start of a line, or
    # the start of a step or a list item — and then the path.
    call = re.compile(r"(?:python3?|sh|bash|exec|^|^\s*[-*]\s*|\|\s*)\s*"
                      r"(srs-dd/tools/(%s)\.py)" % "|".join(sorted(tools)), re.M)
    return [(match.group(1), match.start()) for match in call.finditer(text)]


def problems(root):
    tools = reached(root)
    if not tools:
        sys.exit("instruction-operations: no tool found behind any operation; "
                 "the engine moved, and this suite is reading nothing")
    found = []
    for path in instructing(root):
        text = read(path)
        for call, at in told(text, tools):
            line = text.count("\n", 0, at) + 1
            found.append((os.path.relpath(path, root), line, call))
    return found


# --- Negation first, on a lab: an instruction naming a tool is red, the same
# --- path as the subject of a sentence is not, and a tool no operation reaches
# --- is nobody's business here.
lab = tempfile.mkdtemp()
os.makedirs(os.path.join(lab, ENGINE))
os.makedirs(os.path.join(lab, "docs"))
with io.open(os.path.join(lab, ENGINE, "check.py"), "w", encoding="utf-8") as handle:
    handle.write('return delegate("srs_check", call)\n')
with io.open(os.path.join(lab, "README.md"), "w", encoding="utf-8") as handle:
    handle.write("Run `python3 srs-dd/tools/srs_check.py` first.\n")
with io.open(os.path.join(lab, "docs", "install.md"), "w", encoding="utf-8") as handle:
    handle.write("The installer copies `srs-dd/tools/srs_check.py` into the project,\n"
                 "and `python3 srs-dd/tools/srs_init.py path/to/project` puts it there.\n")
with io.open(os.path.join(lab, "CHANGELOG.md"), "w", encoding="utf-8") as handle:
    handle.write("# Changelog\n\n## [0.2.0]\n\nAfter upgrading, run `srs-dd/spec check`.\n"
                 "\n## [0.1.0]\n\nAfter upgrading, run `python3 srs-dd/tools/srs_check.py`.\n")
assert reached(lab) == {"srs_check"}, reached(lab)
assert problems(lab) == [("README.md", 1, "srs-dd/tools/srs_check.py")], problems(lab)
print("instruction-operations: an instruction naming a tool is red, the same path as a "
      "subject is not, and a tool no operation reaches is not looked at")

# --- Then the repository.
found = problems(".")
for path, line, call in found:
    sys.stderr.write("instruction-operations: %s:%d tells the reader to run %s — name the "
                     "command's operation instead (INV-SPEC-180)\n" % (path, line, call))
if found:
    sys.exit(1)
sys.stdout.write("instruction-operations: nothing the framework writes to a reader names a tool "
                 "the command reaches (%d files, %d tools)\n"
                 % (len(instructing(".")), len(reached("."))))
PY
