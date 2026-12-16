#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a decision: it takes the next free number of the log, the operation
# writes the head itself with the status the call gave and the day, the record
# comes back out of the engine's own citation and out of the requirement it
# names, the body lands under the head untouched, and no title of any
# language, length or punctuation reaches the file name, which is the
# identifier alone — a title of no word characters lands under the
# number alone, and the log directory is opened where a project had none.
# Seven refusals, each leaving the log as it was: nothing on the standard
# input, a title with nothing under it, a status of no words, one broken
# across two lines, a record this specification does not hold, a file already
# standing where the record would go, and a log already holding the last
# number the format's four digits give.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-decide
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
TODAY=$(date +%F)

# Each write says which case it belongs to when it is refused: a bare call
# that is refused ends the suite on its own exit code and says nothing, and a
# guard written after the heredoc operator would take the record as its own
# standard input.
writes() {
    if ! ./srs-dd/spec decide "${@:2}" > $WORK/decide.log 2>&1; then
        echo "FAIL FR-SPEC-260 — $1 was refused"; cat $WORK/decide.log; exit 1
    fi
}

# verifies: FR-SPEC-260, FR-SPEC-265
# A project is installed with a template under its decision log and no
# decision, so the first number is the first the format holds.
if ls specs/adr | grep -qvx "template.md"; then
    echo "FAIL FR-SPEC-260 — the fixture assumes an installed log of no decisions"; ls specs/adr; exit 1
fi
writes "the first decision" --status accepted --about FR-CORE-010 <<'BLOCK'
The greeting is written once and shown on first launch

## Context and problem statement

Two readers of the same state disagree about whether it is the first launch.

## Decision outcome

A flag written once, because the alternative asks the clock.
BLOCK
grep -qF "ADR-0001 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — the first decision was not written under the first number"; cat $WORK/decide.log; exit 1; }
# The record the caller addressed, not the file it landed in.
absent "specs/adr" $WORK/decide.log
RECORD=specs/adr/ADR-0001.md
[ -f "$RECORD" ] \
    || { echo "FAIL FR-SPEC-265 — the record is not in a file of its own named by its identifier alone"
         ls specs/adr; exit 1; }

# The head is the operation's: the heading a decision is found by, the status
# the call gave, the day it was written, and the requirements it is about.
head -5 "$RECORD" > $WORK/decide.head
cat > $WORK/decide.want <<MD
# ADR-0001 — The greeting is written once and shown on first launch

- **Status:** accepted
- **Date:** $TODAY
- **Related requirements:** FR-CORE-010
MD
diff -u $WORK/decide.want $WORK/decide.head \
    || { echo "FAIL FR-SPEC-260 — the head is not the one shape every reading of a decision accepts"; exit 1; }
# The body under it, as the call wrote it and no shorter.
grep -qF "## Context and problem statement" "$RECORD" \
    || { echo "FAIL FR-SPEC-260 — the body the call wrote is not under the head"; cat "$RECORD"; exit 1; }
grep -qF "A flag written once, because the alternative asks the clock." "$RECORD" \
    || { echo "FAIL FR-SPEC-260 — the last line of the body did not survive the write"; cat "$RECORD"; exit 1; }

# What the write is for: the engine reads back what it wrote, by the number
# alone, and the requirement the record names reaches it from the other end.
./srs-dd/spec cite ADR-0001 > $WORK/decide.cite 2>&1
grep -qF "ADR-0001 — The greeting is written once and shown on first launch (accepted)" $WORK/decide.cite \
    || { echo "FAIL FR-SPEC-260 — the written record is not one the citation reads"; cat $WORK/decide.cite; exit 1; }
./srs-dd/spec show FR-CORE-010 --fields decisions > $WORK/decide.named 2>&1
grep -qF "ADR-0001" $WORK/decide.named \
    || { echo "FAIL FR-SPEC-260 — the requirement the record is about does not reach it"; cat $WORK/decide.named; exit 1; }

# The next free number, counted over the log and not over what any file holds;
# and a call that names no requirement writes no line saying it names one.
writes "a second decision" --status принято <<'BLOCK'
Снимок состояния пишется один раз

Причина в том, что второй читатель спрашивает часы.
BLOCK
grep -qF "ADR-0002 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — the second decision did not take the next free number"; cat $WORK/decide.log; exit 1; }
# A title in whatever language the project writes reaches the file name in no
# alphabet at all: the name is the identifier, and the words live in the heading.
SECOND=specs/adr/ADR-0002.md
[ -f "$SECOND" ] \
    || { echo "FAIL FR-SPEC-265 — a title outside one alphabet did not land under its identifier"
         ls specs/adr; exit 1; }
# The status is cited as the project wrote it, never translated.
./srs-dd/spec cite ADR-0002 > $WORK/decide.cite 2>&1
grep -qF "(принято)" $WORK/decide.cite \
    || { echo "FAIL FR-SPEC-260 — the status the call gave is not what comes back"; cat $WORK/decide.cite; exit 1; }
absent "Related requirements" "$SECOND"

# A long title reaches the file name nowhere, so there is nothing to cut at a
# word and nothing that grows with the title.
writes "a third decision" --status accepted <<'BLOCK'
The engine reads the register of grounds and the architecture layer through one shared parser
Short.
BLOCK
grep -qF "ADR-0003 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — a third decision was not written"; cat $WORK/decide.log; exit 1; }
THIRD=specs/adr/ADR-0003.md
[ -f "$THIRD" ] \
    || { echo "FAIL FR-SPEC-265 — a long title did not land under its identifier alone"; ls specs/adr; exit 1; }
if ls specs/adr | grep -q "ADR-0003-"; then
    echo "FAIL FR-SPEC-265 — the title reached the file name"; ls specs/adr; exit 1
fi

# A title carrying what a name cannot: an apostrophe went into the name as
# nothing and a colon as a hyphen while the name was built from the title, and
# now neither reaches it.
writes "a fourth decision" --status accepted <<'BLOCK'
The engine's own word: it stays out of the name

A body.
BLOCK
grep -qF "ADR-0004 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — a fourth decision was not written"; cat $WORK/decide.log; exit 1; }
[ -f specs/adr/ADR-0004.md ] \
    || { echo "FAIL FR-SPEC-265 — a title carrying punctuation did not land under its identifier"
         ls specs/adr; exit 1; }

# A title that leaves no name at all: the record is still written, under the
# number alone, because the number and not the name is what it is read by.
writes "a title of no word characters" --status accepted <<'BLOCK'
?! ?!

A body.
BLOCK
grep -qF "ADR-0005 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — a title of no word characters was not written"; cat $WORK/decide.log; exit 1; }
[ -f specs/adr/ADR-0005.md ] \
    || { echo "FAIL FR-SPEC-260 — a title that leaves no name did not land under the number alone"; ls specs/adr; exit 1; }

# Every refusal, each with the log left as it was.
BEFORE=$(ls specs/adr | wc -l)
# Each refusal says which of them it is: a run that refused four calls for
# one reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec decide "${@:3}" > $WORK/decide.log 2>&1; then
        echo "FAIL FR-SPEC-260 — $1 was written rather than refused"; cat $WORK/decide.log; exit 1
    fi
    grep -qF "spec decide: $2" $WORK/decide.log \
        || { echo "FAIL FR-SPEC-260 — $1 was refused in other words than its own"; cat $WORK/decide.log; exit 1; }
}
printf '' | refuses "a call with nothing on the standard input" \
    "nothing on the standard input" --status accepted
printf 'A title and nothing under it\n' | refuses "a title with nothing under it" \
    "nothing under the title" --status accepted
printf 'A title\n\nA body.\n' | refuses "a status of no words" \
    "--status says nothing" --status ""
printf 'A title\n\nA body.\n' | refuses "a record this specification does not hold" \
    "--about names 'FR-CORE-abc'" --status accepted --about FR-CORE-abc
AFTER=$(ls specs/adr | wc -l)
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-260 — a refused call left something in the log"; ls specs/adr; exit 1; }

# A file already standing where the next record would go, carrying no
# decision: its number is free, and the write does not land on top of it.
printf 'A draft nobody finished\n' > specs/adr/ADR-0006.md
printf 'Taken\n\nA body.\n' | refuses "a write onto a file already standing there" \
    "ADR-0006.md is already there" --status accepted
grep -qF "A draft nobody finished" specs/adr/ADR-0006.md \
    || { echo "FAIL FR-SPEC-260 — the file standing there was written over"; exit 1; }
rm specs/adr/ADR-0006.md

# A status broken across two lines would put a second line beside the heading
# where the head's own bullets stand.
printf 'A title\n\nA body.\n' | refuses "a status broken across two lines" \
    "--status is one line" --status "$(printf 'accepted\nmore')"

# The last number the format's four digits hold: the log carries it, so there
# is no next one, and the operation says which number it stopped at.
printf '# ADR-9999 — The last number the format holds\n' > specs/adr/ADR-9999-last.md
printf 'A title\n\nA body.\n' | refuses "a log holding the last number the format gives" \
    "the log holds ADR-9999" --status accepted
rm specs/adr/ADR-9999-last.md

# A project whose log directory is not there yet: the operation opens it, as
# the engine opens the first file of a type a project keeps none of. The log
# is empty once it is gone, so the number starts again.
rm -rf specs/adr
writes "a decision in a project whose log directory was absent" --status accepted <<'BLOCK'
A decision in a project that had recorded none

A body.
BLOCK
grep -qF "ADR-0001 written" $WORK/decide.log \
    || { echo "FAIL FR-SPEC-260 — nothing was written where the log directory was absent"; cat $WORK/decide.log; exit 1; }
[ -f specs/adr/ADR-0001.md ] \
    || { echo "FAIL FR-SPEC-260 — the log directory was not opened by the write"; ls specs; exit 1; }

# The specification is one the checker accepts after the writes, in the mode
# the gate of a target runs.
./srs-dd/spec check --strict > $WORK/decide.check 2>&1 \
    || { echo "FAIL FR-SPEC-260 — the checker refuses the specification the writes left"; cat $WORK/decide.check; exit 1; }

# srs-end: FR-SPEC-260, FR-SPEC-265

cd - >/dev/null
rm -rf "$LAB"
echo "decide-smoke: a decision is written under the next free number, read back by it, and refused seven ways"
