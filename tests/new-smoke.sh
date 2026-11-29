#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a requirement: the number is the area's next free one, the file is
# the one whose range holds it, the date is today's, and the caller is told
# which identifier it got.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-new
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --area CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-090
# The area holds FR-CORE-010 and nothing else, so the next free number is 020.
./srs-dd/spec new --area CORE --type FR > $WORK/new.log <<'BLOCK'
The second requirement, written by the command
```yaml
status: deferred
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```
The system **shall** be written by the command rather than by a heredoc.

**Rationale.** Its number and its file were computed, not looked up.
BLOCK
grep -q "FR-CORE-020" $WORK/new.log \
    || { echo "FAIL FR-SPEC-090 — the identifier it wrote was not answered with"; cat $WORK/new.log; exit 1; }
grep -q "^### FR-CORE-020 — The second requirement, written by the command$" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-090 — the block is not in the area's file under that number"; tail -20 specs/10-fr-core.md; exit 1; }
grep -q "be written by the command rather than by a heredoc" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-090 — the statement did not land"; exit 1; }
grep -qE "^created: [0-9]{4}-[0-9]{2}-[0-9]{2}$" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-090 — the block carries no date"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# The specification still parses, and the requirement is in it.
./srs-dd/spec check >$WORK/new-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-090 — the checker refuses the specification after the write"; cat $WORK/new-check.log; exit 1; }
./srs-dd/spec cite FR-CORE-020 | grep -q "written by the command" \
    || { echo "FAIL FR-SPEC-090 — the written requirement is not in the model"; exit 1; }

# And the next one takes the number after it, read off the file rather than
# from a count: a second call must not take 020 again.
printf 'A third one\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** be third.\n' \
    | ./srs-dd/spec new --area CORE --type FR > $WORK/new2.log
grep -q "FR-CORE-030" $WORK/new2.log \
    || { echo "FAIL FR-SPEC-090 — the second call did not take the next number"; cat $WORK/new2.log; exit 1; }

# An area the project does not declare is refused, and nothing is written.
before=$(cksum specs/10-fr-core.md)
rc=0; printf 'Nowhere\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** not land.\n' \
    | ./srs-dd/spec new --area NOSUCH --type FR > $WORK/new-bad.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-090 — an undeclared area was accepted"; cat $WORK/new-bad.log; exit 1; }
[ "$(cksum specs/10-fr-core.md)" = "$before" ] \
    || { echo "FAIL FR-SPEC-090 — a refused call wrote into the area's file"; exit 1; }
# A type the area holds none of goes where the standard's map names, when the
# project keeps that file: the lab's 30-nfr.md is there and empty.
rc=0
printf 'A non-functional one\n```yaml\nstatus: deferred\nverification: I\n```\nThe system **shall** be judged by inspection.\n' \
    | ./srs-dd/spec new --area CORE --type NFR > $WORK/new-nfr.log 2>&1 || rc=$?
[ "$rc" = 0 ] \
    || { echo "FAIL FR-SPEC-090 — a first requirement of its type was refused, exit $rc"; cat $WORK/new-nfr.log; exit 1; }
grep -q "NFR-CORE-010" $WORK/new-nfr.log \
    || { echo "FAIL FR-SPEC-090 — a first requirement of its type was not placed"; cat $WORK/new-nfr.log; exit 1; }
grep -q "^### NFR-CORE-010 — A non-functional one$" specs/30-nfr.md \
    || { echo "FAIL FR-SPEC-090 — it did not land in the file the map names"; exit 1; }
./srs-dd/spec check >/dev/null 2>&1 \
    || { echo "FAIL FR-SPEC-090 — the checker refuses the specification after that write"; exit 1; }

# The record is shaped like the ones beside it: a blank line stands between the
# heading and the block whatever spacing the caller sent.
awk '/^### FR-CORE-020 /{getline; if ($0 != "") exit 1}' specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-090 — the heading it wrote is not separated from its block"; exit 1; }

# A title with nothing under it is not a record: written, it leaves a file the
# checker refuses, so it is refused instead and nothing is written.
before=$(cksum specs/10-fr-core.md)
rc=0; printf 'A title and nothing else\n' | ./srs-dd/spec new --area CORE --type FR > $WORK/new-bare.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-090 — a title with no metadata block was written"; cat $WORK/new-bare.log; exit 1; }
[ "$(cksum specs/10-fr-core.md)" = "$before" ] \
    || { echo "FAIL FR-SPEC-090 — a refused call left a record the checker cannot read"; exit 1; }
./srs-dd/spec check >/dev/null 2>&1 \
    || { echo "FAIL FR-SPEC-090 — the specification no longer parses after that refusal"; exit 1; }

# The map in the operation is a copy of the standard's own table, and this is
# what holds the two together (PY-100): every name the operation can write to
# is a name the standard's map states.
cd - >/dev/null
python3 - <<'MAPCHECK' || exit 1
import re, sys
sys.path.insert(0, "srs-dd/tools")
sys.dont_write_bytecode = True
from srs_cli.ops.new import MAP

table = open("srs-dd/standard.md", encoding="utf-8").read()
missing = []
for kind, name in sorted(MAP.items()):
    spelled = name.replace("{area}", "<area>")
    if ("`%s`" % spelled) not in table:
        missing.append("%s -> %s" % (kind, spelled))
if missing:
    print("FAIL FR-SPEC-090 - the operation's map names a file the standard's map does not: %s" % ", ".join(missing))
    sys.exit(1)
MAPCHECK
cd "$LAB" || exit 9
# srs-end: FR-SPEC-090
# verifies: FR-SPEC-100
# Beside an existing requirement rather than after the last: the area holds
# 010, 020 and 030, so beside 020 is 025 — in that same file, and with the
# type and area read off the neighbour rather than given again.
printf 'Written beside the second\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** stand between two others.\n' \
    | ./srs-dd/spec new --beside FR-CORE-020 > $WORK/new-beside.log
grep -q "FR-CORE-025" $WORK/new-beside.log \
    || { echo "FAIL FR-SPEC-100 — the number between tens was not taken"; cat $WORK/new-beside.log; exit 1; }
grep -q "^### FR-CORE-025 — Written beside the second$" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-100 — it did not land in the neighbour's file"; exit 1; }

# Beside on the page as well as in the number: the record stands where its
# neighbour ends, not at the end of the file, so the headings run in order.
order=$(grep -o '^### FR-CORE-[0-9]*' specs/10-fr-core.md | sed 's/^### //' | tr '\n' ' ')
[ "$order" = "FR-CORE-010 FR-CORE-020 FR-CORE-025 FR-CORE-030 " ] \
    || { echo "FAIL FR-SPEC-100 — it did not stand beside its neighbour on the page: $order"; exit 1; }

# One blank line stands between what it wrote and the record after it, as one
# stands between every other pair: the text arrived with a line end of its own,
# and a write that keeps that as well as its own separator leaves two.
blanks=$(awk 'BEGIN{b=0} /^$/{b++;next} /^### FR-CORE-030 /{print b; exit} {b=0}' specs/10-fr-core.md)
[ "$blanks" = "1" ] \
    || { echo "FAIL FR-SPEC-100 — $blanks blank lines stand before the next record, not one"; exit 1; }
./srs-dd/spec check >/dev/null 2>&1 \
    || { echo "FAIL FR-SPEC-100 — the checker refuses the specification after that write"; exit 1; }

# Room runs out only where the next number is one away, so the fixture puts
# one there: between 020 and 021 there is nothing to take.
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-021 — The one that leaves no room

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** stand one away from its neighbour.
MD
before=$(cksum specs/10-fr-core.md)
rc=0; printf 'No room\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** not fit.\n' \
    | ./srs-dd/spec new --beside FR-CORE-020 > $WORK/new-room.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-100 — a call with no room between the two was accepted"; cat $WORK/new-room.log; exit 1; }
[ "$(cksum specs/10-fr-core.md)" = "$before" ] \
    || { echo "FAIL FR-SPEC-100 — a refused call wrote into the file"; exit 1; }

# A neighbour the specification does not hold is refused.
rc=0; printf 'Nowhere\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** not land.\n' \
    | ./srs-dd/spec new --beside FR-CORE-990 > $WORK/new-ghost.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-100 — an unknown neighbour was accepted"; cat $WORK/new-ghost.log; exit 1; }

# A neighbour that is not an identifier at all is refused for that, before the
# specification is read for it: the number in it is never assumed to be one.
rc=0; printf 'Nowhere\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** not land.\n' \
    | ./srs-dd/spec new --beside FR-CORE-abc > $WORK/new-shape.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-100 — a neighbour that is no identifier was accepted"; cat $WORK/new-shape.log; exit 1; }
grep -q "is no identifier" $WORK/new-shape.log \
    || { echo "FAIL FR-SPEC-100 — the refusal does not say what was wrong with the identifier"; cat $WORK/new-shape.log; exit 1; }
# srs-end: FR-SPEC-100
# verifies: FR-SPEC-110, FR-SPEC-120
# The area's numbers run out below the thousand: a requirement at 990 leaves
# 1000 as the next free one, and no file the area holds has a range for it.
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-990 — The last one below the thousand

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** stand at the end of the first thousand.
MD
printf 'The first one past the thousand\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** be written past a thousand.\n' \
    | ./srs-dd/spec new --area CORE --type FR > $WORK/new-thousand.log 2>&1 \
    || { echo "FAIL FR-SPEC-110 — a number past the thousand was refused"; cat $WORK/new-thousand.log; exit 1; }
grep -q "FR-CORE-1000" $WORK/new-thousand.log \
    || { echo "FAIL FR-SPEC-110 — the identifier past the thousand was not answered with"; cat $WORK/new-thousand.log; exit 1; }
grep -q "^### FR-CORE-1000 — The first one past the thousand$" specs/10-fr-core/1000-1999.md \
    || { echo "FAIL FR-SPEC-110 — the record did not land in the file of its range"; ls -R specs | head -20; exit 1; }
head -1 specs/10-fr-core/1000-1999.md | grep -q "^# " \
    || { echo "FAIL FR-SPEC-110 — the file it opened carries no heading"; head -3 specs/10-fr-core/1000-1999.md; exit 1; }

# The file the area kept everything in moved whole, with nothing in it changed.
grep -q "^### FR-CORE-010 " specs/10-fr-core/000-999.md \
    || { echo "FAIL FR-SPEC-120 — the area's own file did not become the first range, or lost what it held"; exit 1; }
[ ! -e specs/10-fr-core.md ] \
    || { echo "FAIL FR-SPEC-120 — the file it moved is still where it was"; exit 1; }
./srs-dd/spec check >$WORK/new-thousand-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-110 — the checker refuses the specification after the split"; cat $WORK/new-thousand-check.log; exit 1; }
./srs-dd/spec cite FR-CORE-1000 | grep -q "past the thousand" \
    || { echo "FAIL FR-SPEC-110 — the written requirement is not in the model"; exit 1; }

# The next one goes in the range already open, and nothing is moved again.
printf 'The second one past the thousand\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** follow it.\n' \
    | ./srs-dd/spec new --area CORE --type FR > $WORK/new-thousand2.log
grep -q "^### FR-CORE-1010 " specs/10-fr-core/1000-1999.md \
    || { echo "FAIL FR-SPEC-090 — the call after the split did not land in the range already open"; cat $WORK/new-thousand2.log; exit 1; }

# And the thousand after that opens beside it: an area already a directory
# never performs the move again.
cat >> specs/10-fr-core/1000-1999.md <<'MD'

### FR-CORE-1990 — The last one below the second thousand

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** stand at the end of the second thousand.
MD
printf 'The first one past the second thousand\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** open the next range.\n' \
    | ./srs-dd/spec new --area CORE --type FR > $WORK/new-thousand3.log
grep -q "^### FR-CORE-2000 " specs/10-fr-core/2000-2999.md \
    || { echo "FAIL FR-SPEC-110 — the second thousand was not opened for the record"; cat $WORK/new-thousand3.log; exit 1; }
[ -f specs/10-fr-core/000-999.md ] \
    || { echo "FAIL FR-SPEC-120 — a file was moved for an area that is already a directory"; exit 1; }
./srs-dd/spec check >/dev/null 2>&1 \
    || { echo "FAIL FR-SPEC-110 — the checker refuses the specification after the second range"; exit 1; }
# srs-end: FR-SPEC-110, FR-SPEC-120
# verifies: FR-SPEC-180
# An area declared after the install holds no file of its own, and the operation
# that writes its first requirement opens the one the standard names, with the
# heading in the words this project gives that type.
./srs-dd/spec areas --add UI --description 'The screens and what they show' >/dev/null \
    || { echo "FAIL FR-SPEC-180 — the area the case needs could not be declared"; exit 1; }
[ ! -e specs/10-fr-ui.md ] \
    || { echo "FAIL FR-SPEC-180 — the lab already holds the file whose absence the case is about"; exit 1; }
printf 'The first requirement of a fresh area\n```yaml\nstatus: deferred\nverification: T\n```\nThe system **shall** land in a file nobody opened by hand.\n' \
    | ./srs-dd/spec new --area UI --type FR > $WORK/new-fresh.log 2>&1 \
    || { echo "FAIL FR-SPEC-180 — the first requirement of an area with no file was refused"; cat $WORK/new-fresh.log; exit 1; }
grep -q "FR-UI-010" $WORK/new-fresh.log \
    || { echo "FAIL FR-SPEC-180 — the identifier it wrote was not answered with"; cat $WORK/new-fresh.log; exit 1; }
grep -q "^### FR-UI-010 — The first requirement of a fresh area$" specs/10-fr-ui.md \
    || { echo "FAIL FR-SPEC-180 — the record is not in the file the standard names"; ls specs; exit 1; }
head -1 specs/10-fr-ui.md | grep -q "^# Functional requirements — ui$" \
    || { echo "FAIL FR-SPEC-180 — the opened file carries no heading in the project's words for that type"; head -3 specs/10-fr-ui.md; exit 1; }
./srs-dd/spec check >$WORK/new-fresh-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-180 — the checker refuses the specification after the write"; cat $WORK/new-fresh-check.log; exit 1; }
# Where the project keeps no file of that type at all there are no words to
# copy, so the refusal stands and nothing is opened: the lab holds no interface
# requirement anywhere, and the file the map names is taken away.
cp specs/20-interfaces.md $WORK/new-interfaces.md
rm specs/20-interfaces.md
rc=0
printf 'An interface with nowhere to go\n```yaml\nstatus: deferred\nverification: I\n```\nThe system **shall** not be written.\n' \
    | ./srs-dd/spec new --area UI --type IF > $WORK/new-if.log 2>&1 || rc=$?
[ "$rc" != 0 ] \
    || { echo "FAIL FR-SPEC-180 — a type the project words nowhere was written anyway"; cat $WORK/new-if.log; exit 1; }
grep -q "no file of this project holds IF to take a heading from" $WORK/new-if.log \
    || { echo "FAIL FR-SPEC-180 — the refusal does not say why the file was not opened"; cat $WORK/new-if.log; exit 1; }
[ ! -e specs/20-interfaces.md ] \
    || { echo "FAIL FR-SPEC-180 — a file was opened with no heading to put at the top of it"; exit 1; }
cp $WORK/new-interfaces.md specs/20-interfaces.md
# srs-end: FR-SPEC-180
# verifies: FR-SPEC-130, FR-SPEC-140
# The block was written whatever it held, so the operation answered with an
# identifier for a record the next check refuses. Each case asserts that no file
# of the area grew: a refusal that wrote the record is no refusal.
before=$(cat specs/10-fr-core/*.md | wc -l)
blocked() {
    local name=$1 says=$2 rc=0
    ./srs-dd/spec new --area CORE --type FR > $WORK/new-blocked.log 2>&1 || rc=$?
    [ "$rc" != 0 ] \
        || { echo "FAIL — $name was written"; cat $WORK/new-blocked.log; exit 1; }
    grep -qF "$says" $WORK/new-blocked.log \
        || { echo "FAIL — the refusal of $name does not say what is wrong: $says"; cat $WORK/new-blocked.log; exit 1; }
    [ "$(cat specs/10-fr-core/*.md | wc -l)" = "$before" ] \
        || { echo "FAIL — the refused call of $name wrote into the area"; exit 1; }
}
blocked "a status of its own invention" "is not one of" <<'BLOCK'
A status the format does not define
```yaml
status: banana
verification: T
```
The system **shall** be refused for its status.
BLOCK
blocked "a date that is no date" "is not of the form YYYY-MM-DD" <<'BLOCK'
A date the format cannot read
```yaml
status: deferred
verification: T
created: not-a-date
```
The system **shall** be refused for its date.
BLOCK
blocked "a link to an area the project does not declare" "no identifier of this project" <<'BLOCK'
A link to nothing this project holds
```yaml
status: deferred
verification: T
depends_on: [FR-NOPE-999]
```
The system **shall** be refused for its link.
BLOCK
blocked "a block with no status" "carries no status" <<'BLOCK'
A record carrying no status at all
```yaml
verification: T
```
The system **shall** be refused for the key it lacks.
BLOCK
blocked "a block with no verification method" "carries no verification" <<'BLOCK'
A record carrying no verification method
```yaml
status: deferred
```
The system **shall** be refused for the other key it lacks.
BLOCK
blocked "a status written empty" "is not one of" <<'BLOCK'
A record whose status is there and says nothing
```yaml
status:
verification: T
```
The system **shall** be refused for the value and not for the absence.
BLOCK
# The refusal for an absent key names every one of them, not the first: a list
# read one entry at a time is a list that can lose the others quietly.
rc=0
./srs-dd/spec new --area CORE --type FR > $WORK/new-bothkeys.log 2>&1 <<'BLOCK' || rc=$?
A record carrying neither
```yaml
derives_from: []
```
The system **shall** be refused for both keys.
BLOCK
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-140 — a block with neither required key was written"; exit 1; }
grep -qF "carries no status, verification" $WORK/new-bothkeys.log \
    || { echo "FAIL FR-SPEC-140 — the refusal names only one of the two missing keys"; cat $WORK/new-bothkeys.log; exit 1; }
# The date is the key the operation supplies itself, so a block without one is
# written rather than refused for it.
./srs-dd/spec new --area CORE --type FR > $WORK/new-dated.log 2>&1 <<'BLOCK' \
    || { echo "FAIL FR-SPEC-140 — a block without the date it is given was refused"; cat $WORK/new-dated.log; exit 1; }
A record the operation dates itself
```yaml
status: deferred
verification: T
```
The system **shall** be written with the date it was given.
BLOCK
./srs-dd/spec check >/dev/null 2>&1 \
    || { echo "FAIL FR-SPEC-130 — the specification no longer parses after those refusals"; exit 1; }
# srs-end: FR-SPEC-130, FR-SPEC-140
# verifies: INV-SPEC-190
# The identifier is what nothing else knows yet; the file it went into is the
# tooling's business and is no longer answered with.
./srs-dd/spec new --area CORE --type NFR > $WORK/new-answer.log <<'BLOCK'
A record whose answer names itself
```yaml
status: deferred
verification: T
```
The system **shall** be answered for by its identifier.
BLOCK
grep -qE "NFR-CORE-[0-9]+" $WORK/new-answer.log \
    || { echo "FAIL INV-SPEC-190 — the answer does not name the record it wrote"; cat $WORK/new-answer.log; exit 1; }
if grep -q "\.md" $WORK/new-answer.log; then
    echo "FAIL INV-SPEC-190 — the answer hands out the file it wrote into"
    cat $WORK/new-answer.log; exit 1
fi
# srs-end: INV-SPEC-190

cd - >/dev/null
rm -rf "$LAB"
echo "new-smoke: a requirement is written under the area's next free number, in the file whose range holds it"
