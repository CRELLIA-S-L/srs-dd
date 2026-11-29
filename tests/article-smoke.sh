#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing an article into the constitution a project keeps: it lands under
# the next free number of that file's own sequence, in the shape of the
# heading the last article stands under, with the version raised a minor step
# and the amendment recorded in the place the file's newest dated line holds,
# under the label that line carries — the number, the shape and the label all
# being the project's and none of them this engine's.
#
# Six refusals leave the file byte for byte: a project that keeps no
# constitution, nothing on the standard input, a title with nothing under it,
# a reason of no words, a reason over two lines, and a file carrying no
# version to raise.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-article
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
HELD=specs/constitution.md
TODAY=$(date +%F)

writes() {
    if ! ./srs-dd/spec article "${@:2}" > $WORK/article.log 2>&1; then
        echo "FAIL FR-SPEC-300 — $1 was refused"; cat $WORK/article.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused six calls for one
# reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec article "${@:3}" > $WORK/article.log 2>&1; then
        echo "FAIL FR-SPEC-300 — $1 was written rather than refused"; cat $WORK/article.log; exit 1
    fi
    grep -qF "spec article: $2" $WORK/article.log \
        || { echo "FAIL FR-SPEC-300 — $1 was refused in other words than its own"; cat $WORK/article.log; exit 1; }
}

# verifies: FR-SPEC-300
# The framework ships no constitution, so a project that has written none is
# answered rather than given one.
refuses "a project that keeps no constitution" "this project keeps no constitution.md" \
    --reason "why" <<'TEXT'
A title

A body.
TEXT
[ -e "$HELD" ] && { echo "FAIL FR-SPEC-300 — the refusal wrote a constitution"; exit 1; }

cat > "$HELD" <<'MD'
# Constitution

Standing principles of this project.

- **Version:** 1.2.0
- **Ratified:** 2026-01-01 — adopted from nothing (v1.0.0)
- **Amended:** 2026-05-05 — v1.2.0: ART-020 added

## ART-010 — The first one

What the first one obliges.

## ART-020 — The second one

What the second one obliges.
MD
writes "an article into a sequence of two" --reason "so that a refusal is read once" <<'TEXT'
A refusal says what it refused

A call that writes nothing says which call it was, in one sentence.
TEXT
grep -qF "ART-030 written" $WORK/article.log \
    || { echo "FAIL FR-SPEC-300 — the answer does not name the identifier"; cat $WORK/article.log; exit 1; }
# The identifier alone, not the file it was written into.
absent "constitution" $WORK/article.log
python3 - "$TODAY" <<'PY'
import sys

today = sys.argv[1]
held = open("specs/constitution.md", encoding="utf-8").read()
lines = held.split("\n")
for owed in (
    "## ART-030 — A refusal says what it refused",
    "A call that writes nothing says which call it was, in one sentence.",
    "- **Version:** 1.3.0",
    f"- **Amended:** {today} — v1.3.0: so that a refusal is read once",
    "## ART-010 — The first one",
    "What the second one obliges.",
):
    if owed not in lines:
        sys.exit("FAIL FR-SPEC-300 - the write did not leave %r:\n%s" % (owed, held))
if "- **Version:** 1.2.0" in lines:
    sys.exit("FAIL FR-SPEC-300 - the version was not raised:\n%s" % held)
# The amendment stands where the newest dated line stood, under the label
# that line carries: above the amendment it follows and below the ratification.
order = [lines.index(line) for line in (
    "- **Ratified:** 2026-01-01 — adopted from nothing (v1.0.0)",
    f"- **Amended:** {today} — v1.3.0: so that a refusal is read once",
    "- **Amended:** 2026-05-05 — v1.2.0: ART-020 added",
)]
if order != sorted(order):
    sys.exit("FAIL FR-SPEC-300 - the amendment did not take the place of the newest line:\n%s" % held)
# The article is the last of the sequence, after the one it follows.
if lines.index("## ART-030 — A refusal says what it refused") < lines.index("## ART-020 — The second one"):
    sys.exit("FAIL FR-SPEC-300 - the article was not written after the last of the sequence:\n%s" % held)
PY

# The heading's shape and the language are the project's: a depth of three, a
# colon for a separator and a title in its own words, which the next article
# is written in rather than in the form this engine would have chosen.
cat > "$HELD" <<'MD'
# Конституция

- **Version:** 2.0.0
- **Принята:** 2026-02-02 — принята (v2.0.0)

### ART-100: Простота

Что она обязывает.
MD
writes "an article in the shape the project wrote" --reason "чтобы отказ читался один раз" <<'TEXT'
Отказ говорит, что именно отказано

Вызов, который ничего не записал, называет себя.
TEXT
grep -qF "ART-110 written" $WORK/article.log \
    || { echo "FAIL FR-SPEC-300 — the number did not follow the project's own sequence"
         cat $WORK/article.log; exit 1; }
grep -qF "### ART-110: Отказ говорит, что именно отказано" "$HELD" \
    || { echo "FAIL FR-SPEC-300 — the heading was not written in the shape the project keeps"
         cat "$HELD"; exit 1; }
grep -qF -- "- **Принята:** 2026-02-02 — принята (v2.0.0)" "$HELD" \
    || { echo "FAIL FR-SPEC-300 — the ratification line was lost"; cat "$HELD"; exit 1; }
# A journal of one line is a ratification with nothing amended yet, so the
# amendment goes under it rather than above the day the file was ratified.
python3 - "$TODAY" <<'PY'
import sys

today = sys.argv[1]
held = open("specs/constitution.md", encoding="utf-8").read()
lines = held.split("\n")
amendment = f"- **Принята:** {today} — v2.1.0: чтобы отказ читался один раз"
if amendment not in lines:
    sys.exit("FAIL FR-SPEC-300 - the label of the one line there was not copied:\n%s" % held)
if lines.index(amendment) < lines.index("- **Принята:** 2026-02-02 — принята (v2.0.0)"):
    sys.exit("FAIL FR-SPEC-300 - the amendment stands above the ratification it follows:\n%s" % held)
PY

# A constitution carrying no article yet: the first number of the sequence,
# under a heading of the form the method's own spelling gives.
cat > "$HELD" <<'MD'
# Constitution

- **Version:** 0.1.0
- 2026-03-03 — v0.1.0: opened
MD
writes "the first article of a constitution" --reason "the first principle of this project" <<'TEXT'
Nothing ships that nobody asked for

A capability nothing in the specification obliges is not built.
TEXT
grep -qF "ART-010 written" $WORK/article.log \
    || { echo "FAIL FR-SPEC-300 — the first article did not take the first number"
         cat $WORK/article.log; exit 1; }
grep -qF "## ART-010 — Nothing ships that nobody asked for" "$HELD" \
    || { echo "FAIL FR-SPEC-300 — the first heading was not written in the method's spelling"
         cat "$HELD"; exit 1; }
# A journal line carrying no label is copied as it stands: a line of its own
# and nothing invented to label it.
grep -qF -- "- $TODAY — v0.2.0: the first principle of this project" "$HELD" \
    || { echo "FAIL FR-SPEC-300 — a journal with no label was not written as one"; cat "$HELD"; exit 1; }

# Every refusal leaves the file exactly as it stood.
BEFORE=$(cksum < "$HELD")
refuses "nothing on the standard input" "nothing on the standard input" --reason "why" < /dev/null
refuses "a title with nothing under it" "nothing under the title" --reason "why" <<'TEXT'
A title and no more
TEXT
refuses "a reason of no words" "--reason says nothing" --reason "   " <<'TEXT'
A title

A body.
TEXT
refuses "a reason over two lines" "--reason is one line" --reason "first
second" <<'TEXT'
A title

A body.
TEXT
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-300 — a refused call wrote into the constitution"; exit 1; }

cat > "$HELD" <<'MD'
# Constitution

Standing principles nobody versioned.

## ART-010 — The only one

What it obliges.
MD
BEFORE=$(cksum < "$HELD")
refuses "a file carrying no version" "constitution.md carries no version to raise" \
    --reason "why" <<'TEXT'
A title

A body.
TEXT
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-300 — the file with no version was written into"; exit 1; }
# srs-end: FR-SPEC-300

cd - >/dev/null
rm -rf "$LAB"
echo "article-smoke: an article is written under the project's own next number, with its amendment, and six calls are refused"
