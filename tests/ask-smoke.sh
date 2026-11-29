#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing an open question: the operation gives it the next free number no
# question of the project carries — counting the ones moved into the archive
# — writes the block itself, takes the place of the line saying there were
# none, and refuses a call that says nothing without touching the document.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-ask
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-200
# The document the installer wrote holds no question and says so in one
# italicised line, which is what the first question written takes the place of.
grep -qF '*None at the moment.*' specs/91-open-issues.md \
    || { echo "FAIL FR-SPEC-200 — the fixture assumes a line the installed document no longer carries"; exit 1; }
./srs-dd/spec ask --about FR-CORE-010 > $WORK/ask.log 2>&1 <<'MD'
Whether the thing should survive the other thing

**Found:** while reading the first requirement.

A question's own prose is not a statement about the document, and the line under this one is the shape of one that is.

*A whole line in italics, which must survive every write after this one.*

**Decision needed.** Decide it, or say it is out of scope.
MD
grep -qF "Q-010 written" $WORK/ask.log \
    || { echo "FAIL FR-SPEC-200 — the first question did not come back as Q-010"; cat $WORK/ask.log; exit 1; }
# The identifier alone: which document it landed in is the tooling's business.
if grep -q "91-open-issues" $WORK/ask.log; then
    echo "FAIL FR-SPEC-200 — the answer hands out the document the question was written into"
    cat $WORK/ask.log; exit 1
fi
if grep -qF '*None at the moment.*' specs/91-open-issues.md; then
    echo "FAIL FR-SPEC-200 — the line saying there were none still stands above the first question"
    cat specs/91-open-issues.md; exit 1
fi
./srs-dd/spec check > $WORK/ask-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-200 — the question written does not pass the checker"; cat $WORK/ask-check.log; exit 1; }
python3 - <<'PY'
import sys

lines = open("specs/91-open-issues.md", encoding="utf-8").read().split("\n")
start = lines.index("## Q-010 — Whether the thing should survive the other thing")
block = lines[start : start + 9]
for owed in ("```yaml", "status: open", "about: [FR-CORE-010]", "settled_by: []", "```"):
    if owed not in block:
        sys.exit("FAIL FR-SPEC-200 - the block the operation wrote lacks %r: %r" % (owed, block))
if not any(line.startswith("created: 20") for line in block):
    sys.exit("FAIL FR-SPEC-200 - the question carries no date: %r" % block)
if "**Decision needed.** Decide it, or say it is out of scope." not in lines[start:]:
    sys.exit("FAIL FR-SPEC-200 - what is being asked did not land under the block")
if "# Open issues" != lines[0]:
    sys.exit("FAIL FR-SPEC-200 - the document lost the heading it was installed with")
PY

# A second question takes the next number, lands under the first, and leaves
# the first alone — including the italicised line in its body, which is prose
# and not the document saying it holds none.
cp specs/91-open-issues.md $WORK/ask-before.md
./srs-dd/spec ask > $WORK/ask.log 2>&1 <<'MD'
Whether the second thing is a thing at all

**Decision needed.** Say so.
MD
grep -qF "Q-020 written" $WORK/ask.log \
    || { echo "FAIL FR-SPEC-200 — the second question did not take the next free number"; cat $WORK/ask.log; exit 1; }
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

text = open("specs/91-open-issues.md", encoding="utf-8").read()
lines = text.split("\n")
if lines.index("## Q-010 — Whether the thing should survive the other thing") > lines.index(
    "## Q-020 — Whether the second thing is a thing at all"
):
    sys.exit("FAIL FR-SPEC-200 - the second question was not written under the first")
if "*A whole line in italics, which must survive every write after this one.*" not in text:
    sys.exit("FAIL FR-SPEC-200 - the second write took an italicised line out of the first question's prose")
before = open(WORK + "/ask-before.md", encoding="utf-8").read()
if not text.startswith(before.rstrip("\n")):
    sys.exit("FAIL FR-SPEC-200 - the second write changed what stood in the document before it")
if "about: []" not in text:
    sys.exit("FAIL FR-SPEC-200 - a question about nothing was not written with an empty list")
PY

# A number is counted over the questions moved out of the way as well: one
# settled and archived keeps its number, and giving it twice would make two
# different questions one in every record that names either.
mkdir -p specs/archive
cat > specs/archive/settled-questions.md <<'MD'
# Questions settled before this document grew

## Q-080 — Whether this was ever a question

```yaml
status: settled
about: []
settled_by: [ADR-0001]
created: 2026-01-01
```

**Decision needed.** It was, and it was answered.
MD
./srs-dd/spec ask > $WORK/ask.log 2>&1 <<'MD'
Whether the number skips what the archive holds

**Decision needed.** It must.
MD
grep -qF "Q-090 written" $WORK/ask.log \
    || { echo "FAIL FR-SPEC-200 — the number was not counted over the archived questions"; cat $WORK/ask.log; exit 1; }

# Nothing is written for a call that says nothing, names nothing readable, or
# asks nothing under its title.
cp specs/91-open-issues.md $WORK/ask-before.md
refused() {
    local why="$1" about="$2" rc=0
    shift 2
    ./srs-dd/spec ask ${about:+--about "$about"} > $WORK/ask.log 2>&1 <<< "$1" || rc=$?
    [ "$rc" != 0 ] || { echo "FAIL FR-SPEC-200 — $why was accepted"; cat $WORK/ask.log; exit 1; }
    grep -qF "spec ask:" $WORK/ask.log \
        || { echo "FAIL FR-SPEC-200 — the refusal of $why does not name the operation"; cat $WORK/ask.log; exit 1; }
    cmp -s specs/91-open-issues.md $WORK/ask-before.md \
        || { echo "FAIL FR-SPEC-200 — $why changed the document"; exit 1; }
}
refused "a call carrying nothing" "" ""
refused "a title with nothing under it" "" "A question nobody stated"
refused "a record neither this specification nor this project holds" "banana" "A question about a fruit
**Decision needed.** No."

./srs-dd/spec check > $WORK/ask-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-200 — the document does not pass the checker after those refusals"; cat $WORK/ask-check.log; exit 1; }
# srs-end: FR-SPEC-200

cd - >/dev/null
rm -rf "$LAB"
echo "ask-smoke: a question is written under the next free number, and a call that says nothing writes nothing"
