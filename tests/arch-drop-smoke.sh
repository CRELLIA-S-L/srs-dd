#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Deleting a record of the architecture layer whole, addressed by its
# identifier: a part no commit of the project carries goes out of the file of
# the layer it stood in with its heading, its block and its prose, the records
# around it byte for byte and no gap where it stood, and a move and a form go
# the same way — all three kinds the layer holds, by the one verb. The record
# the call named is what the answer names, the files of the other kinds are
# untouched, and the layer's own checker reads what is left.
# The heading of the record is the test and not the number: an identifier
# standing in a record of the specification that a commit carries is not that
# record of the layer, and a project outside git has published nothing.
# Three refusals leave the layer as it was: a record the history holds, which
# the layer cancels instead; an identifier no record of the layer carries; and
# a heading standing under no kind the layer writes.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-arch-drop
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch yes --ci none >/dev/null
cd "$LAB" || exit 9

adds() {
    ./srs-dd/spec arch --add "$1" > $WORK/arch-drop.log 2>&1 \
        || { echo "FAIL FR-ARCH-1035 — the fixture could not write a $1"; cat $WORK/arch-drop.log; exit 1; }
}
deletes() {
    if ! ./srs-dd/spec drop "$1" > $WORK/arch-drop.log 2>&1; then
        echo "FAIL FR-ARCH-1035 — $1 was refused"; cat $WORK/arch-drop.log; exit 1
    fi
    grep -qF "$1 deleted" $WORK/arch-drop.log \
        || { echo "FAIL FR-ARCH-1035 — the deletion of $1 answered in other words"; cat $WORK/arch-drop.log; exit 1; }
}
# Each refusal says which of them it is: a run that refused three calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec drop "$2" > $WORK/arch-drop.log 2>&1; then
        echo "FAIL FR-ARCH-1035 — $1 was deleted rather than refused"; cat $WORK/arch-drop.log; exit 1
    fi
    grep -qF "spec drop: $3" $WORK/arch-drop.log \
        || { echo "FAIL FR-ARCH-1035 — $1 was refused in other words than its own"; cat $WORK/arch-drop.log; exit 1; }
}

adds E <<'BLOCK'
The thing that greets

```yaml
status: proposed
carries: [src/greeting.py]
requirements: [FR-CORE-010]
```

Greets whoever opens the application for the first time.
BLOCK
adds E <<'BLOCK'
The thing that remembers

```yaml
status: proposed
carries: [src/memory.py]
requirements: [FR-CORE-010]
```

Remembers that the greeting was shown.
BLOCK

# The history carries the two records above and a decision whose prose names a
# number the layer has not reached yet. What publishes a record of this layer
# is its own heading in the layer's own files, so that decision publishes
# nothing and `E-030` is deleted below.
printf '%s' 'A decision the history carries

It names E-030, which is no record of the layer yet.

## Context

The lab wrote it.

## Decision

The number of a record is not the record.
' | ./srs-dd/spec decide --status accepted > $WORK/arch-drop.log 2>&1 \
    || { echo "FAIL FR-ARCH-1035 — the fixture could not write a decision"; cat $WORK/arch-drop.log; exit 1; }
git init -q .
git add -A
git -c user.email=ci@example.com -c user.name=CI commit -qm published >/dev/null

adds E <<'BLOCK'
The thing nobody has seen

```yaml
status: proposed
carries: [src/unseen.py]
requirements: [FR-CORE-010]
```

Stands in the wrong place, and was written there by mistake.

**Rationale.** Its own part, until somebody read the file.
BLOCK
adds E <<'BLOCK'
The thing that stands after it

```yaml
status: proposed
carries: [src/after.py]
requirements: [FR-CORE-010]
```

Stands where the record above it stood, once that one is gone.
BLOCK
adds M <<'BLOCK'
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
adds S <<'BLOCK'
A query over the index

```yaml
status: proposed
inside: E-010
requirements: [FR-CORE-010]
```

What a caller may ask of the part it is inside.
BLOCK

# verifies: FR-ARCH-1035
# A part no commit carries, standing between two records that stay: the whole
# of it goes and the file closes over it.
MOVES=$(cksum < arch/10-moves.md)
deletes E-030
# The record the caller addressed, not the file of the layer it stood in.
absent "00-elements" $WORK/arch-drop.log
absent "The thing nobody has seen" arch/00-elements.md
absent "src/unseen.py" arch/00-elements.md
absent "until somebody read the file" arch/00-elements.md
absent "E-030" arch/00-elements.md
# The records on either side of it, and the file of another kind.
for kept in "### E-020 — The thing that remembers" "### E-040 — The thing that stands after it" \
            "Remembers that the greeting was shown." "carries: [src/after.py]"; do
    grep -qF "$kept" arch/00-elements.md \
        || { echo "FAIL FR-ARCH-1035 — deleting a record took $kept with it"; cat arch/00-elements.md; exit 1; }
done
[ "$MOVES" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — deleting a part reached the file of another kind"; exit 1; }
# No gap where it stood: the blank line above the record it followed stays and
# the ones under the record go with it.
python3 - <<'PY' || exit 1
import sys
text = open("arch/00-elements.md", encoding="utf-8").read()
if "\n\n\n" in text:
    sys.exit("FAIL FR-ARCH-1035 — a gap was left where the record stood")
PY

# A move is reached by the same operation and the same identifier.
ELEMENTS=$(cksum < arch/00-elements.md)
deletes M-010
absent "The greeting moves out of the shell" arch/10-moves.md
[ "$ELEMENTS" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — deleting a move reached the file of the parts"; exit 1; }

# The third kind the layer holds, which the two above do not stand in for: a
# form is numbered by its own kind and keeps keys neither of them has, so a
# suite that deletes a part and a move says nothing about one.
ELEMENTS=$(cksum < arch/00-elements.md)
MOVES=$(cksum < arch/10-moves.md)
deletes S-010
absent "A query over the index" arch/20-shapes.md
absent "inside: E-010" arch/20-shapes.md
[ "$ELEMENTS" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — deleting a form reached the file of the parts"; exit 1; }
[ "$MOVES" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — deleting a form reached the file of the moves"; exit 1; }

# What the deletion is for: the layer's checker reads what is left without a
# word about the form, in the mode a target's gate runs.
./srs-dd/spec arch --strict > $WORK/arch-drop.check 2>&1 || true
absent "cannot be read" $WORK/arch-drop.check
absent "identifier does not match" $WORK/arch-drop.check
absent "required key" $WORK/arch-drop.check

# Every refusal, with the layer left byte for byte.
MOVES=$(cksum < arch/10-moves.md)
SHAPES=$(cksum < arch/20-shapes.md)
BEFORE=$(cksum < arch/00-elements.md)
refuses "a record the history holds" E-010 \
    "E-010 is in the history of this project"
grep -qF "withdrawn" $WORK/arch-drop.log \
    || { echo "FAIL FR-ARCH-1035 — the refusal does not name the lifecycle the layer keeps"; cat $WORK/arch-drop.log; exit 1; }
refuses "an identifier no record of the layer carries" E-990 "no record E-990"
# Compared here rather than after the heading appended below: that append
# changes the file itself, so a reading taken past it answers for the one
# refusal after it and for neither of the two before.
[ "$BEFORE" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — a refused call wrote into the layer"; exit 1; }
# A heading that meant to be a record and failed: the layer's own reading keeps
# it so its identifier rule can report it, and no kind of record is deleted
# under that letter.
printf '\n### X-010 — A heading that meant to be a record\n\n```yaml\nstatus: proposed\n```\n\nProse.\n' \
    >> arch/00-elements.md
APPENDED=$(cksum < arch/00-elements.md)
refuses "a heading under no kind the layer writes" X-010 "no record X-010"
[ "$APPENDED" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — the refusal of a heading under no kind wrote into the layer"; exit 1; }
[ "$MOVES" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — a refused call wrote into the moves"; exit 1; }
[ "$SHAPES" = "$(cksum < arch/20-shapes.md)" ] \
    || { echo "FAIL FR-ARCH-1035 — a refused call wrote into the forms"; exit 1; }

# A project outside git has published nothing, so even the record its history
# held is deleted once that history is gone.
rm -rf .git
deletes E-010
# srs-end: FR-ARCH-1035

cd - >/dev/null
rm -rf "$LAB"
echo "arch-drop-smoke: a record of each kind the layer holds, no commit carrying it, is deleted whole, and three calls are refused"
