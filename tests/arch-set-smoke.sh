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

# verifies: FR-VIEW-530
# A record of the layer read by its identifier, through the reading that
# prints a record rather than through the layer's own citation, which gives
# one line and no fields. The fields are the ones the layer declares for that
# kind, so nothing of them is spelled a second time in the reading, and a
# field the record carries nothing for stands there as absent, as it does for
# a requirement.
./srs-dd/spec show E-010 > $WORK/arch-set.log 2>&1 \
    || { echo "FAIL FR-VIEW-530 — a record of the layer was not read by its identifier"; cat $WORK/arch-set.log; exit 1; }
python3 - <<'FORM'
import os as _os
import sys

WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
lines = open(WORK + "/arch-set.log", encoding="utf-8").read().split("\n")
if lines[0] != "E-010:":
    sys.exit("FAIL FR-VIEW-530 - the identifier does not key the block:\n%s" % "\n".join(lines))
fields = [line[2:].split(":", 1)[0] for line in lines[1:]
          if line.startswith("  ") and not line.startswith("    ") and ":" in line]
# Title and status, then what it obliges and why, then the keys the layer
# declares for a part, in the order it declares them: the shape a reader of a
# requirement already knows, over this kind's own fields. The prose is cut on
# the marker the project declares, so the rationale is its own field and not
# the tail of the statement.
owed = ["title", "status", "statement", "rationale", "carries", "requirements",
        "depends_on", "interface", "protects", "units", "decisions", "superseded_by"]
if fields != owed:
    sys.exit("FAIL FR-VIEW-530 - the fields of a part are not the layer's, in the layer's order:\n%s" % fields)
# Inline, and each identifier carrying what the reading says beside one,
# which is the form every field of identifiers is written in.
if not any(line.startswith("  requirements: [FR-CORE-010]") for line in lines):
    sys.exit("FAIL FR-VIEW-530 - a field of identifiers is not printed as one:\n%s" % "\n".join(lines))
if "  carries:" not in lines or "    - src/greeting.py" not in lines:
    sys.exit("FAIL FR-VIEW-530 - a field of paths is not printed as one:\n%s" % "\n".join(lines))
if not any(line.startswith("  rationale: |") for line in lines):
    sys.exit("FAIL FR-VIEW-530 - the prose was not cut on the marker:\n%s" % "\n".join(lines))
if any("Rationale" in line for line in lines):
    sys.exit("FAIL FR-VIEW-530 - the marker was printed as part of what it opens:\n%s" % "\n".join(lines))
if "  protects: N/A" not in lines:
    sys.exit("FAIL FR-VIEW-530 - a field the record carries nothing for was not printed absent:\n%s" % "\n".join(lines))
# What the reading says beside a field of identifiers is said of the records
# it keeps statuses for and of nothing else. A part leaning on a part names a
# record of the layer, which this reading does not index, and the symbols a
# form declares are not identifiers at all: calling either unknown is the
# words a requirement number nobody wrote gets.
if "  depends_on: [E-020]" not in lines:
    sys.exit("FAIL FR-VIEW-530 - the reading says something beside a part it does not index:\n%s" % "\n".join(lines))
FORM
# The refusal is in the layer's own word for its records, which is the word
# its citation refuses in.
rc=0
./srs-dd/spec show E-404 > $WORK/arch-set.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-VIEW-530 — a record the layer does not hold was answered"; exit 1; }
grep -qF "no element E-404" $WORK/arch-set.log \
    || { echo "FAIL FR-VIEW-530 — the refusal does not name the kind the identifier is of"; cat $WORK/arch-set.log; exit 1; }
echo "arch-set-smoke: a record of the layer is read by its identifier, in the form every record is printed in"
# srs-end: FR-VIEW-530

# --- verifies: FR-VIEW-450 — a field this reading computes from a requirement's
# --- own fields comes back absent for a record that carries no such fields,
# --- rather than as a refusal or a traceback: the answer costs one call
# --- whatever the kind of the identifier in it.
./srs-dd/spec show E-010 --fields where > $WORK/arch-set.log 2>&1 \
    || { echo "FAIL FR-VIEW-450 — a record of the layer was not answered for the places it is realized"; cat $WORK/arch-set.log; exit 1; }
grep -q "^  where: N/A$" $WORK/arch-set.log \
    || { echo "FAIL FR-VIEW-450 — the places of a record of the layer did not come back absent"; cat $WORK/arch-set.log; exit 1; }
./srs-dd/spec show E-010 --where > $WORK/arch-set.log 2>&1 \
    || { echo "FAIL FR-VIEW-450 — a record of the layer was not answered under the flag"; cat $WORK/arch-set.log; exit 1; }
grep -q "^  where: N/A$" $WORK/arch-set.log \
    || { echo "FAIL FR-VIEW-450 — the flag did not answer with the field absent"; cat $WORK/arch-set.log; exit 1; }
echo "arch-set-smoke: the places a record of the layer is realized come back absent"
# srs-end: FR-VIEW-450

cd - >/dev/null
rm -rf "$LAB"
echo "arch-set-smoke: a field of a record of the layer is written by identifier, and seven calls are refused"
