#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Recording what a file of checks covers: the operation writes the pair as a
# row of the verification document's table, replaces the sentence where that
# file already has a row, and refuses a path the project keeps no check at
# without touching the document.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
ROOT=$(pwd)
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-suite
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# These cases are about a table a project has already filled, so the fixture
# puts one there with one file already described, and a paragraph under it: a
# row appended at the end of the file rather than at the end of the table
# would land after that paragraph and pass an assertion that only counts rows.
# The row the starter carries to show the shape of one goes, because what
# happens to that row is the case below and not these.
mkdir -p tests
python3 - <<'STARTER'
text = open("specs/50-verification.md", encoding="utf-8").read()
open("specs/50-verification.md", "w", encoding="utf-8").write(
    text.replace("| *a file of checks* | *what running it establishes* |\n", ""))
STARTER
printf '#!/usr/bin/env bash\necho one\n' > tests/one.sh
printf '#!/usr/bin/env bash\necho two\n' > tests/two.sh
cat >> specs/50-verification.md <<'MD'

## The suites

| Suite | Covers |
|---|---|
| `tests/one.sh` | What the first file asserted when the table was written |

Every file in the table runs in CI, one step each.
MD

# verifies: FR-SPEC-190
cp specs/50-verification.md $WORK/suite-before.md
./srs-dd/spec suite tests/two.sh --covers "What the second file asserts" > $WORK/suite.log
grep -qF "tests/two.sh described" $WORK/suite.log \
    || { echo "FAIL FR-SPEC-190 — the answer does not name the file described"; cat $WORK/suite.log; exit 1; }
# The answer names what the caller named and not the document it was written
# into, as every other write of this specification answers.
if grep -q "50-verification" $WORK/suite.log; then
    echo "FAIL FR-SPEC-190 — the answer hands out the document the row was written into"
    cat $WORK/suite.log; exit 1
fi
python3 - <<'PY'
import sys

lines = open("specs/50-verification.md", encoding="utf-8").read().split("\n")
rows = [index for index, line in enumerate(lines) if line.startswith("| `tests/")]
named = [lines[index].split("|")[1].strip().strip("`") for index in rows]
if named != ["tests/one.sh", "tests/two.sh"]:
    sys.exit("FAIL FR-SPEC-190 - the rows name %s" % named)
if rows[1] != rows[0] + 1:
    sys.exit("FAIL FR-SPEC-190 - the row was not written where the table ends: %s" % rows)
if lines[rows[1]] != "| `tests/two.sh` | What the second file asserts |":
    sys.exit("FAIL FR-SPEC-190 - the row reads %r" % lines[rows[1]])
if lines[-2] != "Every file in the table runs in CI, one step each.":
    sys.exit("FAIL FR-SPEC-190 - the paragraph under the table is no longer last: %r" % lines[-2])
PY
# One line added and nothing else of the document touched.
diff $WORK/suite-before.md specs/50-verification.md > $WORK/suite-diff.log || true
if [ "$(grep -c '^>' $WORK/suite-diff.log || true)" != 1 ] || [ "$(grep -c '^<' $WORK/suite-diff.log || true)" != 0 ]; then
    echo "FAIL FR-SPEC-190 — the write changed more than the one row"; cat $WORK/suite-diff.log; exit 1
fi

# The same file described again: the sentence is replaced where the row stands
# and the file does not gain a second row.
./srs-dd/spec suite tests/one.sh --covers "What the first file asserts now" > $WORK/suite.log
grep -qF "tests/one.sh described" $WORK/suite.log \
    || { echo "FAIL FR-SPEC-190 — the answer does not name the file described again"; cat $WORK/suite.log; exit 1; }
python3 - <<'PY'
import sys

lines = open("specs/50-verification.md", encoding="utf-8").read().split("\n")
standing = [line for line in lines if line.startswith("| `tests/one.sh`")]
if len(standing) != 1:
    sys.exit("FAIL FR-SPEC-190 - the file has %d rows after being described twice" % len(standing))
if standing[0] != "| `tests/one.sh` | What the first file asserts now |":
    sys.exit("FAIL FR-SPEC-190 - the sentence was not replaced: %r" % standing[0])
if "| `tests/two.sh` | What the second file asserts |" not in lines:
    sys.exit("FAIL FR-SPEC-190 - the other file's row was not written back as it was")
PY

# A sentence carrying the character the table is made of: the row still has
# two cells, so the document the write leaves is one a reader can parse.
./srs-dd/spec suite tests/two.sh --covers "Reads a | pipe and survives it" > $WORK/suite.log
python3 - <<'PY'
import sys

lines = open("specs/50-verification.md", encoding="utf-8").read().split("\n")
row = next(line for line in lines if line.startswith("| `tests/two.sh`"))
if row != r"| `tests/two.sh` | Reads a \| pipe and survives it |":
    sys.exit("FAIL FR-SPEC-190 - the pipe in the sentence was not left to the table: %r" % row)
PY

# A root is a directory, and a project may declare it with the separator on the
# end: the rest of the engine joins a path onto the root and cannot tell the two
# spellings apart, so a row is reached under either.
python3 - <<'PY'
import json

held = json.load(open("specs/srs-config.json", encoding="utf-8"))
held["test_roots"] = ["tests/"]
json.dump(held, open("specs/srs-config.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
./srs-dd/spec suite tests/one.sh --covers "Reached under a root written with a separator" > $WORK/suite.log 2>&1 \
    || { echo "FAIL FR-SPEC-190 — a root declared with a separator refuses the file under it"; cat $WORK/suite.log; exit 1; }
grep -qF "| \`tests/one.sh\` | Reached under a root written with a separator |" specs/50-verification.md \
    || { echo "FAIL FR-SPEC-190 — the row was not written under a root declared with a separator"; exit 1; }
python3 - <<'PY'
import json

held = json.load(open("specs/srs-config.json", encoding="utf-8"))
held["test_roots"] = ["tests"]
json.dump(held, open("specs/srs-config.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY

# Five calls the operation owes a refusal, each leaving the document exactly as
# it was: a row written for a file the project does not keep is a document the
# gate refuses afterwards, which is worse than the call refusing now.
cp specs/50-verification.md $WORK/suite-before.md
refused() {
    local name=$1 says=$2 rc=0
    shift 2
    ./srs-dd/spec suite "$@" > $WORK/suite-refused.log 2>&1 || rc=$?
    if [ "$rc" = 0 ]; then
        echo "FAIL FR-SPEC-190 — $name was written"; cat $WORK/suite-refused.log; exit 1
    fi
    grep -qF "$says" $WORK/suite-refused.log \
        || { echo "FAIL FR-SPEC-190 — the refusal of $name does not say what was wrong"; cat $WORK/suite-refused.log; exit 1; }
    cmp -s $WORK/suite-before.md specs/50-verification.md \
        || { echo "FAIL FR-SPEC-190 — the refused call for $name changed the document"; diff $WORK/suite-before.md specs/50-verification.md; exit 1; }
}
refused "a path outside the directories the project keeps its checks under" "tests" \
        specs/00-glossary.md --covers "a file of the specification, not a check"
refused "a path under them that is no file of this project" "is not a file" \
        tests/three.sh --covers "a check nobody has written"
refused "a sentence that is only spaces" "says what that file covers" \
        tests/one.sh --covers "   "
refused "a sentence that breaks across two lines" "takes one line" \
        tests/one.sh --covers "$(printf 'First line\nsecond line')"

# The document of a project that keeps no such table: the refusal says that is
# what is missing, rather than opening a table whose heading would be worded
# in the engine rather than by the project.
python3 - <<'PY'
text = open("specs/50-verification.md", encoding="utf-8").read()
open("specs/50-verification.md", "w", encoding="utf-8").write(text.split("\n## The suites")[0] + "\n")
PY
cp specs/50-verification.md $WORK/suite-before.md
refused "a document keeping no table of what a check covers" "no table" \
        tests/one.sh --covers "a sentence with nowhere to go"
# srs-end: FR-SPEC-190

# verifies: FR-SPEC-195
# A project as the installer left it: the table of checks carries one row of
# italicised phrases showing the shape of one, and the first check described
# takes its place rather than standing under it. The same document carries
# such a row in its table of recorded measurements, of three cells, and that
# one is left where it stands.
SHAPE=$WORK/srs-suite-shape
rm -rf "$SHAPE"
cd "$ROOT" || exit 9
python3 tools/srs_init.py "$SHAPE" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$SHAPE" || exit 9
mkdir -p tests
printf '#!/usr/bin/env bash\necho first\n' > tests/first.sh
# A second row of the same shape, which a project could have written itself:
# the first check takes over the one that comes first and the rest go, or the
# table keeps a row reading `*a file of checks*` under a real one forever.
python3 - <<'TWICE'
text = open("specs/50-verification.md", encoding="utf-8").read()
row = "| *a file of checks* | *what running it establishes* |\n"
open("specs/50-verification.md", "w", encoding="utf-8").write(text.replace(row, row + row, 1))
TWICE
./srs-dd/spec suite tests/first.sh --covers "What the first check establishes" > $WORK/shape.log 2>&1 \
    || { echo "FAIL FR-SPEC-195 — the first row of checks was refused"; cat $WORK/shape.log; exit 1; }
grep -qF "tests/first.sh described" $WORK/shape.log \
    || { echo "FAIL FR-SPEC-195 — the answer does not name the file described"; cat $WORK/shape.log; exit 1; }
python3 - <<'SHAPE'
import sys

lines = open("specs/50-verification.md", encoding="utf-8").read().split("\n")
two = [line for line in lines if line.startswith("|") and len(line.split("|")) == 4]
named = [line for line in two if "tests/first.sh" in line]
shapes = [line for line in two if line.count("*") >= 4]
if len(named) != 1:
    sys.exit("FAIL FR-SPEC-195 - the check's row stands %d times among %s" % (len(named), two))
if shapes:
    sys.exit("FAIL FR-SPEC-195 - the row showing the shape of one is still there: %s" % shapes)
three = [line for line in lines
         if line.startswith("|") and len(line.split("|")) == 5 and line.count("*") >= 6]
if len(three) != 1:
    sys.exit("FAIL FR-SPEC-195 - the measurements' own row showing the shape was touched: %s" % three)
SHAPE
# The check described next lands in the table the first one took over, under
# the row that is there, rather than at the end of the file: a take-over that
# left the table unreadable would pass every assertion above.
printf '#!/usr/bin/env bash\necho second\n' > tests/second.sh
./srs-dd/spec suite tests/second.sh --covers "What the second check establishes" > $WORK/shape.log 2>&1 \
    || { echo "FAIL FR-SPEC-195 — the row after the take-over was refused"; cat $WORK/shape.log; exit 1; }
python3 - <<'AGAIN'
import sys

lines = open("specs/50-verification.md", encoding="utf-8").read().split("\n")
rows = [index for index, line in enumerate(lines) if line.startswith("| `tests/")]
named = [lines[index].split("|")[1].strip().strip("`") for index in rows]
if named != ["tests/first.sh", "tests/second.sh"]:
    sys.exit("FAIL FR-SPEC-195 - the rows name %s" % named)
if rows[1] != rows[0] + 1:
    sys.exit("FAIL FR-SPEC-195 - the second row did not land in the table: %s" % rows)
AGAIN
rm -rf "$SHAPE"

# A row of the project's own, written in italics and naming a file, standing
# alone where the starter's row stood: it is that file's row and not a shape
# to be taken over, and the separator in its first cell is what tells them
# apart. Alone, because a real row beside it would keep the take-over from
# being reached at all.
OWN=$WORK/srs-suite-own
rm -rf "$OWN"
cd "$ROOT" || exit 9
python3 tools/srs_init.py "$OWN" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$OWN" || exit 9
mkdir -p tests
printf '#!/usr/bin/env bash\necho one\n' > tests/one.sh
printf '#!/usr/bin/env bash\necho two\n' > tests/two.sh
python3 - <<'ITALIC'
text = open("specs/50-verification.md", encoding="utf-8").read()
open("specs/50-verification.md", "w", encoding="utf-8").write(
    text.replace("| *a file of checks* | *what running it establishes* |",
                 "| *tests/one.sh* | *what the first one is for* |", 1))
ITALIC
# The call is refused, because such a row names no path this reads and the
# table then has none it can find; what matters is that the row is still
# there, since the reading without the separator in it gave it away.
if ./srs-dd/spec suite tests/two.sh --covers "What the second one establishes" > $WORK/own.log 2>&1; then
    echo "FAIL FR-SPEC-195 — a table whose one row this cannot read was written into"; cat $WORK/own.log; exit 1
fi
grep -qF "| *tests/one.sh* | *what the first one is for* |" specs/50-verification.md \
    || { echo "FAIL FR-SPEC-195 — a row of the project's own, written in italics, was taken over"; exit 1; }
rm -rf "$OWN"
# srs-end: FR-SPEC-195

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "suite-smoke: what a file of checks covers is written as a row by the operation, and a path the project keeps no check at is refused"
