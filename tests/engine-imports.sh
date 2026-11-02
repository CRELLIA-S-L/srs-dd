#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The direction of every import inside the engine's package: a module reads a
# sibling package or one below it, never the package it sits in.
#
# file verifies: INV-DB-020
#
# Read off the files rather than off a list of allowed paths, because the thing
# being checked is written in the import line: a module added to the package
# tomorrow is covered the day it lands, and a list would have passed the layout
# this rule was written to end.
set -eo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import io
import os
import shutil
import sys
import tempfile

ENGINE = os.path.join("srs-dd", "tools")
PACKAGE = "srs_cli"


def modules(root):
    """Every module of the package under that root, as (path, the package it sits in).

    A line of prose beginning exactly as an import does would be read as one,
    which is a false red rather than a false green: whoever meets it rewords
    the sentence, and the rule itself is never quietly satisfied.
    """
    found = []
    for where, dirs, names in os.walk(os.path.join(root, ENGINE, PACKAGE)):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        dotted = os.path.relpath(where, os.path.join(root, ENGINE)).replace(os.sep, ".")
        found += [(os.path.join(where, name), dotted) for name in sorted(names) if name.endswith(".py")]
    return found


def named(line, home):
    """The dotted name an import line reaches for, resolved to an absolute one, or nothing.

    A relative import is resolved against the package the file sits in, so the
    two spellings of one import are judged the same way.
    """
    words = line.split()
    if words[:1] == ["import"] and words[1].startswith(PACKAGE + "."):
        return words[1].split(",")[0]
    if words[:1] != ["from"] or len(words) < 2:
        return None
    target = words[1]
    if target.startswith("."):
        dots = len(target) - len(target.lstrip("."))
        parts = home.split(".")[:len(home.split(".")) - dots + 1]
        rest = target[dots:]
        return ".".join(parts + ([rest] if rest else []))
    return target if target == PACKAGE or target.startswith(PACKAGE + ".") else None


def holder(dotted, root):
    """The package an import of that dotted name reads from: the name itself where
    it is a package, and its parent where it is a module."""
    where = os.path.join(root, ENGINE, *dotted.split("."))
    if os.path.isdir(where):
        return dotted
    return dotted.rpartition(".")[0]


def encloses(outer, inner):
    """Whether the first package is one the second sits inside, the two being different."""
    return inner != outer and inner.startswith(outer + ".")


def problems(root):
    """[(path, line number, the package read)] for every import of an enclosing package."""
    found = []
    for path, home in modules(root):
        with io.open(path, encoding="utf-8") as handle:
            for number, line in enumerate(handle, 1):
                dotted = named(line.strip(), home)
                if dotted is None:
                    continue
                reads = holder(dotted, root)
                if reads and encloses(reads, home):
                    found.append((os.path.relpath(path, root).replace(os.sep, "/"), number, reads))
    return found


# --- Negation first, on a lab: both spellings of an upward import and the
# --- relative one are red, while a sibling package, a module of a sibling and
# --- a package below are not.
def lab():
    root = tempfile.mkdtemp()
    for rel in ("srs_cli", os.path.join("srs_cli", "base"), os.path.join("srs_cli", "ops"),
                os.path.join("srs_cli", "ops", "base")):
        os.makedirs(os.path.join(root, ENGINE, rel))
    def write(rel, text):
        with io.open(os.path.join(root, ENGINE, "srs_cli", rel), "w", encoding="utf-8") as handle:
            handle.write(text)
    write("__init__.py", "from srs_cli.base.command import Command\n")
    write("surface.py", "x = 1\n")
    write(os.path.join("base", "__init__.py"), "")
    write(os.path.join("base", "surface.py"), "x = 1\n")
    write(os.path.join("base", "command.py"), "from srs_cli.base.surface import x\n")
    write(os.path.join("ops", "__init__.py"), "")
    write(os.path.join("ops", "up.py"), "from srs_cli import surface\n")
    write(os.path.join("ops", "named.py"), "from srs_cli.surface import x\n")
    write(os.path.join("ops", "relative.py"), "from ..surface import x\n")
    write(os.path.join("ops", "sideways.py"), "from srs_cli.base import surface\nfrom srs_cli.base.surface import x\n")
    write(os.path.join("ops", "below.py"), "from .base import held\nfrom srs_cli.ops.base import held\n")
    write(os.path.join("ops", "base", "__init__.py"), "held = 1\n")
    return root


where = lab()
found = problems(where)
assert sorted(found) == [("srs-dd/tools/srs_cli/ops/named.py", 1, "srs_cli"),
                         ("srs-dd/tools/srs_cli/ops/relative.py", 1, "srs_cli"),
                         ("srs-dd/tools/srs_cli/ops/up.py", 1, "srs_cli")], sorted(found)
shutil.rmtree(where)
sys.stdout.write("engine-imports: both spellings of an upward import and the relative one are red, "
                 "and a sibling package, a module of one and a package below are not\n")

# --- Then the repository.
found = problems(".")
for path, number, reads in found:
    sys.stderr.write("engine-imports: %s:%d reads %s, the package it sits in — a module reads a "
                     "sibling or a package below it (INV-DB-020)\n" % (path, number, reads))
if found:
    sys.exit(1)
sys.stdout.write("engine-imports: no module of the engine reads the package above it (%d modules read)\n"
                 % len(modules(".")))
PY
