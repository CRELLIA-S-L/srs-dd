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
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-suite
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# The document the installer wrote carries no table of checks, so the fixture
# puts one there with one file already described, and a paragraph under it:
# a row appended at the end of the file rather than at the end of the table
# would land after that paragraph and pass an assertion that only counts rows.
mkdir -p tests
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

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "suite-smoke: what a file of checks covers is written as a row by the operation, and a path the project keeps no check at is refused"
