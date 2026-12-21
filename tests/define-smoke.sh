#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a term into the glossary: the pair becomes a row of the table of
# two columns, replaces the meaning that term already had, takes the place of
# the rows a starter carries to show the shape of one, lands where the table
# ends rather than where the file does, and refuses a call that would write
# half a row.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-define
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-220
# The glossary a project is installed with carries one row to show the shape
# of a row, and that is what the first term written takes the place of.
grep -qF '| *term* | *definition* |' specs/00-glossary.md \
    || { echo "FAIL FR-SPEC-220 — the fixture assumes a row the installed glossary no longer carries"; exit 1; }
./srs-dd/spec define Widget --means "A thing this project calls a widget" > $WORK/define.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — the first term was not written"; cat $WORK/define.log; exit 1; }
grep -qF "Widget defined" $WORK/define.log \
    || { echo "FAIL FR-SPEC-220 — the answer does not name the term"; cat $WORK/define.log; exit 1; }
# The term the caller named, not the document the row was written into.
if grep -q "00-glossary" $WORK/define.log; then
    echo "FAIL FR-SPEC-220 — the answer hands out the document the row was written into"
    cat $WORK/define.log; exit 1
fi
if grep -qF '| *term* | *definition* |' specs/00-glossary.md; then
    echo "FAIL FR-SPEC-220 — the row showing the shape of a row still stands beside the first term"
    cat specs/00-glossary.md; exit 1
fi

# A row of three cells standing among the rows of two, which is where a
# wider table's row can actually be reached: the table of terms ends where
# the rows of two cells do, and a term written lands before that row rather
# than being matched against its first cell.
python3 - <<'PY0'
path = "specs/00-glossary.md"
lines = open(path, encoding="utf-8").read().split("\n")
at = max(index for index, line in enumerate(lines) if line.startswith("| Widget |"))
lines.insert(at + 1, "| Widget | A row of three cells, which is no term | 2026-01-01 |")
open(path, "w", encoding="utf-8").write("\n".join(lines))
PY0

# The prose a glossary carries under its table: a row appended at the end of
# the file would land in it rather than at the end of the table.
cat >> specs/00-glossary.md <<'MD'

**Binding force** is the project's own convention.
MD
./srs-dd/spec define Gadget --means "A thing this project calls a gadget" > $WORK/define.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — a second term was not written"; cat $WORK/define.log; exit 1; }
./srs-dd/spec define Widget --means "A thing this project calls a widget, said again" > $WORK/define.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — a term the glossary already held was not rewritten"; cat $WORK/define.log; exit 1; }
python3 - <<'PY'
import sys

lines = open("specs/00-glossary.md", encoding="utf-8").read().split("\n")
rows = [index for index, line in enumerate(lines) if line.startswith("| Widget |") or line.startswith("| Gadget |")]
named = [lines[index].split("|")[1].strip() for index in rows]
if named != ["Widget", "Gadget", "Widget"]:
    sys.exit("FAIL FR-SPEC-220 - the rows name %s" % named)
if rows[1] != rows[0] + 1:
    sys.exit("FAIL FR-SPEC-220 - the second term was not written where the table ends: %s" % rows)
if lines[rows[0]] != "| Widget | A thing this project calls a widget, said again |":
    sys.exit("FAIL FR-SPEC-220 - the meaning was not replaced in place: %r" % lines[rows[0]])
if lines[rows[2]] != "| Widget | A row of three cells, which is no term | 2026-01-01 |":
    sys.exit("FAIL FR-SPEC-220 - the row of three cells was read as a term: %r" % lines[rows[2]])
if "**Binding force** is the project's own convention." not in lines:
    sys.exit("FAIL FR-SPEC-220 - the prose under the table is gone")
if lines.index("**Binding force** is the project's own convention.") < rows[1]:
    sys.exit("FAIL FR-SPEC-220 - a row landed under the prose rather than at the end of the table")
PY
./srs-dd/spec check > $WORK/define-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — the specification does not pass after the rows were written"; cat $WORK/define-check.log; exit 1; }

# A pipe in either cell is left to the table, which is what the character
# means in markdown: a meaning carrying one would end the row early.
./srs-dd/spec define Pipework --means "A meaning with a | in it" >/dev/null 2>&1
python3 - <<'PY'
import sys

lines = open("specs/00-glossary.md", encoding="utf-8").read().split("\n")
row = [line for line in lines if line.startswith("| Pipework |")]
if len(row) != 1 or row[0] != r"| Pipework | A meaning with a \| in it |":
    sys.exit("FAIL FR-SPEC-220 - the pipe was not left to the table: %r" % row)
PY

# The row an escaped character leaves is a row like any other: the call after
# it finds the table that row stands in, a term written lands where the table
# ends rather than above it, and the term it names is reachable again. A
# reading that divided a row at the raw character counted a cell that is not
# there, and the table ended above the first row carrying one.
./srs-dd/spec define Afterwards --means "A term written after an escaped one" > $WORK/define.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — a term written after an escaped row was refused"
         cat $WORK/define.log; exit 1; }
./srs-dd/spec define Pipework --means "A meaning with a | in it, said again" > $WORK/define.log 2>&1 \
    || { echo "FAIL FR-SPEC-220 — the term whose meaning carries an escaped character was refused"
         cat $WORK/define.log; exit 1; }
python3 - <<'PIPED'
import sys

lines = open("specs/00-glossary.md", encoding="utf-8").read().split("\n")
table = [line for line in lines if line.startswith("| ")]
piped = [index for index, line in enumerate(lines) if line.startswith("| Pipework |")]
after = [index for index, line in enumerate(lines) if line.startswith("| Afterwards |")]
if len(piped) != 1 or lines[piped[0]] != r"| Pipework | A meaning with a \| in it, said again |":
    sys.exit("FAIL FR-SPEC-220 - the row carrying the escaped character was not rewritten in place: %r"
             % [lines[index] for index in piped])
if len(after) != 1 or after[0] < piped[0]:
    sys.exit("FAIL FR-SPEC-220 - a term written after that row landed above it: %r" % table)
PIPED

# Nothing is written for a call that would leave half a row, and nothing for
# a document whose table of terms nobody opened.
cp specs/00-glossary.md $WORK/define-before.md
refused() {
    local why="$1" term="$2" means="$3" rc=0
    ./srs-dd/spec define "$term" --means "$means" > $WORK/define.log 2>&1 || rc=$?
    [ "$rc" != 0 ] || { echo "FAIL FR-SPEC-220 — $why was accepted"; cat $WORK/define.log; exit 1; }
    grep -qF "spec define:" $WORK/define.log \
        || { echo "FAIL FR-SPEC-220 — the refusal of $why does not name the operation"; cat $WORK/define.log; exit 1; }
    cmp -s specs/00-glossary.md $WORK/define-before.md \
        || { echo "FAIL FR-SPEC-220 — $why changed the glossary"; exit 1; }
}
refused "a term of no characters" "   " "Something"
refused "a meaning of no characters" "Thing" "  "
refused "a meaning breaking across two lines" "Thing" "One line
and another"
printf '# Words\n\nNo table here.\n' > specs/00-glossary.md
rc=0
./srs-dd/spec define Thing --means "Something" > $WORK/define.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-220 — a glossary with no table of terms was written into"; exit 1; }
grep -qF "holds no table of terms" $WORK/define.log \
    || { echo "FAIL FR-SPEC-220 — it does not say the glossary holds no table"; cat $WORK/define.log; exit 1; }
rm specs/00-glossary.md
rc=0
./srs-dd/spec define Thing --means "Something" > $WORK/define.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-220 — a project with no glossary was written to"; exit 1; }
grep -qF "keeps no 00-glossary.md" $WORK/define.log \
    || { echo "FAIL FR-SPEC-220 — it does not say the project keeps no glossary"; cat $WORK/define.log; exit 1; }
# srs-end: FR-SPEC-220

cd - >/dev/null
rm -rf "$LAB"
echo "define-smoke: a term is written as a row of the glossary's table, and a call that would write half a row writes none"
