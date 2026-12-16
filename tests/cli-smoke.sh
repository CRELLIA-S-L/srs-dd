#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The command: one call performs the operation its first argument names, and an
# operation is performed because its module sits in the operations directory.
#
# file verifies: FR-DB-010, FR-DB-040, IF-DB-030
#
# The third assertion runs against a copy of the payload rather than against
# this repository, because proving that a module placed in the directory is
# performed means placing one, and a suite that writes into srs-dd/tools/ops
# leaves the tree it was run in dirty.
set -eo pipefail
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# verifies: FR-DB-010
python3 srs-dd/spec cite FR-DB-010 | grep -q "FR-DB-010 — One command, and the first argument names the operation"
python3 srs-dd/spec vocabulary | grep -q "modal verbs"
# srs-end: FR-DB-010

# verifies: FR-DB-040, IF-DB-030, FR-DB-100
COPY=$WORK/srs-cli
rm -rf "$COPY"
mkdir -p "$COPY"
cp -R srs-dd "$COPY/srs-dd"
cat > "$COPY/srs-dd/tools/srs_cli/ops/hello.py" <<'PY'
from srs_cli.base.surface import Answer, operation


@operation
class Hello:
    name = "hello"

    @classmethod
    def run(cls, args):
        return Answer(text="hello from a module nobody listed")
PY
python3 "$COPY/srs-dd/spec" hello | grep -q "hello from a module nobody listed"
# and the import a module's author reaches for first, sitting inside a
# package: the relative one. It works because the modules are imported as
# part of `srs_cli.ops` rather than by their file. Two dots and then the
# command's own package, never two dots and a module: nothing sits directly
# in `srs_cli` for the shorter spelling to reach (INV-DB-020).
cat > "$COPY/srs-dd/tools/srs_cli/ops/relative.py" <<'REL'
from ..base.surface import Answer, operation


@operation
class Relative:
    name = "relative"

    @classmethod
    def run(cls, args):
        return Answer(text="a relative import worked")
REL
python3 "$COPY/srs-dd/spec" relative | grep -q "a relative import worked"
# The word above the class is the whole declaration: the module writes no
# base list, and the type is the class's ancestor all the same. Asserted
# three ways — the register holds a class, that class is of the type, and the
# type is in its ancestry rather than registered beside it.
OPS="$COPY/srs-dd/tools" python3 -c '
import os, sys
from pathlib import Path

sys.dont_write_bytecode = True
tools = Path(os.environ["OPS"])
sys.path.insert(0, str(tools))
import srs_cli
import srs_cli.base.surface

hello = srs_cli.Command().registry.lookup("hello")
assert isinstance(hello, type), hello
assert issubclass(hello, srs_cli.base.surface.Operation), hello.__mro__
assert srs_cli.base.surface.Operation in hello.__mro__, hello.__mro__
'
# and a declaration missing one of the three members is refused as the
# module is read rather than where somebody runs it (FR-DB-100)
cat > "$COPY/srs-dd/tools/srs_cli/ops/half.py" <<'HALF'
from srs_cli.base.surface import operation


@operation
class Half:
    name = "half"
HALF
REFUSED=$(python3 "$COPY/srs-dd/spec" hello 2>&1 >/dev/null) || true
printf '%s\n' "$REFUSED" | grep -q "half.py was not loaded"
printf '%s\n' "$REFUSED" | grep -q "declares no run"
# A family of operations may share a reading through a base of its own: a
# plain class nobody declared, which is therefore no operation at all, so
# the register holds the leaf and nothing of the family.
cat > "$COPY/srs-dd/tools/srs_cli/ops/family.py" <<'FAM'
from srs_cli.base.surface import Answer, operation


class Shared:
    @classmethod
    def arguments(cls, parser):
        parser.add_argument("--loud", action="store_true")


@operation
class Quiet(Shared):
    name = "quiet"

    @classmethod
    def run(cls, args):
        return Answer(text="loud" if args.loud else "quiet")
FAM
rm -f "$COPY/srs-dd/tools/srs_cli/ops/half.py"
python3 "$COPY/srs-dd/spec" quiet | grep -q "^quiet$"
python3 "$COPY/srs-dd/spec" quiet --loud | grep -q "^loud$"
LISTED=$(python3 "$COPY/srs-dd/spec" 2>&1) || true
printf '%s\n' "$LISTED" | grep -q "quiet"
if printf '%s\n' "$LISTED" | grep -q "Shared"; then
    echo "FAIL IF-DB-030 — a family's own base was registered as an operation"
    exit 1
fi
rm -rf "$COPY"
# srs-end: FR-DB-040, IF-DB-030, FR-DB-100

# verifies: FR-DB-030
# Both ways in: no operation named, and a name that is not one of its own.
# The order is asserted because the register fills in whatever order the
# modules were imported, and only the printing sorts.
EMPTY=$(python3 srs-dd/spec 2>&1) || true
printf '%s\n' "$EMPTY" | grep -q "cite"
printf '%s\n' "$EMPTY" | grep -q "vocabulary"
UNKNOWN=$(python3 srs-dd/spec nosuchthing 2>&1) || true
printf '%s\n' "$UNKNOWN" | grep -q "nosuchthing"
printf '%s\n' "$UNKNOWN" | grep -q "cite"
FIRST=$(printf '%s\n' "$UNKNOWN" | grep -o "cite\|vocabulary" | head -1)
test "$FIRST" = "cite"
# srs-end: FR-DB-030

# verifies: IF-DB-010
# The three numbers a caller branches on, and all three through the command
# itself rather than through any one operation.
python3 srs-dd/spec cite FR-DB-010 >/dev/null
CODE=0; python3 srs-dd/spec cite FR-NOPE-999 >/dev/null 2>&1 || CODE=$?
test "$CODE" = "1"
CODE=0; python3 srs-dd/spec nosuchthing >/dev/null 2>&1 || CODE=$?
test "$CODE" = "2"
CODE=0; python3 srs-dd/spec >/dev/null 2>&1 || CODE=$?
test "$CODE" = "2"

# The `--strict` clause: a warning is worth 1 only under it, and the
# operation that prices a warning is the checker. Against a copy of the
# working tree, because this repository's own specification holds no
# warning to price and the copy is where one can be added — the whole tree,
# since the fields of a real specification name skills and templates as
# well as tools, and a partial copy fails for reasons of its own.
STRICT=$WORK/srs-cli-strict
rm -rf "$STRICT"
mkdir -p "$STRICT"
tar --exclude ./.git --exclude ./.srs-site --exclude ./public -cf - . | ( cd "$STRICT" && tar -xf - )
find "$STRICT" -name '__pycache__' -type d -exec rm -rf {} +
cat >> "$STRICT/specs/10-fr-chk.md" <<'MD'

### FR-CHK-995 — A requirement nothing links to or from

```yaml
status: deferred
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
created: 2026-10-28
```

The checker **shall** be given something to warn about.
MD
WARNED=$(cd "$STRICT" && python3 srs-dd/spec check --no-write 2>&1) || true
printf '%s\n' "$WARNED" | grep -q "FR-CHK-995 is linked to nothing"
CODE=0; ( cd "$STRICT" && python3 srs-dd/spec check --no-write >/dev/null 2>&1 ) || CODE=$?
test "$CODE" = "0"
CODE=0; ( cd "$STRICT" && python3 srs-dd/spec check --no-write --strict >/dev/null 2>&1 ) || CODE=$?
test "$CODE" = "1"

# A configuration the run cannot be read through is the third code too, and a
# refusal with the file in it rather than a stack: the specification's own and
# that of each layer the project keeps. The twelve operations that write
# already answer this way; the readings answered with a traceback and 1, which
# no caller can branch on. The arch layer's refusal is a class of its own, so
# it is asked for separately — one catch of one class would pass this suite
# with that layer still crashing.
BROKEN=$WORK/srs-cli-broken
rm -rf "$BROKEN"
mkdir -p "$BROKEN/specs" "$BROKEN/grounds" "$BROKEN/arch"
cp -R srs-dd "$BROKEN/srs-dd"
find "$BROKEN" -name '__pycache__' -type d -exec rm -rf {} +
printf '{"areas": {"CORE": {}}}\n' > "$BROKEN/specs/srs-config.json"
printf '{}\n' > "$BROKEN/grounds/grounds-config.json"
printf '{}\n' > "$BROKEN/arch/arch-config.json"
for config in specs/srs-config.json grounds/grounds-config.json arch/arch-config.json; do
    WAS=$(cat "$BROKEN/$config")
    printf '{ not json\n' > "$BROKEN/$config"
    CODE=0; SAID=$(cd "$BROKEN" && python3 srs-dd/spec vocabulary 2>&1) || CODE=$?
    test "$CODE" = "2" || { echo "FAIL IF-DB-010 — $config broken answered $CODE, not 2"
                            printf '%s\n' "$SAID"; exit 1; }
    printf '%s' "$SAID" | grep -q "$config" \
        || { echo "FAIL IF-DB-010 — the refusal does not name $config"; printf '%s\n' "$SAID"; exit 1; }
    if printf '%s' "$SAID" | grep -q "Traceback"; then
        echo "FAIL IF-DB-010 — $config broken ended in a traceback"; printf '%s\n' "$SAID"; exit 1
    fi
    printf '%s' "$WAS" > "$BROKEN/$config"
done
echo "cli-smoke: a configuration nothing can be read through is refused in the third code, not crashed"

# srs-end: IF-DB-010

# verifies: FR-DB-020
# The gate is the one operation whose answer is written by programs it runs
# rather than by itself, so it is run as a child of its own and captured
# whole. In the same lab, and for a second reason: the gate reads git and
# compares what the checkers wrote with what the index holds, and a suite
# may not touch the index of the repository it runs in (FR-CI-090).
( cd "$STRICT" && git init -q . && git config user.email ci@example.com \
                && git config user.name CI && git add -A && git commit -qm "the lab as it stands" )
# The requirement appended above is not in the matrix that commit holds, so
# the gate refuses, names the stale file, and carries the checker's own
# first line — which never passes through the command's process at all.
STALE=$(cd "$STRICT" && python3 srs-dd/spec gate 2>&1) || true
printf '%s\n' "$STALE" | grep -q "Files scanned"
printf '%s\n' "$STALE" | grep -q "specs/90-traceability.md was regenerated"
CODE=0; ( cd "$STRICT" && python3 srs-dd/spec gate >/dev/null 2>&1 ) || CODE=$?
test "$CODE" = "1"
# and with what the checkers wrote in the index, the same call passes
( cd "$STRICT" && git add specs/90-traceability.md grounds/90-dashboard.md arch/90-map.md )
CODE=0; ( cd "$STRICT" && python3 srs-dd/spec gate >/dev/null 2>&1 ) || CODE=$?
test "$CODE" = "0"
rm -rf "$STRICT"
# srs-end: FR-DB-020

# verifies: IF-DB-010
# An operation whose layer this project does not keep. A layer's own module of
# the engine is installed only where the project keeps the layer, and its
# plugin imports it: a refresh that left the two apart is a module that will
# not load, which the loader says out loud and the contract prices at 2 — a
# call that could not run at all — where the import's own traceback would tell
# the caller nothing and exit 1.
NOLAYER=$WORK/srs-cli-nolayer
rm -rf "$NOLAYER"
mkdir -p "$NOLAYER"
cp -R srs-dd "$NOLAYER/srs-dd"
cp -R specs "$NOLAYER/specs"
find "$NOLAYER" -name '__pycache__' -type d -exec rm -rf {} +
rm -f "$NOLAYER/srs-dd/tools/srs_cli/read/grounds.py" "$NOLAYER/srs-dd/tools/srs_cli/read/arch.py" \
      "$NOLAYER/srs-dd/tools/srs_cli/read/arch_doc.py"
for op in "grounds --no-write" "arch --no-write" "arch-doc"; do
    # The operations of the two optional layers, each reading through a module
    # this project does not have. The gate is not among them: it is a plugin
    # that every project has, and it skips a layer whose configuration is
    # absent — which `tests/installer-smoke.sh` holds it to in a target
    # without them.
    SAID=$(cd "$NOLAYER" && python3 srs-dd/spec $op 2>&1) || true
    printf '%s\n' "$SAID" | grep -q "was not loaded"
    if printf '%s\n' "$SAID" | grep -q "Traceback"; then
        echo "FAIL: $op answered with a traceback where the tool is not installed" >&2
        exit 1
    fi
    CODE=0; ( cd "$NOLAYER" && python3 srs-dd/spec $op >/dev/null 2>&1 ) || CODE=$?
    test "$CODE" = "2"
done
# and the operations that need no layer answer as they always did
( cd "$NOLAYER" && python3 srs-dd/spec list --area DB ) | grep -q "FR-DB-010"
rm -rf "$NOLAYER"
# srs-end: IF-DB-010

# verifies: IF-DB-020
# Asserted through the shape of the answer, not through "it looks like JSON":
# the viewer has a `--json` of its own, and a flag forwarded to it by mistake
# would print a model that also mentions the identifier asked about.
python3 srs-dd/spec vocabulary --json | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert isinstance(d, dict) and "lines" in d, d
assert any("modal verbs" in line for line in d["lines"]), d
'
python3 srs-dd/spec cite --json FR-DB-010 | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert any("FR-DB-010" in line for line in d["lines"]), d
'
# srs-end: IF-DB-020

# verifies: FR-DB-050, FR-DB-060, FR-DB-080, FR-DB-070
# Against a copy again: the three failures have to be placed in the
# directory to happen, and this repository's own payload stays clean.
COPY=$WORK/srs-cli
rm -rf "$COPY"
mkdir -p "$COPY"
cp -R srs-dd "$COPY/srs-dd"
# the specification as well: an operation of the viewer answers from it, and
# a copy without one proves nothing about a module that loaded
cp -R specs "$COPY/specs"
# whatever bytecode this repository already carries came along with the copy;
# the assertion below is about what the command writes, not about that
find "$COPY" -name '__pycache__' -type d -exec rm -rf {} +
cat > "$COPY/srs-dd/tools/srs_cli/ops/broken.py" <<'PY'
raise RuntimeError("this module was never going to import")
PY
cat > "$COPY/srs-dd/tools/srs_cli/ops/empty.py" <<'PY'
"""A module that imports and declares no operation at all."""
PY
cat > "$COPY/srs-dd/tools/srs_cli/ops/zz_twice.py" <<'PY'
from srs_cli.base.surface import Answer, operation


@operation
class Twice:
    name = "vocabulary"

    @classmethod
    def run(cls, args):
        return Answer(text="the second claim on a name")
PY
REPORT=$(python3 "$COPY/srs-dd/spec" vocabulary 2>&1 >/dev/null) || true
printf '%s\n' "$REPORT" | grep -q "broken"
printf '%s\n' "$REPORT" | grep -q "this module was never going to import"
printf '%s\n' "$REPORT" | grep -q "empty"
printf '%s\n' "$REPORT" | grep -q "zz_twice.py declares the operation vocabulary"
printf '%s\n' "$REPORT" | grep -q "vocabulary"
# the operations of the modules that did load still run, and the name keeps
# its first claimant
KEPT=$(python3 "$COPY/srs-dd/spec" vocabulary 2>/dev/null)
python3 "$COPY/srs-dd/spec" cite FR-DB-010 2>/dev/null | grep -q "One command"
printf '%s\n' "$KEPT" | grep -q "modal verbs"
if printf '%s\n' "$KEPT" | grep -q "the second claim on a name"; then
    echo "FAIL: the refused module answered for the name it lost" >&2
    exit 1
fi
# nothing of the import is left behind in the tree the command ran in
test -z "$(find "$COPY" -name '__pycache__' -o -name '*.pyc')"
# And the other way in, which the executable's own switch does not cover: a
# caller that imports the package. A tool may reach a tool of its own
# halfway through a call — the viewer reaches the page's module when a page
# is asked for — and the switch each of these tools sets for itself was put
# back when the window that imported it closed. What must be empty
# afterwards is the tools' own directory; the package's bytecode beneath it
# was written by that caller's import, before any of this ran.
( cd "$COPY" && python3 -c "
import sys

sys.path.insert(0, \"srs-dd/tools\")
import srs_cli

srs_cli.Command().perform([\"page\", \".srs-site/index.html\"])
" )
test -z "$(find "$COPY/srs-dd/tools" -maxdepth 1 -name '__pycache__' -o -maxdepth 1 -name '*.pyc')"
rm -rf "$COPY"
# srs-end: FR-DB-050, FR-DB-060, FR-DB-080, FR-DB-070

# verifies: NFR-DB-010
# Copied, not installed: no package metadata is written anywhere, and both
# ways of starting the file work — by the interpreter and by its own shebang.
COPY=$WORK/srs-cli
rm -rf "$COPY"
mkdir -p "$COPY"
cp -R srs-dd "$COPY/srs-dd"
cp -R specs "$COPY/specs"
find "$COPY" -name '__pycache__' -type d -exec rm -rf {} +
python3 "$COPY/srs-dd/spec" vocabulary | grep -q "modal verbs"
test -x "$COPY/srs-dd/spec"
"$COPY/srs-dd/spec" vocabulary | grep -q "modal verbs"
rm -rf "$COPY"
# srs-end: NFR-DB-010

# verifies: IF-DB-010, IF-DB-020
# An operation that delegates to a tool of this repository must not let that
# tool's own exit path past the answer: what it printed is the answer, each
# stream of it where the tool put it, and the exit code is the answer's
# severity like any other.
DELEGATED=$(python3 srs-dd/spec cite 2>&1) || true
test -n "$DELEGATED"
CODE=0; python3 srs-dd/spec cite >/dev/null 2>&1 || CODE=$?
test "$CODE" = "2"
REPORTED=$(python3 srs-dd/spec cite --json FR-NOPE-999 2>/dev/null) || true
printf '%s' "$REPORTED" | python3 -c '
import json, sys

answer = json.load(sys.stdin)
assert any("FR-NOPE-999" in line for line in answer["aside"]), answer
'
# srs-end: IF-DB-010, IF-DB-020

# verifies: FR-DB-010
# The engine answers a caller inside the repository as well as a shell, and a
# library's imports must not depend on where its caller happened to stand: a
# module named like the one an operation reads through, sitting in the
# directory the call is made from, must not be the one that operation reaches.
# It cannot be while every such import names the package a module sits in —
# `from srs_cli.read import …` — and this is what would fail the day one of
# them is written bare.
SHADOW=$(mktemp -d)
cat > "$SHADOW/grounds.py" <<'FAKE'
class Grounds:
    def citations(self, wanted):
        return ("a module that is not the register", "", 0)
FAKE
ASKED=$(cd "$SHADOW" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$OLDPWD/srs-dd/tools" python3 -c "
import srs_cli

print(srs_cli.Command().perform(['grounds', '--cite', 'H-030']).text)
") || true
printf '%s\n' "$ASKED" | grep -q "H-030 —"
if printf '%s\n' "$ASKED" | grep -q "not the register"; then
    echo "FAIL: an operation reached a module from the caller's directory" >&2
    exit 1
fi
rm -rf "$SHADOW"
echo "cli-smoke: one call performs the operation its first argument names, a module placed in the directory is one, and nothing of the import is left behind"
# srs-end: FR-DB-010
