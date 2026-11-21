#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing one field of one requirement, addressed by its identifier: the value
# lands, and nothing else in the file moves.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
. tools/test_lib.sh

LAB=/tmp/srs-set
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
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > /tmp/set-neighbour-before.txt

./srs-dd/spec set FR-CORE-020 status=implemented > /tmp/set.log
grep -qE "^status: implemented" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the status was not written"; cat /tmp/set.log; exit 1; }

# Replaced where it stood, not appended beside itself: a writer that only
# appends leaves the key twice, which the checker catches a step later and
# this catches here.
[ "$(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md | grep -c '^status:')" = 1 ] \
    || { echo "FAIL FR-SPEC-080 — the field stands twice in the block"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# A field that was there with an empty value, and one scalar left alone.
./srs-dd/spec set FR-CORE-020 code=src/app.py >> /tmp/set.log
grep -qE "^code: \[?src/app\.py\]?" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the list field was not written"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }
grep -qE "^verification: T" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — another field of the same block was lost"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# A list field written in the block's own spelling, brackets and all, lands as
# one list: wrapping a bracketed value again wrote `[[FR-CORE-030]]`, which the
# checker reads as a link to a requirement nobody has.
./srs-dd/spec set FR-CORE-020 conflicts_with=[FR-CORE-030] >> /tmp/set.log
grep -qE "^conflicts_with: \[FR-CORE-030\]$" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the bracketed spelling of a list was wrapped again"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# The prose of the record it wrote into is untouched.
grep -q "be the one this suite writes into" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the statement was lost"; exit 1; }

# And the neighbour, byte for byte.
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > /tmp/set-neighbour-after.txt
cmp -s /tmp/set-neighbour-before.txt /tmp/set-neighbour-after.txt \
    || { echo "FAIL FR-SPEC-080 — the neighbouring requirement moved"; diff /tmp/set-neighbour-before.txt /tmp/set-neighbour-after.txt; exit 1; }

# The specification still parses: a write that leaves a file the checker
# refuses has written nothing worth having.
./srs-dd/spec check >/tmp/set-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the checker refuses the file after the write"; cat /tmp/set-check.log; exit 1; }
# srs-end: FR-SPEC-080
# verifies: FR-SPEC-130
# The write validated the field's name and never its value, so a status of its
# own invention landed in the file and the next check was the first to say so.
# Each case asserts the file did not move: a refusal that wrote something is no
# refusal, and the one before this rule wrote and said nothing.
cp specs/10-fr-core.md /tmp/set-before-refusal.txt
refused() {
    local name=$1 assignment=$2 says=$3 rc=0
    ./srs-dd/spec set FR-CORE-020 "$assignment" > /tmp/set-refused.log 2>&1 || rc=$?
    [ "$rc" != 0 ] \
        || { echo "FAIL FR-SPEC-130 — $name was written"; cat /tmp/set-refused.log; exit 1; }
    grep -qF "$says" /tmp/set-refused.log \
        || { echo "FAIL FR-SPEC-130 — the refusal of $name does not say what the format defines there"; cat /tmp/set-refused.log; exit 1; }
    cmp -s /tmp/set-before-refusal.txt specs/10-fr-core.md \
        || { echo "FAIL FR-SPEC-130 — the refused write of $name changed the file"; diff /tmp/set-before-refusal.txt specs/10-fr-core.md; exit 1; }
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
./srs-dd/spec set FR-NOPE-999 status=banana > /tmp/set-address.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a write to a record nobody has was accepted"; exit 1; }
grep -qF "no record FR-NOPE-999" /tmp/set-address.log \
    || { echo "FAIL FR-SPEC-130 — the refusal talks about the field instead of the address"; cat /tmp/set-address.log; exit 1; }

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
cp specs/91-open-issues.md /tmp/set-questions-before.md
./srs-dd/spec set Q-010 status=settled > /tmp/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — a field of a question was not written"; cat /tmp/set-q.log; exit 1; }
grep -qF "Q-010 — status set" /tmp/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the answer does not name the question and the field"; cat /tmp/set-q.log; exit 1; }
./srs-dd/spec set Q-010 settled_by=ADR-0001 > /tmp/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the field that says what settled it was not written"; cat /tmp/set-q.log; exit 1; }
python3 - <<'PY2'
import sys

lines = open("specs/91-open-issues.md", encoding="utf-8").read().split("\n")
start = lines.index("## Q-010 — Whether the thing is the right thing")
block = lines[start : start + 9]
if "status: settled" not in block:
    sys.exit("FAIL FR-SPEC-080 - the status did not land: %r" % block)
if "settled_by: [ADR-0001]" not in block:
    sys.exit("FAIL FR-SPEC-080 - a list field of a question was not written as a list: %r" % block)
before = open("/tmp/set-questions-before.md", encoding="utf-8").read().split("\n")
moved = [l for l in before if l not in lines and not l.startswith(("status:", "settled_by:"))]
if moved:
    sys.exit("FAIL FR-SPEC-080 - the write moved a line it was not addressed to: %r" % moved[:2])
PY2
# The fields of one kind are not the fields of the other, and the refusal says which kind it was asked about.
rc=0
./srs-dd/spec set Q-010 verification=T > /tmp/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a requirement's field was written into a question"; exit 1; }
grep -qF "no field verification of a question" /tmp/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not say which kind it was asked about"; cat /tmp/set-q.log; exit 1; }
rc=0
./srs-dd/spec set FR-CORE-020 about=FR-CORE-030 > /tmp/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a question's field was written into a requirement"; exit 1; }
grep -qF "no field about of a requirement" /tmp/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not say which kind it was asked about"; cat /tmp/set-q.log; exit 1; }
rc=0
./srs-dd/spec set Q-990 status=open > /tmp/set-q.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-080 — a write to a question nobody has was accepted"; exit 1; }
grep -qF "no record Q-990" /tmp/set-q.log \
    || { echo "FAIL FR-SPEC-080 — the refusal does not name the record nobody has"; cat /tmp/set-q.log; exit 1; }
./srs-dd/spec check > /tmp/set-q.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the specification does not pass after the question was settled"; cat /tmp/set-q.log; exit 1; }
# srs-end: FR-SPEC-080

# And stays a value where the format holds a list: the key's absence is a
# different fact from its having nothing in it, which is why clearing works.
./srs-dd/spec set FR-CORE-020 conflicts_with= > /tmp/set-clear.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the empty list was refused along with the empty scalars"; cat /tmp/set-clear.log; exit 1; }
grep -qE "^conflicts_with: \[\]" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-130 — the empty list did not land"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }
./srs-dd/spec check >/tmp/set-check2.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification no longer parses after those refusals"; cat /tmp/set-check2.log; exit 1; }
# srs-end: FR-SPEC-130
# verifies: INV-SPEC-190
# The answer names the record and not the file it wrote into, which it used to
# name from the root of whatever machine ran it.
./srs-dd/spec set FR-CORE-020 verification=D > /tmp/set-answer.log
grep -qF "FR-CORE-020" /tmp/set-answer.log \
    || { echo "FAIL INV-SPEC-190 — the answer does not name the record"; cat /tmp/set-answer.log; exit 1; }
if grep -q "\.md" /tmp/set-answer.log; then
    echo "FAIL INV-SPEC-190 — the answer hands out the file the record is written in"
    cat /tmp/set-answer.log; exit 1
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
cp specs/10-fr-core.md /tmp/set-title-before.md
./srs-dd/spec set FR-CORE-020 title="The one this suite renamed" > /tmp/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title was not written"; cat /tmp/set-title.log; exit 1; }
grep -qF '### FR-CORE-020 — The one this suite renamed' specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the heading does not carry the title that was written"; grep -n '^### FR-CORE-020' specs/10-fr-core.md; exit 1; }
grep -qF "FR-CORE-020 — title set" /tmp/set-title.log \
    || { echo "FAIL FR-SPEC-080 — the answer does not name the record and the field"; cat /tmp/set-title.log; exit 1; }
# What a citation pastes is read off the heading, so the reading answers with it.
./srs-dd/spec cite FR-CORE-020 | grep -qF 'FR-CORE-020 — The one this suite renamed (' \
    || { echo "FAIL FR-SPEC-080 — the citation does not carry the written title"; ./srs-dd/spec cite FR-CORE-020; exit 1; }
# Written where the record is named and nowhere else: a key inside the block is
# what the checker reports as unknown, and this write does not create one.
if sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md | grep -q '^title:'; then
    echo "FAIL FR-SPEC-080 — the write put a title key inside the metadata block"
    sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1
fi
changed=$(diff /tmp/set-title-before.md specs/10-fr-core.md | grep -c '^[<>]' || true)
[ "$changed" = 2 ] \
    || { echo "FAIL FR-SPEC-080 — the write moved $changed lines where it owed one"; diff /tmp/set-title-before.md specs/10-fr-core.md || true; exit 1; }
# The record's own separator, not the one this tool would have chosen.
./srs-dd/spec set FR-CORE-040 title="The one written off a plain dash" > /tmp/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title of a record written off a plain dash was refused"; cat /tmp/set-title.log; exit 1; }
grep -qF '### FR-CORE-040 - The one written off a plain dash' specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the write normalised the dash the heading was written with"; grep -n '^### FR-CORE-040' specs/10-fr-core.md; exit 1; }
# Both kinds this operation addresses, since a question is named by its heading too.
./srs-dd/spec set Q-010 title="Whether the thing is still the right thing" > /tmp/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the title of a question was not written"; cat /tmp/set-title.log; exit 1; }
grep -qF '## Q-010 — Whether the thing is still the right thing' specs/91-open-issues.md \
    || { echo "FAIL FR-SPEC-080 — the question's heading does not carry the title that was written"; grep -n '^## Q-010' specs/91-open-issues.md; exit 1; }
# srs-end: FR-SPEC-080
# verifies: FR-SPEC-130
# A title the format cannot hold is refused before the file is opened: a record
# with no name, and a name carrying a line break, which would end the record.
cksum_before=$(cksum < specs/10-fr-core.md)
rc=0
./srs-dd/spec set FR-CORE-020 title= > /tmp/set-title.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a record was left with no name"; exit 1; }
grep -qF "title" /tmp/set-title.log \
    || { echo "FAIL FR-SPEC-130 — the refusal does not name the field"; cat /tmp/set-title.log; exit 1; }
rc=0
./srs-dd/spec set FR-CORE-020 "title=One line
and another" > /tmp/set-title.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-130 — a title carrying a line break was written"; exit 1; }
[ "$(cksum < specs/10-fr-core.md)" = "$cksum_before" ] \
    || { echo "FAIL FR-SPEC-130 — a refused title changed the file"; exit 1; }
./srs-dd/spec check > /tmp/set-title.log 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification does not pass after the titles were written"; cat /tmp/set-title.log; exit 1; }
# srs-end: FR-SPEC-130

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "set-smoke: one field of one requirement is written by identifier, and nothing else moves"
