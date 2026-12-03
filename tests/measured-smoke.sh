#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a measurement into the verification document: the row a starter
# carries to show the shape of one is what the first measurement takes the
# place of, the next goes above it rather than under, the day is the day of
# whoever ran the call unless `--on` names one, the table is found by its
# three columns and not by the words above it — so a document in another
# language is written into — the prose under the table stays prose, and the
# character the table is made of is left to the table.
#
# Eight refusals leave the document byte for byte: a document holding no such
# table, a word that is no identifier, a requirement the specification does
# not hold, a requirement a suite asserts, nothing said of the measurement, a
# sentence breaking across two lines, a day that is no day, and a project that
# keeps no verification document.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-measured
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
HELD=specs/50-verification.md
TODAY=$(date +%F)
# A second requirement, so a measurement of another one is a measurement of
# something the specification holds: the operation resolves what it is given.
./srs-dd/spec new --area CORE --type FR >/dev/null <<'BLOCK'
Example: a second requirement of the lab

```yaml
status: deferred
verification: A
created: 2026-11-18
```

The system **shall** be measured for the sake of the table.
BLOCK
# A third, verified by test: what a suite asserts is not what a row of this
# table establishes, so a measurement of it is refused.
./srs-dd/spec new --area CORE --type FR >/dev/null <<'BLOCK'
Example: a requirement a suite asserts

```yaml
status: deferred
verification: T
created: 2026-12-03
```

The system **shall** be asserted by a suite rather than measured.
BLOCK

writes() {
    if ! ./srs-dd/spec measured "${@:2}" > $WORK/measured.log 2>&1; then
        echo "FAIL FR-SPEC-310 — $1 was refused"; cat $WORK/measured.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused seven calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec measured "${@:3}" > $WORK/measured.log 2>&1; then
        echo "FAIL FR-SPEC-310 — $1 was written rather than refused"; cat $WORK/measured.log; exit 1
    fi
    grep -qF "spec measured: $2" $WORK/measured.log \
        || { echo "FAIL FR-SPEC-310 — $1 was refused in other words than its own"; cat $WORK/measured.log; exit 1; }
}

# verifies: FR-SPEC-310
# The document a project is installed with carries one row to show the shape
# of a row, and that is what the first measurement written takes the place of.
grep -qF '| *ID* | *what was measured, and how* | *YYYY-MM-DD* |' "$HELD" \
    || { echo "FAIL FR-SPEC-310 — the fixture assumes a row the starter no longer carries"; exit 1; }
writes "the first measurement" FR-CORE-010 --says "45 ms wall clock over 500 records" --on 2026-03-03
grep -qF "FR-CORE-010 measured" $WORK/measured.log \
    || { echo "FAIL FR-SPEC-310 — the answer does not name the requirement"; cat $WORK/measured.log; exit 1; }
# The requirement the caller named, not the document the row was written into.
absent "50-verification" $WORK/measured.log
# A literal search: the row showing the shape carries the character a basic
# regular expression reads as a repetition, so `absent` would match nothing.
if grep -qF '| *ID* | *what was measured, and how* | *YYYY-MM-DD* |' "$HELD"; then
    echo "FAIL FR-SPEC-310 — the row showing the shape of a row still stands beside the first measurement"
    cat "$HELD"; exit 1
fi
grep -qF "| FR-CORE-010 | 45 ms wall clock over 500 records | 2026-03-03 |" "$HELD" \
    || { echo "FAIL FR-SPEC-310 — the first measurement is not a row of the table"; cat "$HELD"; exit 1; }

# The next one goes above it: newest first, and the row below is what this
# measurement is a change from. The day is the day of whoever ran the call.
writes "a second measurement" FR-CORE-010 --says "40 ms by the same method"
python3 - "$TODAY" <<'PY'
import sys

today = sys.argv[1]
held = open("specs/50-verification.md", encoding="utf-8").read()
lines = held.split("\n")
newer = f"| FR-CORE-010 | 40 ms by the same method | {today} |"
older = "| FR-CORE-010 | 45 ms wall clock over 500 records | 2026-03-03 |"
for owed in (newer, older):
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-310 - the write did not leave %r:\n%s" % (owed, held))
if lines.index(newer) > lines.index(older):
    sys.exit("FAIL FR-SPEC-310 - the newer measurement went under the older one:\n%s" % held)
if lines.index(newer) != lines.index(older) - 1:
    sys.exit("FAIL FR-SPEC-310 - the row did not go beside the rows of the table:\n%s" % held)
# The prose under the table is prose: a row written after it renders as text.
if "Newest first." not in lines:
    sys.exit("FAIL FR-SPEC-310 - the prose under the table was lost:\n%s" % held)
if lines.index("Newest first.") < lines.index(older):
    sys.exit("FAIL FR-SPEC-310 - a row was written past the prose under the table:\n%s" % held)
PY
# The character the table is made of is left to the table.
writes "a sentence carrying the character the table is made of" \
    FR-CORE-010 --says 'read as a | b, which is one cell' --on 2026-04-04
grep -qF '| FR-CORE-010 | read as a \| b, which is one cell | 2026-04-04 |' "$HELD" \
    || { echo "FAIL FR-SPEC-310 — the sentence was not written as one cell"; cat "$HELD"; exit 1; }
# And that row is still a row of the table: a row counted by the raw
# character is one the next call stops recognising, which it answers by
# saying the document holds no such table at all.
writes "a measurement after a row carrying that character" FR-CORE-020 --says "the one after it" --on 2026-04-05
python3 - <<'PY0'
import sys

held = open("specs/50-verification.md", encoding="utf-8").read()
lines = held.split("\n")
newer = "| FR-CORE-020 | the one after it | 2026-04-05 |"
escaped = "| FR-CORE-010 | read as a \\| b, which is one cell | 2026-04-04 |"
for owed in (newer, escaped):
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-310 - the write did not leave %r:\n%s" % (owed, held))
if lines.index(newer) != lines.index(escaped) - 1:
    sys.exit("FAIL FR-SPEC-310 - the row carrying that character stopped being a row of the table:\n%s" % held)
PY0

# The identifier as the record carries it, whatever the call padded it with:
# the answer names the record and the row is keyed on it.
writes "an identifier the call padded" " FR-CORE-010 " --says "padded on both sides" --on 2026-04-06
grep -qF "FR-CORE-010 measured" $WORK/measured.log \
    || { echo "FAIL FR-SPEC-310 — the answer carries what the call padded the identifier with"
         cat $WORK/measured.log; exit 1; }
grep -qF "| FR-CORE-010 | padded on both sides | 2026-04-06 |" "$HELD" \
    || { echo "FAIL FR-SPEC-310 — the padded identifier was not written as the record carries it"
         cat "$HELD"; exit 1; }

# A document in the project's own words: the table is found by its three
# columns, and the heading above it is nobody's business but the project's.
cat > "$HELD" <<'MD'
# Проверка

## Записанные измерения

| Требование | Измерение | День |
|---|---|---|
| FR-CORE-010 | старое измерение | 2026-01-01 |

Новое сверху.
MD
writes "a table in the project's own words" FR-CORE-020 --says "новое измерение" --on 2026-05-05
grep -qF "| FR-CORE-020 | новое измерение | 2026-05-05 |" "$HELD" \
    || { echo "FAIL FR-SPEC-310 — a table headed in another language was not found"; cat "$HELD"; exit 1; }
grep -qF "| FR-CORE-010 | старое измерение | 2026-01-01 |" "$HELD" \
    || { echo "FAIL FR-SPEC-310 — the row already there was not left as it was"; cat "$HELD"; exit 1; }

# Every refusal leaves the document exactly as it stood.
BEFORE=$(cksum < "$HELD")
refuses "a word that is no identifier" "'the checker' is no identifier" \
    "the checker" --says "something"
# A number nobody wrote: the rule that reads this table says nothing about a
# row it cannot resolve, so an identifier the specification does not hold
# would stand in the table unremarked.
refuses "a requirement the specification does not hold" "no record FR-CORE-404" \
    FR-CORE-404 --says "something"
# verifies: FR-SPEC-320
# A requirement a suite asserts: the method is read off the record the call
# resolves, never off the sentence, and the refusal says where a figure that
# settled a design is recorded instead.
refuses "a requirement a suite asserts" "FR-CORE-030 is verified by test" \
    FR-CORE-030 --says "2 min 13 s at 8 against 7 min 03 s one after another"
grep -qF "srs-dd/spec decide" $WORK/measured.log \
    || { echo "FAIL FR-SPEC-320 — the refusal does not say where the figure is recorded instead"
         cat $WORK/measured.log; exit 1; }
# srs-end: FR-SPEC-320
refuses "nothing said of the measurement" "a measurement with nothing said of it" \
    FR-CORE-010 --says "   "
refuses "a sentence breaking across two lines" "what was measured takes one line" \
    FR-CORE-010 --says "first
second"
refuses "a day that is no day" "--on 'yesterday' is no day" FR-CORE-010 --says "something" --on "yesterday"
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-310 — a refused call wrote into the document"; exit 1; }

# A document holding no such table: the words of a heading are the project's,
# so a table nobody opened is said rather than guessed at.
cat > "$HELD" <<'MD'
# Verification

| Method | Meaning here |
|---|---|
| `A` — analysis | Reasoning, measurement, or modeling |
MD
BEFORE=$(cksum < "$HELD")
refuses "a document holding no such table" "50-verification.md holds no table of recorded measurements" \
    FR-CORE-010 --says "something"
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-310 — the document with no table was written into"; exit 1; }

rm "$HELD"
refuses "a project that keeps no verification document" "this project keeps no 50-verification.md" \
    FR-CORE-010 --says "something"
# srs-end: FR-SPEC-310

cd - >/dev/null
rm -rf "$LAB"
echo "measured-smoke: a measurement is written above the rows already there, and eight calls are refused"
