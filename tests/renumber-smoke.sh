#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Giving a record another number: it moves whole into the file the new number
# belongs in and out of where it stood, a published identifier is refused, a
# number another record carries is refused, and a number whose file the
# project keeps none of is refused rather than opened.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-renumber
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
git init -q .
git add -A
git -c user.email=ci@example.com -c user.name=CI commit -qm published >/dev/null

# verifies: FR-SPEC-250
./srs-dd/spec new --area CORE --type FR >/dev/null 2>&1 <<'MD'
The one numbered wrong

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** move to another number.

**Rationale.** It belonged beside the first, with a fenced block of its own:

```text
### FR-CORE-777 — a heading inside an example, which is no record
```
MD
./srs-dd/spec ask >/dev/null 2>&1 <<'MD'
The question numbered wrong

**Decision needed:** renumber it.
MD
cp specs/10-fr-core.md $WORK/renumber-before.md
./srs-dd/spec renumber FR-CORE-020 --to 015 > $WORK/renumber.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — a record no commit carries was not renumbered"; cat $WORK/renumber.log; exit 1; }
grep -qF "FR-CORE-020 renumbered to FR-CORE-015" $WORK/renumber.log \
    || { echo "FAIL FR-SPEC-250 — the answer does not name both identifiers"; cat $WORK/renumber.log; exit 1; }
if grep -q "10-fr-core" $WORK/renumber.log; then
    echo "FAIL FR-SPEC-250 — the answer hands out the file the record stands in"; cat $WORK/renumber.log; exit 1
fi
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

text = open("specs/10-fr-core.md", encoding="utf-8").read()
lines = text.split("\n")
if "### FR-CORE-020" in text:
    sys.exit("FAIL FR-SPEC-250 - the record is still under the old number:\n%s" % text)
if "### FR-CORE-015 — The one numbered wrong" not in lines:
    sys.exit("FAIL FR-SPEC-250 - the record is not under the new number:\n%s" % text)
# Whole: the block, the prose and the fenced block inside the prose, which is
# where a walk that reads a heading inside an example loses the rest.
for owed in ("The system **shall** move to another number.",
             "**Rationale.** It belonged beside the first, with a fenced block of its own:",
             "### FR-CORE-777 — a heading inside an example, which is no record",
             "status: deferred", "created: 2026-11-16"):
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-250 - the record did not move whole, %r is missing:\n%s" % (owed, text))
if "\n\n\n" in text:
    sys.exit("FAIL FR-SPEC-250 - the file carries a gap where the record stood")
# The record it was written after keeps every line it had.
before = open(WORK + "/renumber-before.md", encoding="utf-8").read().split("\n")
first = before.index("### FR-CORE-010 — Example: greet the user on first launch")
ends = next(index for index in range(first + 1, len(before)) if before[index].startswith("### "))
for line in before[first:ends]:
    if line not in lines:
        sys.exit("FAIL FR-SPEC-250 - the record above it lost %r" % line)
PY
./srs-dd/spec check > $WORK/renumber-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — the specification does not pass after the renumbering"; cat $WORK/renumber-check.log; exit 1; }
./srs-dd/spec show FR-CORE-015 --fields title > $WORK/renumber.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — the renumbered record is not read by its new identifier"; cat $WORK/renumber.log; exit 1; }

# A question is renumbered inside the one document it lives in.
./srs-dd/spec renumber Q-010 --to 050 > $WORK/renumber.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — a question was not renumbered"; cat $WORK/renumber.log; exit 1; }
grep -q "^## Q-050 — The question numbered wrong" specs/91-open-issues.md \
    || { echo "FAIL FR-SPEC-250 — the question is not under its new number"; cat specs/91-open-issues.md; exit 1; }
if grep -q "^## Q-010" specs/91-open-issues.md; then
    echo "FAIL FR-SPEC-250 — the question is still under the old number"; exit 1
fi
./srs-dd/spec check > $WORK/renumber-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — the questions do not pass after the renumbering"; cat $WORK/renumber-check.log; exit 1; }

# Nothing is written for a published identifier, a number another record
# carries, a number that is no number, a record nobody holds, or a number
# whose file the project keeps none of.
cp specs/10-fr-core.md $WORK/renumber-before.md
refused() {
    local why="$1" id="$2" number="$3" says="$4" rc=0
    ./srs-dd/spec renumber "$id" --to "$number" > $WORK/renumber.log 2>&1 || rc=$?
    [ "$rc" != 0 ] || { echo "FAIL FR-SPEC-250 — $why was accepted"; cat $WORK/renumber.log; exit 1; }
    grep -qF "spec renumber:" $WORK/renumber.log \
        || { echo "FAIL FR-SPEC-250 — the refusal of $why does not name the operation"; cat $WORK/renumber.log; exit 1; }
    grep -qF "$says" $WORK/renumber.log \
        || { echo "FAIL FR-SPEC-250 — the refusal of $why does not say why"; cat $WORK/renumber.log; exit 1; }
    cmp -s specs/10-fr-core.md $WORK/renumber-before.md \
        || { echo "FAIL FR-SPEC-250 — $why changed the file"; exit 1; }
}
refused "a published identifier" FR-CORE-010 025 "is in the history of this project"
refused "a number another record carries" FR-CORE-015 010 "is taken, and an identifier is never reused"
refused "a number that is no number" FR-CORE-015 banana "is no number of a record"
refused "a record nobody holds" FR-NOPE-999 025 "no record FR-NOPE-999"
refused "a number whose file the project keeps none of" FR-CORE-015 1500 "belongs in no file this project keeps"

# A decision is addressable by its identifier since the engine writes one,
# and its number is the log's: it carries neither type nor area, so there is no
# file to move it into and the call is refused with the record left where it is.
printf '%s' 'A decision nobody has seen

It stands on nothing.

## Context

The lab wrote it.

## Decision

This.
' | ./srs-dd/spec decide --status accepted > $WORK/renumber-decide.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — the fixture could not write a decision"; cat $WORK/renumber-decide.log; exit 1; }
adr=$(sed -n 's/^\(ADR-[0-9]*\) written$/\1/p' $WORK/renumber-decide.log)
[ -n "$adr" ] || { echo "FAIL FR-SPEC-250 — the fixture's decision has no identifier"; cat $WORK/renumber-decide.log; exit 1; }
refused "a decision" "$adr" 025 "is a decision"
grep -q "^# $adr — " specs/adr/"$adr"-*.md \
    || { echo "FAIL FR-SPEC-250 — the refused renumbering changed the decision's heading"; exit 1; }

# A project outside git has published nothing, so a record there is renumbered.
rm -rf .git
./srs-dd/spec renumber FR-CORE-010 --to 005 > $WORK/renumber.log 2>&1 \
    || { echo "FAIL FR-SPEC-250 — a project outside git could not renumber a record"; cat $WORK/renumber.log; exit 1; }
# srs-end: FR-SPEC-250

cd - >/dev/null
rm -rf "$LAB"
echo "renumber-smoke: a record the history does not hold moves to another number, and a published one does not"
