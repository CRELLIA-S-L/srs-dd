#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Taking the recorded measurements of a requirement a suite asserts out of the
# verification document: every row of that one requirement goes, the rows of
# every other requirement stay byte for byte, the prose under the table stays
# prose, the table is found by its three columns rather than by the words
# above it, and the answer names the requirement rather than the document.
#
# Seven refusals leave the document byte for byte: a requirement that does not
# say it is verified by test — one verified by demonstration, inspection or
# analysis, whose rows are its evidence, and one declaring no method at all,
# which is a record the checker errors on; a requirement a suite asserts that
# the table holds no row for; a word that is no identifier; a requirement the
# specification does not hold; a document holding no such table; and a project
# that keeps no verification document.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-unmeasured
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
HELD=specs/50-verification.md
# The starter's own requirement is verified by demonstration, so its rows are
# evidence. A second one, verified by test, is what this operation is for.
./srs-dd/spec new --area CORE --type FR >/dev/null <<'BLOCK'
Example: a requirement a suite asserts

```yaml
status: deferred
verification: T
created: 2026-12-03
```

The system **shall** be asserted by a suite rather than measured.
BLOCK

clears() {
    if ! ./srs-dd/spec unmeasured "${@:2}" > $WORK/unmeasured.log 2>&1; then
        echo "FAIL FR-SPEC-330 — $1 was refused"; cat $WORK/unmeasured.log; exit 1
    fi
}
# Each refusal says which kind it is: a run that refused every call for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec unmeasured "${@:3}" > $WORK/unmeasured.log 2>&1; then
        echo "FAIL FR-SPEC-330 — $1 was cleared rather than refused"; cat $WORK/unmeasured.log; exit 1
    fi
    grep -qF "spec unmeasured: $2" $WORK/unmeasured.log \
        || { echo "FAIL FR-SPEC-330 — $1 was refused in other words than its own"; cat $WORK/unmeasured.log; exit 1; }
}

# verifies: FR-SPEC-330, FR-SPEC-310
# The write is verified here too, for the one state only this operation can
# produce: a table it emptied, which the write has to find as a table still.
# A table written as a document that has been kept for a while holds it: the
# rows of a requirement a suite asserts, written before anything refused
# them, among the rows of one whose method makes them evidence. Three rows of
# the one and two of the other, so that taking a set out is seen as a set.
cat > "$HELD" <<'MD'
# Verification

## Recorded measurements

| Requirement | Measurement | Date |
|---|---|---|
| FR-CORE-020 | 2 min 19.56 s against 7 min 25.28 s, so the gain is 3.2x | 2026-11-27 |
| FR-CORE-010 | 90 ms wall clock at 500 records | 2026-10-06 |
| FR-CORE-020 | 2 min 11.66 s at the width the machine reads | 2026-11-27 |
| FR-CORE-020 | 2 min 13 s at 8, and 2 min 07 s at 12, so the width plateaus near 8 | 2026-11-27 |
| FR-CORE-010 | 45 ms by the same method | 2026-08-06 |

Newest first, as in the baseline log.
MD
clears "the rows of a requirement a suite asserts" FR-CORE-020
grep -qF "FR-CORE-020" $WORK/unmeasured.log \
    || { echo "FAIL FR-SPEC-330 — the answer does not name the requirement"; cat $WORK/unmeasured.log; exit 1; }
# The requirement the caller named, not the document the rows were taken out of.
absent "50-verification" $WORK/unmeasured.log
python3 - <<'PY'
import sys

held = open("specs/50-verification.md", encoding="utf-8").read()
lines = held.split("\n")
gone = [line for line in lines if line.startswith("| FR-CORE-020 |")]
if gone:
    sys.exit("FAIL FR-SPEC-330 - a row of the requirement a suite asserts is still there:\n%s" % held)
kept = ["| FR-CORE-010 | 90 ms wall clock at 500 records | 2026-10-06 |",
        "| FR-CORE-010 | 45 ms by the same method | 2026-08-06 |"]
for owed in kept:
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-330 - a row that is evidence was taken out too: %r is gone:\n%s" % (owed, held))
if lines.index(kept[0]) > lines.index(kept[1]):
    sys.exit("FAIL FR-SPEC-330 - the rows that stayed were reordered:\n%s" % held)
# The head of the table and the prose under it are not rows.
for owed in ("| Requirement | Measurement | Date |", "Newest first, as in the baseline log."):
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-330 - the write took %r with it:\n%s" % (owed, held))
PY

# A table left with no rows is still the table: taking the last row out is
# not the same as taking the table out, and the operation that writes a row
# writes into it afterwards. This is the one state only this operation can
# produce, and nothing else would have reached it.
cp "$HELD" $WORK/unmeasured-held.md
cat > "$HELD" <<'MD'
# Verification

## Recorded measurements

| Requirement | Measurement | Date |
|---|---|---|
| FR-CORE-020 | the only row the table holds | 2026-11-27 |

Newest first, as in the baseline log.
MD
./srs-dd/spec unmeasured FR-CORE-020 > $WORK/unmeasured.log 2>&1 \
    || { echo "FAIL FR-SPEC-330 — the only row could not be taken out"
         cat $WORK/unmeasured.log; exit 1; }
# And this operation describes the document it emptied as it is: the table is
# there and holds no row for that requirement.
refuses "the emptied table asked again" "the recorded measurements hold no row for FR-CORE-020" FR-CORE-020
if ./srs-dd/spec measured FR-CORE-010 --says "written after the table was emptied" --on 2026-07-07 \
       > $WORK/unmeasured.log 2>&1; then
    grep -qF "| FR-CORE-010 | written after the table was emptied | 2026-07-07 |" "$HELD" \
        || { echo "FAIL FR-SPEC-330 — the write answered and left no row in the emptied table"
             cat "$HELD"; exit 1; }
else
    echo "FAIL FR-SPEC-330 — a table this operation emptied is no longer written into"
    cat $WORK/unmeasured.log; exit 1
fi
cp $WORK/unmeasured-held.md "$HELD"

# A second call over the same requirement has no row to take: the table is
# the state, so nothing is written and the refusal says the table holds none.
BEFORE=$(cksum < "$HELD")
refuses "a requirement the table holds no measurement of" "the recorded measurements hold no row for FR-CORE-020" \
    FR-CORE-020
# A requirement whose method makes its rows evidence: the older row is what
# the newer one is a change from, and this operation will not touch it.
refuses "a requirement verified otherwise" "FR-CORE-010 does not say it is verified by test" \
    FR-CORE-010
# A record carrying no method at all is one the checker errors on, and the
# refusal says what the record does not say rather than naming a method it
# never declared.
cp specs/10-fr-core.md $WORK/unmeasured-core.md
grep -v '^verification: D$' $WORK/unmeasured-core.md > specs/10-fr-core.md
refuses "a record declaring no method" "FR-CORE-010 does not say it is verified by test" FR-CORE-010
if grep -qF "verified by demonstration, inspection or analysis" $WORK/unmeasured.log; then
    echo "FAIL FR-SPEC-330 — the refusal names a method the record does not declare"
    cat $WORK/unmeasured.log; exit 1
fi
cp $WORK/unmeasured-core.md specs/10-fr-core.md
refuses "a word that is no identifier" "'the checker' is no identifier" "the checker"
refuses "a requirement the specification does not hold" "no record FR-CORE-404" FR-CORE-404
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-330 — a refused call wrote into the document"; exit 1; }

# A document in the project's own words: the table is found by its three
# columns, and the heading above it is nobody's business but the project's.
cat > "$HELD" <<'MD'
# Проверка

## Записанные измерения

| Требование | Измерение | День |
|---|---|---|
| FR-CORE-020 | измерение, которое утверждает набор проверок | 2026-05-05 |
| FR-CORE-010 | старое измерение | 2026-01-01 |

Новое сверху.
MD
clears "a table in the project's own words" FR-CORE-020
grep -qF "| FR-CORE-010 | старое измерение | 2026-01-01 |" "$HELD" \
    || { echo "FAIL FR-SPEC-330 — the row already there was not left as it was"; cat "$HELD"; exit 1; }
if grep -qF "измерение, которое утверждает набор проверок" "$HELD"; then
    echo "FAIL FR-SPEC-330 — a table headed in another language was not found"; cat "$HELD"; exit 1
fi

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
    FR-CORE-020
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-330 — the document with no table was written into"; exit 1; }

rm "$HELD"
refuses "a project that keeps no verification document" "this project keeps no 50-verification.md" FR-CORE-020
# srs-end: FR-SPEC-330, FR-SPEC-310

cd - >/dev/null
rm -rf "$LAB"
echo "unmeasured-smoke: every row of one requirement is taken out, the rest stay, and eight calls over seven kinds of refusal leave the document as it stood"
