#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Appending a measurement to a hypothesis: a hypothesis carrying no evidence
# gets a table with the heading the format declares, a second measurement goes
# under the first and never over it, the rest of the record and the record
# beside it are left as they were, the day is the day of whoever ran it unless
# the call named one, and the register's own checker reads the row without a
# word.
# Eight refusals leave the register byte for byte: a cell left empty, a verdict
# that is neither of the two, a date that is no date, a value and a sample that
# are no numbers, a record this register does not hold, a record that is not a
# hypothesis, a cell carrying the character the table is made of, and a project
# that keeps no register.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-measure
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds yes --arch no --ci none >/dev/null
cd "$LAB" || exit 9
HELD=grounds/10-hypotheses.md
TODAY=$(date +%F)

cat > "$HELD" <<'MD'
# What this project is betting on

### H-010 — Studios lose time to manual roll-up

```yaml
status: assumed
class: III
population: studios of 5 to 50 people already tracking time
refuted_if: proportion < 0.30 at n >= 40
expires: 2027-03-01
owner: @kira
impact: about half the plan
```

At least three studios in ten spend more than an hour a week assembling reports by hand.

**Rationale.** Six of eight discovery calls raised it unprompted.

### H-020 — The one beside it, which no call touches

```yaml
status: untested
class: II
population: studios of 5 to 50 people
refuted_if: proportion < 0.10 at n >= 40
expires: 2027-03-01
owner: @kira
impact: nothing by itself
```

Something else again.
MD
cat >> grounds/03-bets.md <<'MD'

### B-010 — A bet, which is no hypothesis

```yaml
status: active
requirement: FR-CORE-010
all_of: [H-010]
```

The requirement rests on the hypothesis above.
MD

measures() {
    if ! ./srs-dd/spec grounds "${@:2}" > $WORK/measure.log 2>&1; then
        echo "FAIL FR-GND-590 — $1 was refused"; cat $WORK/measure.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused eight calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec grounds "${@:3}" > $WORK/measure.log 2>&1; then
        echo "FAIL FR-GND-590 — $1 was written rather than refused"; cat $WORK/measure.log; exit 1
    fi
    grep -qF "spec grounds: $2" $WORK/measure.log \
        || { echo "FAIL FR-GND-590 — $1 was refused in other words than its own"; cat $WORK/measure.log; exit 1; }
}

# verifies: FR-GND-590
# A hypothesis carrying no evidence: the table is opened with the heading the
# format declares, and the day is the day of whoever ran the call.
absent "verdict" "$HELD"
measures "the first measurement" --measured H-010 --value 0.38 --sample 42 --verdict supported --by @kira
grep -qF "H-010 measured" $WORK/measure.log \
    || { echo "FAIL FR-GND-590 — the answer does not name the hypothesis"; cat $WORK/measure.log; exit 1; }
# The hypothesis the measurement is about, not the file of the register.
absent "10-hypotheses" $WORK/measure.log
grep -qF "| date | value | n | verdict | by |" "$HELD" \
    || { echo "FAIL FR-GND-590 — the table was not opened with the heading the format declares"; cat "$HELD"; exit 1; }
grep -qF "| $TODAY | 0.38 | 42 | supported | @kira |" "$HELD" \
    || { echo "FAIL FR-GND-590 — the row is not the one the call carried"; cat "$HELD"; exit 1; }

# A second measurement goes under the first: the older row is what the newer
# one is a change from, and nothing rewrites it.
measures "the second measurement" --measured H-010 --value 0.19 --sample 210 --verdict refuted \
    --by telemetry --on 2026-08-01
python3 - <<'PY'
import sys

lines = open("grounds/10-hypotheses.md", encoding="utf-8").read().split("\n")
rows = [line for line in lines if line.startswith("| 2") or line.startswith("| 20")]
if len(rows) != 2:
    sys.exit("FAIL FR-GND-590 - the table holds %d rows, not two:\n%s" % (len(rows), "\n".join(lines)))
if "supported" not in rows[0] or "refuted" not in rows[1]:
    sys.exit("FAIL FR-GND-590 - the second measurement did not go under the first:\n%s" % "\n".join(rows))
# Everything else of the record, and the record beside it, as they were.
for owed in ("status: assumed", "refuted_if: proportion < 0.30 at n >= 40",
             "**Rationale.** Six of eight discovery calls raised it unprompted.",
             "### H-020 — The one beside it, which no call touches", "Something else again."):
    if owed not in "\n".join(lines):
        sys.exit("FAIL FR-GND-590 - the write lost %r:\n%s" % (owed, "\n".join(lines)))
PY

# What the write is for: the register's own checker reads the rows without a
# word about their form.
./srs-dd/spec grounds --no-write > $WORK/measure.check 2>&1 || true
absent "cannot be read" $WORK/measure.check
absent "is not one a measurement can reach" $WORK/measure.check
absent "as wide as its heading" $WORK/measure.check

# Every refusal, with the register left byte for byte.
BEFORE=$(cksum < "$HELD")
refuses "a cell left empty" "a measurement carries every cell its table declares, and verdict is empty" \
    --measured H-010 --value 1 --sample 2 --by me
refuses "a verdict that is neither of the two" "the verdict of a measurement is supported or refuted" \
    --measured H-010 --value 1 --sample 2 --verdict maybe --by me
refuses "a date that is no date" "the date of a measurement is YYYY-MM-DD" \
    --measured H-010 --value 1 --sample 2 --verdict supported --by me --on yesterday
refuses "a value that is no number" "value of a measurement is a number" \
    --measured H-010 --value lots --sample 2 --verdict supported --by me
refuses "a sample that is no number" "n of a measurement is a number" \
    --measured H-010 --value 1 --sample many --verdict supported --by me
refuses "a record this register does not hold" "no record H-990 in this register" \
    --measured H-990 --value 1 --sample 2 --verdict supported --by me
refuses "a record that is not a hypothesis" "B-010 is a bet and evidence is a hypothesis's" \
    --measured B-010 --value 1 --sample 2 --verdict supported --by me
refuses "a cell carrying the character the table is made of" \
    "by carries the character the table is made of" \
    --measured H-010 --value 1 --sample 2 --verdict supported --by "a|b"
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-GND-590 — a refused call wrote into the register"; exit 1; }

# A project that keeps no register: there is nothing to measure against, and
# saying so is the whole answer.
mkdir -p bare/specs
cp -R srs-dd bare/
( cd bare || exit 9
  ./srs-dd/spec grounds --measured H-010 --value 1 --sample 2 --verdict supported --by me \
    > $WORK/measure.log 2>&1 && exit 1
  grep -qF "spec grounds: this project keeps no grounds register" $WORK/measure.log || exit 1
) || { echo "FAIL FR-GND-590 — a project with no register was not refused with the reason"; cat $WORK/measure.log; exit 1; }
rm -rf bare
# srs-end: FR-GND-590

cd - >/dev/null
rm -rf "$LAB"
echo "grounds-measure-smoke: a measurement is appended under the table the format declares, and eight calls are refused"
