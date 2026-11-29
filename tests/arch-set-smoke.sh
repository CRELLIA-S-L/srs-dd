#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing one field of one record of the architecture layer, addressed by its
# identifier: a status flipped from proposed to built, a list field rewritten
# in the inline form the layer's blocks use, a field holding an identifier of
# the layer rather than of the specification, a key the record did not carry
# appended to its block, the title written into the heading that names it, a
# move's own status taken where a part's is not, and a key of a form, which is
# the third kind the layer holds. The record the call named is what the answer
# names, and every other record of the layer stands byte for byte as it did.
# Seven refusals leave the layer as it was: an identifier no record of the
# layer carries, a field the layer declares for no kind, a field of another
# kind, a status outside the set that kind allows, a part's status on a move, a
# title of no characters, and a heading standing under no kind the layer
# writes.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-arch-set
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch yes --ci none >/dev/null
cd "$LAB" || exit 9

adds() {
    ./srs-dd/spec arch --add "$1" > $WORK/arch-set.log 2>&1 \
        || { echo "FAIL FR-ARCH-1025 — the fixture could not write a $1"; cat $WORK/arch-set.log; exit 1; }
}
writes() {
    if ! ./srs-dd/spec set "$1" "$2" > $WORK/arch-set.log 2>&1; then
        echo "FAIL FR-ARCH-1025 — $1 $2 was refused"; cat $WORK/arch-set.log; exit 1
    fi
    grep -qF "$1 — ${2%%=*} set" $WORK/arch-set.log \
        || { echo "FAIL FR-ARCH-1025 — the write of $2 answered in other words"; cat $WORK/arch-set.log; exit 1; }
}
# Each refusal says which of them it is: a run that refused seven calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec set "$2" "$3" > $WORK/arch-set.log 2>&1; then
        echo "FAIL FR-ARCH-1025 — $1 was written rather than refused"; cat $WORK/arch-set.log; exit 1
    fi
    grep -qF "spec set: $4" $WORK/arch-set.log \
        || { echo "FAIL FR-ARCH-1025 — $1 was refused in other words than its own"; cat $WORK/arch-set.log; exit 1; }
}

adds E <<'BLOCK'
The thing that greets

```yaml
status: proposed
carries: [src/greeting.py]
requirements: [FR-CORE-010]
```

Greets whoever opens the application for the first time.

**Rationale.** Its own part because the greeting is the one thing a first launch owes.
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

# verifies: FR-ARCH-1025
# The status a part carries, which is the field the layer's own procedure asks
# a person for most often.
NEIGHBOUR=$(cksum < arch/10-moves.md)
writes E-010 status=built
grep -qF "status: built" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — the status was not written"; cat arch/00-elements.md; exit 1; }
# The record the caller addressed, not the file of the layer it stands in.
absent "00-elements" $WORK/arch-set.log
# The record beside it, and the file of another kind, stand as they stood.
grep -qF "status: proposed" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — the part beside it lost its own status"; cat arch/00-elements.md; exit 1; }
[ "$NEIGHBOUR" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1025 — a write into one file reached another"; exit 1; }

# A list field, in the inline form the layer's own blocks are written in.
writes E-010 carries=src/greeting.py,src/welcome.py
grep -qF "carries: [src/greeting.py, src/welcome.py]" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — a list field was not written as the format writes one"; cat arch/00-elements.md; exit 1; }

# A field holding an identifier of the layer rather than of the specification:
# a part leans on a part, and judging that name by the specification's grammar
# is what would refuse it.
writes E-010 depends_on=E-020
grep -qF "depends_on: [E-020]" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — a part was not allowed to lean on a part"; cat arch/00-elements.md; exit 1; }

# A key the record did not carry: the block gains the line and keeps the rest.
writes E-010 "interface=a greeting shown once"
grep -qF "interface: a greeting shown once" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — a key the record lacked was not added"; cat arch/00-elements.md; exit 1; }
grep -qF "requirements: [FR-CORE-010]" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — adding a key rewrote the ones already there"; cat arch/00-elements.md; exit 1; }

# The one field that lives in the heading rather than in the block.
writes E-010 "title=The thing that welcomes"
grep -qF "### E-010 — The thing that welcomes" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — the title was not written into the heading"; cat arch/00-elements.md; exit 1; }
absent "The thing that greets" arch/00-elements.md

# The prose of the record is none of this operation's business.
grep -qF "Greets whoever opens the application for the first time." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1025 — a field write reached the record's prose"; cat arch/00-elements.md; exit 1; }

# A move takes its own statuses, which are not a part's.
writes M-010 status=done
grep -qF "status: done" arch/10-moves.md \
    || { echo "FAIL FR-ARCH-1025 — a move's own status was not written"; cat arch/10-moves.md; exit 1; }

# The third kind the layer holds, by a key neither of the two above has: a
# form keeps what it is inside and the symbols it names, so a suite that
# writes a part's field and a move's says nothing about one.
writes S-010 "names=Query,Index"
grep -qF "names: [Query, Index]" arch/20-shapes.md \
    || { echo "FAIL FR-ARCH-1025 — a field of a form was not written"; cat arch/20-shapes.md; exit 1; }
grep -qF "inside: E-010" arch/20-shapes.md \
    || { echo "FAIL FR-ARCH-1025 — writing a form's field rewrote the keys already there"; cat arch/20-shapes.md; exit 1; }

# What the write is for: the layer's checker reads what was written without a
# word about the form, in the mode a target's gate runs.
./srs-dd/spec arch --strict > $WORK/arch-set.check 2>&1 || true
absent "cannot be read" $WORK/arch-set.check
absent "identifier does not match" $WORK/arch-set.check
absent "required key" $WORK/arch-set.check

# Every refusal, with the layer left byte for byte.
MOVES=$(cksum < arch/10-moves.md)
SHAPES=$(cksum < arch/20-shapes.md)
BEFORE=$(cksum < arch/00-elements.md)
refuses "an identifier no record of the layer carries" E-990 status=built "no record E-990"
refuses "a field the layer declares for no kind" E-010 nonsense=1 \
    "no field nonsense of an element"
refuses "a field of another kind of record" E-010 inside=E-020 \
    "no field inside of an element"
refuses "a status outside the set a part takes" E-010 status=implemented \
    "status 'implemented' is not one of"
refuses "a part's status on a move" M-010 status=built \
    "status 'built' is not one of"
refuses "a title of no characters" E-010 title= \
    "title would be empty"
# Compared here rather than after the heading appended below: that append
# changes the file itself, so a reading taken past it answers for the one
# refusal after it and for none of the six before.
[ "$BEFORE" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1025 — a refused call wrote into the layer"; exit 1; }
# A heading that meant to be a record and failed: the layer's own reading
# keeps it so its identifier rule can report it, and no kind of record is
# written under that letter.
printf '\n### X-010 — A heading that meant to be a record\n\n```yaml\nstatus: proposed\n```\n\nProse.\n' \
    >> arch/00-elements.md
APPENDED=$(cksum < arch/00-elements.md)
refuses "a heading under no kind the layer writes" X-010 status=built "no record X-010"
[ "$APPENDED" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1025 — the refusal of a heading under no kind wrote into the layer"; exit 1; }
[ "$MOVES" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1025 — a refused call wrote into the moves"; exit 1; }
[ "$SHAPES" = "$(cksum < arch/20-shapes.md)" ] \
    || { echo "FAIL FR-ARCH-1025 — a refused call wrote into the forms"; exit 1; }
# srs-end: FR-ARCH-1025

cd - >/dev/null
rm -rf "$LAB"
echo "arch-set-smoke: a field of a record of the layer is written by identifier, and seven calls are refused"
