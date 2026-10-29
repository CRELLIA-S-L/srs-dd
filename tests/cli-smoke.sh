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

# verifies: FR-DB-010
python3 srs-dd/spec cite FR-DB-010 | grep -q "FR-DB-010 — One command, and the first argument names the operation"
python3 srs-dd/spec vocabulary | grep -q "modal verbs"
# srs-end: FR-DB-010

# verifies: FR-DB-040, IF-DB-030
COPY=/tmp/srs-cli
rm -rf "$COPY"
mkdir -p "$COPY"
cp -R srs-dd "$COPY/srs-dd"
cat > "$COPY/srs-dd/tools/srs_cli/ops/hello.py" <<'PY'
from srs_cli.surface import Answer, operation


@operation
class Hello:
    name = "hello"

    def run(self, args):
        return Answer(text="hello from a module nobody listed")
PY
python3 "$COPY/srs-dd/spec" hello | grep -q "hello from a module nobody listed"
# and the import a module's author reaches for first, sitting inside a
# package: the relative one. It works because the modules are imported as
# part of `srs_cli.ops` rather than by their file.
cat > "$COPY/srs-dd/tools/srs_cli/ops/relative.py" <<'REL'
from ..surface import Answer, operation


@operation
class Relative:
    name = "relative"

    def run(self, args):
        return Answer(text="a relative import worked")
REL
python3 "$COPY/srs-dd/spec" relative | grep -q "a relative import worked"
# The point of the decorator: the published type holds for a class that
# inherits from nothing, so a module declares an operation and never
# subclasses one. Asserted both ways round — the type holds, and the base
# is not in the class's ancestry.
OPS="$COPY/srs-dd/tools" python3 -c '
import os, sys
from pathlib import Path

sys.dont_write_bytecode = True
tools = Path(os.environ["OPS"])
sys.path.insert(0, str(tools))
import srs_cli
import srs_cli.surface

hello = srs_cli.Command().registry.lookup("hello")
assert isinstance(hello, srs_cli.surface.Operation), type(hello).__mro__
assert srs_cli.surface.Operation not in type(hello).__mro__, type(hello).__mro__
'
# and a declaration missing one of the three members is refused where it
# stands rather than where somebody runs it
cat > "$COPY/srs-dd/tools/srs_cli/ops/half.py" <<'HALF'
from srs_cli.surface import operation


@operation
class Half:
    name = "half"
HALF
REFUSED=$(python3 "$COPY/srs-dd/spec" hello 2>&1 >/dev/null) || true
printf '%s\n' "$REFUSED" | grep -q "half.py was not loaded"
printf '%s\n' "$REFUSED" | grep -q "declares no run"
rm -rf "$COPY"
# srs-end: FR-DB-040, IF-DB-030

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
STRICT=/tmp/srs-cli-strict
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
# An operation whose tool this project does not keep. The checkers of the two
# optional layers are installed only where the project keeps them, and a
# command that answers such a call with the import's own traceback has told
# the caller nothing and exited 1, where the contract publishes 2 for a call
# that could not run at all.
NOLAYER=/tmp/srs-cli-nolayer
rm -rf "$NOLAYER"
mkdir -p "$NOLAYER"
cp -R srs-dd "$NOLAYER/srs-dd"
cp -R specs "$NOLAYER/specs"
find "$NOLAYER" -name '__pycache__' -type d -exec rm -rf {} +
rm -f "$NOLAYER/srs-dd/tools/srs_grounds.py" "$NOLAYER/srs-dd/tools/srs_arch.py" \
      "$NOLAYER/srs-dd/tools/srs_arch_doc.py"
for op in "grounds --no-write" "arch --no-write" "arch-doc"; do
    # The operations of the two optional layers, each reaching a tool this
    # project does not have. The gate is not among them: it is a plugin that
    # every project has, and it skips a layer whose configuration is absent —
    # which `tests/installer-smoke.sh` holds it to in a target without them.
    SAID=$(cd "$NOLAYER" && python3 srs-dd/spec $op 2>&1) || true
    printf '%s\n' "$SAID" | grep -q "is not in this project"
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
COPY=/tmp/srs-cli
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
from srs_cli.surface import Answer, operation


@operation
class Twice:
    name = "vocabulary"

    def run(self, args):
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
COPY=/tmp/srs-cli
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
# module of the same name as one of this repository's tools, sitting in the
# directory the call is made from, must not be the one an operation reaches.
SHADOW=$(mktemp -d)
cat > "$SHADOW/srs_view.py" <<'FAKE'
def main(argv):
    print("a module that is not the viewer")
    return 0
FAKE
ASKED=$(cd "$SHADOW" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$OLDPWD/srs-dd/tools" python3 -c "
import srs_cli

print(srs_cli.Command().perform(['cite', 'FR-DB-010']).text)
") || true
printf '%s\n' "$ASKED" | grep -q "One command, and the first argument names the operation"
if printf '%s\n' "$ASKED" | grep -q "not the viewer"; then
    echo "FAIL: an operation reached a module from the caller's directory" >&2
    exit 1
fi
rm -rf "$SHADOW"
echo "cli-smoke: one call performs the operation its first argument names, a module placed in the directory is one, and nothing of the import is left behind"
# srs-end: FR-DB-010
