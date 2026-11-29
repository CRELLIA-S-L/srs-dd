#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a record of the architecture layer: each of the three kinds takes the
# next free number of its own kind, lands in the file the layer keeps that kind
# in — opened with its own heading where the project had none — the line a
# starter carries while a document holds no record is what the first one takes
# the place of, the body arrives as the call wrote it, and the checker reads
# what was written without a word.
# Seven refusals leave the layer as it was: a kind that is none of the three,
# nothing on the standard input, a record with no metadata block, a block
# without a key the layer requires, a status the layer does not allow for that
# kind — including a part's status on a move — and a project that keeps no
# layer at all.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-arch-write
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch yes --ci none >/dev/null
cd "$LAB" || exit 9

writes() {
    if ! ./srs-dd/spec arch --add "$1" > $WORK/arch-write.log 2>&1; then
        echo "FAIL FR-ARCH-1005 — a $1 was refused"; cat $WORK/arch-write.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused five calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec arch --add "${3:-E}" > $WORK/arch-write.log 2>&1; then
        echo "FAIL FR-ARCH-1005 — $1 was written rather than refused"; cat $WORK/arch-write.log; exit 1
    fi
    grep -qF "spec arch: $2" $WORK/arch-write.log \
        || { echo "FAIL FR-ARCH-1005 — $1 was refused in other words than its own"; cat $WORK/arch-write.log; exit 1; }
}

# verifies: FR-ARCH-1005
# The layer a project is installed with carries the line that says it holds no
# part yet, and that is what the first part written takes the place of.
grep -qE '^\*[^*]+\*$' arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1005 — the fixture assumes a line the installed layer no longer carries"; exit 1; }
writes E <<'BLOCK'
The thing that greets

```yaml
status: proposed
carries: [src/greeting.py]
requirements: [FR-CORE-010]
```

Greets whoever opens the application for the first time.

**Rationale.** Its own part because the greeting is the one thing a first launch owes.
BLOCK
grep -qF "E-010 written" $WORK/arch-write.log \
    || { echo "FAIL FR-ARCH-1005 — the first part did not take the first number"; cat $WORK/arch-write.log; exit 1; }
# The record the caller addressed, not the file of the layer it landed in.
absent "00-elements" $WORK/arch-write.log
if grep -qE '^\*[^*]+\*$' arch/00-elements.md; then
    echo "FAIL FR-ARCH-1005 — the line saying the layer held no part still stands beside the first"
    cat arch/00-elements.md; exit 1
fi
grep -qF "### E-010 — The thing that greets" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1005 — the heading is not the one a record is found by"; cat arch/00-elements.md; exit 1; }
grep -qF "**Rationale.** Its own part because the greeting is the one thing a first launch owes." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1005 — the body the call wrote did not survive"; cat arch/00-elements.md; exit 1; }

# The next free number of that kind, counted over the layer and not over a file.
writes E <<'BLOCK'
The thing that remembers

```yaml
status: proposed
carries: [src/memory.py]
requirements: [FR-CORE-010]
```

Remembers that the greeting was shown.
BLOCK
grep -qF "E-020 written" $WORK/arch-write.log \
    || { echo "FAIL FR-ARCH-1005 — the second part did not take the next free number"; cat $WORK/arch-write.log; exit 1; }

# A kind the project keeps no file for: the file is opened with a heading of
# its own, and the number starts again, because a number is per kind.
writes M <<'BLOCK'
The greeting moves out of the shell

```yaml
status: planned
from: [E-010]
to: [E-020]
moves: [src/greeting.py]
adr: ADR-0001
```

What changes hands, and why it is a move rather than a design.
BLOCK
grep -qF "M-010 written" $WORK/arch-write.log \
    || { echo "FAIL FR-ARCH-1005 — a move did not take the first number of its own kind"; cat $WORK/arch-write.log; exit 1; }
head -1 arch/10-moves.md | grep -qE '^# ' \
    || { echo "FAIL FR-ARCH-1005 — the file a kind needed was opened without a heading"; cat arch/10-moves.md; exit 1; }
writes S <<'BLOCK'
The greeting is one value and one call

```yaml
status: proposed
inside: E-010
requirements: [FR-CORE-010]
```

What the part is made of inside.
BLOCK
grep -qF "S-010 written" $WORK/arch-write.log \
    || { echo "FAIL FR-ARCH-1005 — a shape did not take the first number of its own kind"; cat $WORK/arch-write.log; exit 1; }

# What the write is for: the layer's own checker reads every record of it
# without a word about the form, in the mode a target's gate runs.
./srs-dd/spec arch --strict > $WORK/arch-write.check 2>&1 || true
absent "cannot be read" $WORK/arch-write.check
absent "identifier does not match" $WORK/arch-write.check
absent "required key" $WORK/arch-write.check
for owed in "E-010" "E-020" "M-010" "S-010"; do
    ./srs-dd/spec arch --cite "$owed" > $WORK/arch-write.cite 2>&1 \
        || { echo "FAIL FR-ARCH-1005 — $owed is not a record the citation reads"; cat $WORK/arch-write.cite; exit 1; }
    grep -qF "$owed — " $WORK/arch-write.cite \
        || { echo "FAIL FR-ARCH-1005 — $owed came back in another form than a citation"; cat $WORK/arch-write.cite; exit 1; }
done

# Every refusal, with the layer left byte for byte.
BEFORE=$(cksum < arch/00-elements.md)
printf 'A title\n\n```yaml\nstatus: proposed\n```\n\nProse.\n' | refuses "a kind none of the three" \
    "--add takes the kind of record to write and 'X' is none of them" X
printf '' | refuses "a call with nothing on the standard input" "nothing on the standard input"
printf 'A title\n\nJust prose.\n' | refuses "a record with no metadata block" \
    "the record opens with its metadata block"
printf 'A title\n\n```yaml\nstatus: proposed\n```\n\nProse.\n' | refuses "a block without a key the layer requires" \
    "an element carries status, carries, requirements and this block has no carries, requirements"
printf 'A title\n\n```yaml\nstatus: nonsense\ncarries: []\nrequirements: []\n```\n\nProse.\n' \
    | refuses "a status the layer does not allow" \
    "status 'nonsense' is not one a element carries: proposed, partial, built, superseded, withdrawn"
printf 'A title\n\n```yaml\nstatus: proposed\nfrom: []\nto: []\nmoves: []\nadr: ADR-0001\n```\n\nProse.\n' \
    | refuses "a move carrying a part's status" \
    "status 'proposed' is not one a move carries: planned, moving, done, abandoned" M
AFTER=$(cksum < arch/00-elements.md)
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-ARCH-1005 — a refused call wrote into the layer"; exit 1; }

# A project that keeps no layer: there is nothing to write into, and saying so
# is the whole answer.
mkdir -p bare/specs
cp -R srs-dd bare/
( cd bare || exit 9
  printf 'A title\n\n```yaml\nstatus: proposed\ncarries: []\nrequirements: []\n```\n\nProse.\n' \
    | ./srs-dd/spec arch --add E > $WORK/arch-write.log 2>&1 && exit 1
  grep -qF "spec arch: this project keeps no architecture layer" $WORK/arch-write.log || exit 1
) || { echo "FAIL FR-ARCH-1005 — a project with no layer was not refused with the reason"; cat $WORK/arch-write.log; exit 1; }
rm -rf bare
# srs-end: FR-ARCH-1005

cd - >/dev/null
rm -rf "$LAB"
echo "arch-write-smoke: each kind of record takes the next free number of its kind, and seven calls are refused"
