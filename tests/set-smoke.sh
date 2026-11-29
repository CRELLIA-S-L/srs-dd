#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing one field of one record, addressed by its identifier: the value lands
# where the format keeps that field, and nothing else in the file moves.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-set
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --area CORE --grounds no --arch no --ci none >/dev/null
cat >> "$LAB/specs/10-fr-core.md" <<'MD'

### FR-CORE-020 — The one being written

```yaml
status: deferred
verification: T
created: 2026-01-05
code: []
tests: []
```

The system **shall** be the one this suite writes into.

**Rationale.** Its neighbour below must not move.

### FR-CORE-030 — The neighbour that must not move

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** be left exactly as it was.

**Rationale.** A write addressed by identifier reaches one block.
MD
# A real file for the `code` field to point at: the checker refuses a path
# that is not there, and this suite is about the write and not about that.
mkdir -p "$LAB/src"
printf 'pass\n' > "$LAB/src/app.py"
cd "$LAB" || exit 9

# verifies: FR-SPEC-080
# The neighbour's block, byte for byte, before anything is written.
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > $WORK/set-neighbour-before.txt

./srs-dd/spec set FR-CORE-020 status=implemented > $WORK/set.log
grep -qE "^status: implemented" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the status was not written"; cat $WORK/set.log; exit 1; }

# Replaced where it stood, not appended beside itself: a writer that only
# appends leaves the key twice, which the checker catches a step later and
# this catches here.
[ "$(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md | grep -c '^status:')" = 1 ] \
    || { echo "FAIL FR-SPEC-080 — the field stands twice in the block"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# A field that was there with an empty value, and one scalar left alone.
./srs-dd/spec set FR-CORE-020 code=src/app.py >> $WORK/set.log
grep -qE "^code: \[?src/app\.py\]?" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the list field was not written"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }
grep -qE "^verification: T" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — another field of the same block was lost"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# A list field written in the block's own spelling, brackets and all, lands as
# one list: wrapping a bracketed value again wrote `[[FR-CORE-030]]`, which the
# checker reads as a link to a requirement nobody has.
./srs-dd/spec set FR-CORE-020 conflicts_with=[FR-CORE-030] >> $WORK/set.log
grep -qE "^conflicts_with: \[FR-CORE-030\]$" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the bracketed spelling of a list was wrapped again"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# The prose of the record it wrote into is untouched.
grep -q "be the one this suite writes into" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the statement was lost"; exit 1; }

# And the neighbour, byte for byte.
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > $WORK/set-neighbour-after.txt
cmp -s $WORK/set-neighbour-before.txt $WORK/set-neighbour-after.txt \
    || { echo "FAIL FR-SPEC-080 — the neighbouring requirement moved"; diff $WORK/set-neighbour-before.txt $WORK/set-neighbour-after.txt; exit 1; }

# The specification still parses: a write that leaves a file the checker
# refuses has written nothing worth having.
./srs-dd/spec check >$WORK/set-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the checker refuses the file after the write"; cat $WORK/set-check.log; exit 1; }
# srs-end: FR-SPEC-080
# verifies: FR-SPEC-130
# The write validated the field's name and never its value, so a status of its
# own invention landed in the file and the next check was the first to say so.
# Each case asserts the file did not move: a refusal that wrote something is no
# refusal, and the one before this rule wrote and said nothing.
cp specs/10-fr-core.md $WORK/set-before-refusal.txt
refused() {
    local name=$1 assignment=$2 says=$3 rc=0
    ./srs-dd/spec set FR-CORE-020 "$assignment" > $WORK/set-refused.log 2>&1 || rc=$?
    [ "$rc" != 0 ] \
        || { echo "FAIL FR-SPEC-130 — $name was written"; cat $WORK/set-refused.log; exit 1; }
    grep -qF "$says" $WORK/set-refused.log \
        || { echo "FAIL FR-SPEC-130 — the refusal of $name does not say what the format defines there"; cat $WORK/set-refused.log; exit 1; }
    cmp -s $WORK/set-before-refusal.txt specs/10-fr-core.md \
        || { echo "FAIL FR-SPEC-130 — the refused write of $name changed the file"; diff $WORK/set-before-refusal.txt specs/10-fr-core.md; exit 1; }
}
refused "a status of its own invention" status=banana "is not one of"
refused "a verification method of its own invention" verification=Q "is not one of"
refused "a date that is no date" created=not-a-date "is not of the form YYYY-MM-DD"
refused "an identifier whose area the project does not declare" depends_on=FR-NOPE-999 "no identifier of this project"
refused "a rule name no rule answers to" exempt=no-such-rule "unknown rule"
# An empty value is refused where the format says what the field holds, and the
# empty status that printed as a question mark is gone with it.
refused "an empty status" status= "is not one of"
refused "an empty successor" superseded_by= "no identifier of this project"
# The address is answered before the value: a call naming a record nobody has is
# told that, not told what the format allows in a field of it.
rc=0
./srs-dd/spec set FR-NOPE-999 status=banana > $WORK/set-address.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a write to a record nobody has was accepted"; exit 1; }
grep -qF "no record FR-NOPE-999" $WORK/set-address.log \
    || { echo "FAIL FR-SPEC-130 — the refusal talks about the field instead of the address"; cat $WORK/set-address.log; exit 1; }

# verifies: FR-SPEC-080
# The second kind of record this specification holds, written by this
# operation and no other: a question is settled by two field writes, the
# fields of one kind are refused on the other, and the document keeps every
# line the write was not addressed to.
cat >> specs/91-open-issues.md <<'MD'

## Q-010 — Whether the thing is the right thing

```yaml
status: open
about: []
settled_by: []
created: 2026-11-16
```

**Decision needed.** Decide it.

## Q-020 — The question that must not move

```yaml
status: open
about: []
settled_by: []
created: 2026-11-16
```

**Decision needed.** Leave it alone.
MD
cp specs/91-open-issues.md $WORK/set-questions-before.md
./srs-dd/spec set Q-010 status=settled > $WORK/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a field of a question was not written"; cat $WORK/set-q.log; exit 1; }
grep -qF "Q-010 — status set" $WORK/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the answer does not name the question and the field"; cat $WORK/set-q.log; exit 1; }
./srs-dd/spec set Q-010 settled_by=ADR-0001 > $WORK/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the field that says what settled it was not written"; cat $WORK/set-q.log; exit 1; }
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

lines = open("specs/91-open-issues.md", encoding="utf-8").read().split("\n")
start = lines.index("## Q-010 — Whether the thing is the right thing")
block = lines[start : start + 9]
if "status: settled" not in block:
    sys.exit("FAIL FR-SPEC-080 - the status did not land: %r" % block)
if "settled_by: [ADR-0001]" not in block:
    sys.exit("FAIL FR-SPEC-080 - a list field of a question was not written as a list: %r" % block)
before = open(WORK + "/set-questions-before.md", encoding="utf-8").read().split("\n")
moved = [l for l in before if l not in lines and not l.startswith(("status:", "settled_by:"))]
if moved:
    sys.exit("FAIL FR-SPEC-080 - the write moved a line it was not addressed to: %r" % moved[:2])
PY2
# The fields of one kind are not the fields of the other, and the refusal says which kind it was asked about.
rc=0
./srs-dd/spec set Q-010 verification=T > $WORK/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a requirement's field was written into a question"; exit 1; }
grep -qF "no field verification of a question" $WORK/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not say which kind it was asked about"; cat $WORK/set-q.log; exit 1; }
rc=0
./srs-dd/spec set FR-CORE-020 about=FR-CORE-030 > $WORK/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a question's field was written into a requirement"; exit 1; }
grep -qF "no field about of a requirement" $WORK/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not say which kind it was asked about"; cat $WORK/set-q.log; exit 1; }
rc=0
./srs-dd/spec set Q-990 status=open > $WORK/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a write to a question nobody has was accepted"; exit 1; }
grep -qF "no record Q-990" $WORK/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not name the record nobody has"; cat $WORK/set-q.log; exit 1; }
./srs-dd/spec check > $WORK/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the specification does not pass after the question was settled"; cat $WORK/set-q.log; exit 1; }
# srs-end: FR-SPEC-080

# And stays a value where the format holds a list: the key's absence is a
# different fact from its having nothing in it, which is why clearing works.
./srs-dd/spec set FR-CORE-020 conflicts_with= > $WORK/set-clear.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the empty list was refused along with the empty scalars"; cat $WORK/set-clear.log; exit 1; }
grep -qE "^conflicts_with: \[\]" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-130 — the empty list did not land"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }
./srs-dd/spec check >$WORK/set-check2.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification no longer parses after those refusals"; cat $WORK/set-check2.log; exit 1; }
# srs-end: FR-SPEC-130
# verifies: INV-SPEC-190
# The answer names the record and not the file it wrote into, which it used to
# name from the root of whatever machine ran it.
./srs-dd/spec set FR-CORE-020 verification=D > $WORK/set-answer.log
grep -qF "FR-CORE-020" $WORK/set-answer.log \
    || { echo "FAIL INV-SPEC-190 — the answer does not name the record"; cat $WORK/set-answer.log; exit 1; }
if grep -q "\.md" $WORK/set-answer.log; then
    echo "FAIL INV-SPEC-190 — the answer hands out the file the record is written in"
    cat $WORK/set-answer.log; exit 1
fi
# srs-end: INV-SPEC-190

# verifies: FR-SPEC-080
# The one field a record carries outside its block. A heading names the record,
# and what every reading prints as its title is written by identifier like any
# other field: the hashes, the spacing, the identifier and the record's own dash
# stay, and the file keeps every other line.
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-040 - The one whose heading is written off a plain dash

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** keep the dash its own heading was written with.

**Rationale.** A write that normalises the separator rewrites a project's own spelling.
MD
cp specs/10-fr-core.md $WORK/set-title-before.md
./srs-dd/spec set FR-CORE-020 title="The one this suite renamed" > $WORK/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title was not written"; cat $WORK/set-title.log; exit 1; }
grep -qF '### FR-CORE-020 — The one this suite renamed' specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the heading does not carry the title that was written"; grep -n '^### FR-CORE-020' specs/10-fr-core.md; exit 1; }
grep -qF "FR-CORE-020 — title set" $WORK/set-title.log \
    || { echo "FAIL FR-SPEC-080 — the answer does not name the record and the field"; cat $WORK/set-title.log; exit 1; }
# What a citation pastes is read off the heading, so the reading answers with it.
./srs-dd/spec cite FR-CORE-020 | grep -qF 'FR-CORE-020 — The one this suite renamed (' \
    || { echo "FAIL FR-SPEC-080 — the citation does not carry the written title"; ./srs-dd/spec cite FR-CORE-020; exit 1; }
# Written where the record is named and nowhere else: a key inside the block is
# what the checker reports as unknown, and this write does not create one.
if sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md | grep -q '^title:'; then
    echo "FAIL FR-SPEC-080 — the write put a title key inside the metadata block"
    sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1
fi
changed=$(diff $WORK/set-title-before.md specs/10-fr-core.md | grep -c '^[<>]' || true)
[ "$changed" = 2 ] \
    || { echo "FAIL FR-SPEC-080 — the write moved $changed lines where it owed one"; diff $WORK/set-title-before.md specs/10-fr-core.md || true; exit 1; }
# The record's own separator, not the one this tool would have chosen.
./srs-dd/spec set FR-CORE-040 title="The one written off a plain dash" > $WORK/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title of a record written off a plain dash was refused"; cat $WORK/set-title.log; exit 1; }
grep -qF '### FR-CORE-040 - The one written off a plain dash' specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the write normalised the dash the heading was written with"; grep -n '^### FR-CORE-040' specs/10-fr-core.md; exit 1; }
# Both kinds this operation addresses, since a question is named by its heading too.
./srs-dd/spec set Q-010 title="Whether the thing is still the right thing" > $WORK/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title of a question was not written"; cat $WORK/set-title.log; exit 1; }
grep -qF '## Q-010 — Whether the thing is still the right thing' specs/91-open-issues.md \
    || { echo "FAIL FR-SPEC-080 — the question's heading does not carry the title that was written"; grep -n '^## Q-010' specs/91-open-issues.md; exit 1; }
# srs-end: FR-SPEC-080
# verifies: FR-SPEC-130
# A title the format cannot hold is refused before the file is opened: a record
# with no name, and a name carrying a line break, which would end the record.
cksum_before=$(cksum < specs/10-fr-core.md)
rc=0
./srs-dd/spec set FR-CORE-020 title= > $WORK/set-title.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a record was left with no name"; exit 1; }
grep -qF "title" $WORK/set-title.log \
    || { echo "FAIL FR-SPEC-130 — the refusal does not name the field"; cat $WORK/set-title.log; exit 1; }
rc=0
./srs-dd/spec set FR-CORE-020 "title=One line
and another" > $WORK/set-title.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a title carrying a line break was written"; exit 1; }
[ "$(cksum < specs/10-fr-core.md)" = "$cksum_before" ] \
    || { echo "FAIL FR-SPEC-130 — a refused title changed the file"; exit 1; }
./srs-dd/spec check > $WORK/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification does not pass after the titles were written"; cat $WORK/set-title.log; exit 1; }
# srs-end: FR-SPEC-130

# verifies: FR-SPEC-080
# A decision is the third kind of record this specification holds, and its
# fields stand on lines of markdown rather than in a block: a labelled bullet
# under the heading, or a front matter before it. The same operation writes
# them, by the same address.
printf 'The first decision of the lab\n\n## Context and problem statement\n\nSomething had to be chosen.\n\n## Decision outcome\n\nThis one.\n' \
    | ./srs-dd/spec decide --status proposed --about FR-CORE-020 > $WORK/set-decide.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the lab has no decision to write into"; cat $WORK/set-decide.log; exit 1; }
adr=$(grep -o 'ADR-[0-9]\{4\}' $WORK/set-decide.log | head -1)
[ -n "$adr" ] || { echo "FAIL FR-SPEC-080 — the operation that records a decision named none"; cat $WORK/set-decide.log; exit 1; }
file=$(grep -rl "^# $adr — " specs/adr)
lines_before=$(wc -l < "$file")
./srs-dd/spec set "$adr" "status=superseded by ADR-9999" > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a decision's status was not written"; cat $WORK/set-adr.log; exit 1; }
grep -q '^- \*\*Status:\*\* superseded by ADR-9999$' "$file" \
    || { echo "FAIL FR-SPEC-080 — the status bullet does not carry what was written"; grep -n 'Status' "$file"; exit 1; }
[ "$(wc -l < "$file")" = "$lines_before" ] \
    || { echo "FAIL FR-SPEC-080 — the write changed how many lines the decision stands in"; exit 1; }
./srs-dd/spec decisions | grep -qF "$adr — The first decision of the lab (superseded by ADR-9999)" \
    || { echo "FAIL FR-SPEC-080 — the reading does not print the status that was written"; ./srs-dd/spec decisions; exit 1; }

# The heading carries a decision's name as it carries a requirement's.
./srs-dd/spec set "$adr" "title=The first decision, renamed" > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a decision's title was not written"; cat $WORK/set-adr.log; exit 1; }
grep -q "^# $adr — The first decision, renamed$" "$file" \
    || { echo "FAIL FR-SPEC-080 — the decision's heading does not carry the title that was written"; exit 1; }

# A front matter is the other place the format keeps these fields, and a file
# carrying one is written there rather than given a bullet it never had.
cat > specs/adr/ADR-9001-a-decision-carrying-a-front-matter.md <<'MD'
---
status: proposed
related_requirements: FR-CORE-020
---

# ADR-9001 — A decision carrying a front matter

## Decision outcome

Its status lives in the front matter and nowhere else.
MD
./srs-dd/spec set ADR-9001 status=accepted > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a status in a front matter was not written"; cat $WORK/set-adr.log; exit 1; }
grep -q '^status: accepted$' specs/adr/ADR-9001-a-decision-carrying-a-front-matter.md \
    || { echo "FAIL FR-SPEC-080 — the front matter does not carry what was written"; exit 1; }
bullets=$(grep -c 'Status' specs/adr/ADR-9001-a-decision-carrying-a-front-matter.md || true)
[ "$bullets" = "0" ] \
    || { echo "FAIL FR-SPEC-080 — a bullet was added to a file that keeps the field in its front matter"; exit 1; }

# A head stating no status at all is given the line, where the format keeps it.
cat > specs/adr/ADR-9002-a-decision-stating-no-status.md <<'MD'
# ADR-9002 — A decision stating no status

## Decision outcome

Nothing here says what became of it.
MD
./srs-dd/spec set ADR-9002 status=accepted > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a status was not written into a head that carried none"; cat $WORK/set-adr.log; exit 1; }
grep -q '^- \*\*Status:\*\* accepted$' specs/adr/ADR-9002-a-decision-stating-no-status.md \
    || { echo "FAIL FR-SPEC-080 — the status line was not added"; cat specs/adr/ADR-9002-a-decision-stating-no-status.md; exit 1; }
./srs-dd/spec decisions | grep -qF 'ADR-9002 — A decision stating no status (accepted)' \
    || { echo "FAIL FR-SPEC-080 — the reading does not print the status that was added"; ./srs-dd/spec decisions; exit 1; }

# The requirements a decision names are a list field of it, comma-separated by
# the call and written the way the format spells the line.
./srs-dd/spec set ADR-9002 related_requirements=FR-CORE-020,FR-CORE-030 > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the requirements a decision names were not written"; cat $WORK/set-adr.log; exit 1; }
grep -q '^- \*\*Related requirements:\*\* FR-CORE-020, FR-CORE-030$' specs/adr/ADR-9002-a-decision-stating-no-status.md \
    || { echo "FAIL FR-SPEC-080 — the line does not carry the requirements that were written"; exit 1; }
# And among the lines the head already carried, not above them: a blank line
# ends a list of markdown, so a head opened a second time would be read as two.
grep -A1 '^- \*\*Status:\*\* accepted$' specs/adr/ADR-9002-a-decision-stating-no-status.md \
    | grep -q '^- \*\*Related requirements:\*\*' \
    || { echo "FAIL FR-SPEC-080 — the added line does not stand with the ones the head carried"; cat specs/adr/ADR-9002-a-decision-stating-no-status.md; exit 1; }
# A section of the prose may label a bullet of its own, and the head ends
# before it: the line goes among the head's lines and not into the section.
cat > specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md <<'MD'
# ADR-9003 — A decision whose prose labels a bullet

- **Status:** proposed

## Context and problem statement

The forces at play:

- **Speed:** it has to be quick.

## Decision outcome

This one.
MD
./srs-dd/spec set ADR-9003 related_requirements=FR-CORE-020 > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the requirements were not written into a decision whose prose labels a bullet"; cat $WORK/set-adr.log; exit 1; }
grep -A1 '^- \*\*Status:\*\* proposed$' specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md \
    | grep -q '^- \*\*Related requirements:\*\* FR-CORE-020$' \
    || { echo "FAIL FR-SPEC-080 — the line did not go into the head"; cat specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md; exit 1; }
grep -A1 '^- \*\*Speed:\*\* it has to be quick.$' specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md \
    | grep -q 'Related requirements' \
    && { echo "FAIL FR-SPEC-080 — the line went into a section of the prose"; cat specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md; exit 1; }
./srs-dd/spec decisions | grep -qF 'ADR-9003 — A decision whose prose labels a bullet (proposed)' \
    || { echo "FAIL FR-SPEC-080 — the reading no longer reads the head it was written into"; ./srs-dd/spec decisions; exit 1; }
rm -f specs/adr/ADR-9003-a-decision-whose-prose-labels-a-bullet.md
# srs-end: FR-SPEC-080

# verifies: INV-SPEC-190
# The record and the field, not the file: a decision is one file, and naming it
# would be naming a path nobody addressed the write by.
./srs-dd/spec set ADR-9002 status=accepted > $WORK/set-adr.log 2>&1
grep -qx "ADR-9002 — status set" $WORK/set-adr.log \
    || { echo "FAIL INV-SPEC-190 — the answer to a write on a decision is not the record and the field"; cat $WORK/set-adr.log; exit 1; }
# srs-end: INV-SPEC-190

# verifies: FR-SPEC-130
# What the format cannot hold in a field it keeps on one line: a line break,
# which would end the record there, and a status saying nothing.
cksum_before=$(cksum < specs/adr/ADR-9002-a-decision-stating-no-status.md)
rc=0
./srs-dd/spec set ADR-9002 "status=accepted
and more" > $WORK/set-adr.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a status carrying a line break was written into a decision"; exit 1; }
rc=0
./srs-dd/spec set ADR-9002 status= > $WORK/set-adr.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a decision was left with a status line saying nothing"; exit 1; }
# A list the call left empty, which a block says with `[]` and a line cannot
# say at all: a label with nothing after it is read by no reading.
rc=0
./srs-dd/spec set ADR-9002 related_requirements= > $WORK/set-adr.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a decision was left with a label and nothing after it"; cat specs/adr/ADR-9002-a-decision-stating-no-status.md; exit 1; }
grep -qF "would be empty" $WORK/set-adr.log \
    || { echo "FAIL FR-SPEC-130 — the refusal does not say that the line would say nothing"; cat $WORK/set-adr.log; exit 1; }
rc=0
./srs-dd/spec set ADR-9002 verification=T > $WORK/set-adr.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a field no decision carries was written into one"; exit 1; }
grep -qF "of a decision" $WORK/set-adr.log \
    || { echo "FAIL FR-SPEC-130 — the refusal does not say which kind of record was addressed"; cat $WORK/set-adr.log; exit 1; }
[ "$(cksum < specs/adr/ADR-9002-a-decision-stating-no-status.md)" = "$cksum_before" ] \
    || { echo "FAIL FR-SPEC-130 — a refused write changed the decision"; exit 1; }
rm -f specs/adr/ADR-9001-a-decision-carrying-a-front-matter.md specs/adr/ADR-9002-a-decision-stating-no-status.md
./srs-dd/spec check > $WORK/set-adr.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification does not pass after the decisions were written"; cat $WORK/set-adr.log; exit 1; }
# srs-end: FR-SPEC-130

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "set-smoke: one field of one record is written by identifier — block, heading or the head of a decision — and nothing else moves"
