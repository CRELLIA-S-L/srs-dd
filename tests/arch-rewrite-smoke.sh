#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Replacing one part of what a record of the architecture layer says: the
# sentence a part is responsible for, the reasons under it — opened with the
# marker the project declares, which the caller never writes — the reasons
# written into a record that carried none, and the same parts of a move and of
# a form, which are the other two kinds the layer holds.
# Everything else stands: the other part, the metadata block, the heading, and
# every record around it.
# Five refusals leave the layer as it was: a part the layer declares for no
# kind, a part of another kind of record, nothing on the standard input, an
# identifier no record of the layer carries, and a heading standing under no
# kind the layer words prose for.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-arch-rewrite
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch yes --ci none >/dev/null
cd "$LAB" || exit 9

adds() {
    ./srs-dd/spec arch --add "$1" > $WORK/arch-rewrite.log 2>&1 \
        || { echo "FAIL FR-ARCH-1015 — the fixture could not write a $1"; cat $WORK/arch-rewrite.log; exit 1; }
}
writes() {
    if ! ./srs-dd/spec rewrite "$1" "$2" > $WORK/arch-rewrite.log 2>&1; then
        echo "FAIL FR-ARCH-1015 — the $2 of $1 was refused"; cat $WORK/arch-rewrite.log; exit 1
    fi
    grep -qF "$1 — $2 rewritten" $WORK/arch-rewrite.log \
        || { echo "FAIL FR-ARCH-1015 — the rewriting answered in other words"; cat $WORK/arch-rewrite.log; exit 1; }
}
# Each refusal says which of them it is: a run that refused five calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec rewrite "$2" "$3" > $WORK/arch-rewrite.log 2>&1; then
        echo "FAIL FR-ARCH-1015 — $1 was written rather than refused"; cat $WORK/arch-rewrite.log; exit 1
    fi
    grep -qF "spec rewrite: $4" $WORK/arch-rewrite.log \
        || { echo "FAIL FR-ARCH-1015 — $1 was refused in other words than its own"; cat $WORK/arch-rewrite.log; exit 1; }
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

# verifies: FR-ARCH-1015
# What the part is responsible for, which is the sentence the whole layer is
# read through.
writes E-010 statement <<'TEXT'
Shows the first screen, and nothing else of the application.
TEXT
grep -qF "Shows the first screen, and nothing else of the application." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — the statement was not written"; cat arch/00-elements.md; exit 1; }
absent "Greets whoever opens the application" arch/00-elements.md
# The record the caller addressed, not the file of the layer it stands in.
absent "00-elements" $WORK/arch-rewrite.log
# The other part, the block and the heading stand as they stood.
grep -qF "**Rationale.** Its own part because the greeting is the one thing a first launch owes." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — rewriting one part reached the other"; cat arch/00-elements.md; exit 1; }
grep -qF "carries: [src/greeting.py]" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — rewriting the prose reached the metadata block"; cat arch/00-elements.md; exit 1; }
grep -qF "### E-010 — The thing that greets" arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — rewriting the prose reached the heading"; cat arch/00-elements.md; exit 1; }
# And the record beside it is untouched.
grep -qF "Remembers that the greeting was shown." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — the record beside it lost its own prose"; cat arch/00-elements.md; exit 1; }

# The reasons under it, opened with the marker the project declares: the
# caller writes the paragraph and never the word.
writes E-010 rationale <<'TEXT'
Split from the shell because the first screen is shown once and the shell every time.

Two paragraphs, to prove the second arrives as it was written.
TEXT
grep -qF "**Rationale.** Split from the shell because the first screen is shown once and the shell every time." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — the rationale was not written under its own marker"; cat arch/00-elements.md; exit 1; }
grep -qF "Two paragraphs, to prove the second arrives as it was written." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — the paragraphs after the first did not survive"; cat arch/00-elements.md; exit 1; }
absent "Its own part because the greeting" arch/00-elements.md
# The marker is written once, not once per call.
[ "$(grep -c 'Rationale' arch/00-elements.md)" = 1 ] \
    || { echo "FAIL FR-ARCH-1015 — the marker was written more than once"; cat arch/00-elements.md; exit 1; }
grep -qF "Shows the first screen, and nothing else of the application." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — writing the rationale reached the statement"; cat arch/00-elements.md; exit 1; }

# A record that carried no reasons at all gains them where a reader expects.
writes E-020 rationale <<'TEXT'
Kept apart so that what has been shown outlives the screen that showed it.
TEXT
grep -qF "**Rationale.** Kept apart so that what has been shown outlives the screen that showed it." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — a record carrying no rationale was not given one"; cat arch/00-elements.md; exit 1; }
grep -qF "Remembers that the greeting was shown." arch/00-elements.md \
    || { echo "FAIL FR-ARCH-1015 — writing a rationale took the statement with it"; cat arch/00-elements.md; exit 1; }

# The other kinds the layer holds are rewritten by the same two names.
writes M-010 statement <<'TEXT'
Hands the first screen to a part of its own, so the shell owns neither.
TEXT
grep -qF "Hands the first screen to a part of its own, so the shell owns neither." arch/10-moves.md \
    || { echo "FAIL FR-ARCH-1015 — a move's own statement was not written"; cat arch/10-moves.md; exit 1; }

# The third kind the layer holds: a form is cut into the same two parts and
# is reached by the same two names, which a suite over a part and a move
# leaves unasserted.
writes S-010 statement <<'TEXT'
What a caller may ask of the part it is inside, and nothing it may change.
TEXT
grep -qF "What a caller may ask of the part it is inside, and nothing it may change." arch/20-shapes.md \
    || { echo "FAIL FR-ARCH-1015 — a form's own statement was not written"; cat arch/20-shapes.md; exit 1; }
grep -qF "inside: E-010" arch/20-shapes.md \
    || { echo "FAIL FR-ARCH-1015 — rewriting a form's prose reached its metadata block"; cat arch/20-shapes.md; exit 1; }

# What the write is for: the layer's checker reads what was written without a
# word about the form, in the mode a target's gate runs.
./srs-dd/spec arch --strict > $WORK/arch-rewrite.check 2>&1 || true
absent "cannot be read" $WORK/arch-rewrite.check
absent "required key" $WORK/arch-rewrite.check

# Every refusal, with the layer left byte for byte.
BEFORE=$(cksum < arch/00-elements.md)
MOVES=$(cksum < arch/10-moves.md)
SHAPES=$(cksum < arch/20-shapes.md)
printf 'Prose.\n' | refuses "a part the layer declares for no kind" E-010 interface \
    "no part interface of an element — the format declares statement, rationale"
printf 'Prose.\n' | refuses "a part of another kind of record" E-010 decision \
    "no part decision of an element — the format declares statement, rationale"
printf '' | refuses "a call with nothing on the standard input" E-010 statement \
    "nothing on the standard input"
printf 'Prose.\n' | refuses "an identifier no record of the layer carries" E-990 statement \
    "no record E-990"
# Compared here rather than after the heading appended below: that append
# changes the file itself, so a reading taken past it answers for the one
# refusal after it and for none of the four before.
[ "$BEFORE" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1015 — a refused call wrote into the layer"; exit 1; }
# A heading that meant to be a record and failed: the layer's own reading
# keeps it so its identifier rule can report it, and no kind of record words
# its prose under that letter.
printf '\n### X-010 — A heading that meant to be a record\n\n```yaml\nstatus: proposed\n```\n\nProse.\n' \
    >> arch/00-elements.md
APPENDED=$(cksum < arch/00-elements.md)
printf 'Prose.\n' | refuses "a heading under no kind the layer writes" X-010 statement "no record X-010"
[ "$APPENDED" = "$(cksum < arch/00-elements.md)" ] \
    || { echo "FAIL FR-ARCH-1015 — the refusal of a heading under no kind wrote into the layer"; exit 1; }
[ "$MOVES" = "$(cksum < arch/10-moves.md)" ] \
    || { echo "FAIL FR-ARCH-1015 — a refused call wrote into the moves"; exit 1; }
[ "$SHAPES" = "$(cksum < arch/20-shapes.md)" ] \
    || { echo "FAIL FR-ARCH-1015 — a refused call wrote into the forms"; exit 1; }
# srs-end: FR-ARCH-1015

cd - >/dev/null
rm -rf "$LAB"
echo "arch-rewrite-smoke: a part of what a record of the layer says is replaced by identifier, and five calls are refused"
