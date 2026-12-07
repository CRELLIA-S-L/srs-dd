#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Replacing a section of a prose document: the body of the section named is
# the text the call carried, whatever else the document holds stays where it
# stood, the heading is taken as the document spells it — which is the
# project's own word and not a list this operation carries — a body carrying
# an example in a fenced block is replaced like any other, with the line
# inside the fence that looks like a heading read as none, and the answer
# names the document and the section rather than the file they stand in.
#
# Eight refusals leave the document byte for byte: a heading the document
# does not carry, said with the headings this operation would write rather
# than every heading there is; a document carrying none of those, said with
# why each of its own is not one; a word that is neither a record's
# identifier nor a document of this specification; nothing on the standard
# input; a section that holds other sections, where a body replaced would
# take them with it; a section whose body holds a table an operation of its
# own writes; the constitution, whose sections are records; and a document
# the project does not carry.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-rewrite-prose
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
HELD=specs/01-introduction.md

writes() {
    if ! ./srs-dd/spec rewrite "${@:2}" > $WORK/rewrite-prose.log 2>&1; then
        echo "FAIL FR-SPEC-290 — $1 was refused"; cat $WORK/rewrite-prose.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused seven calls for
# one reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec rewrite "${@:3}" > $WORK/rewrite-prose.log 2>&1; then
        echo "FAIL FR-SPEC-290 — $1 was written rather than refused"; cat $WORK/rewrite-prose.log; exit 1
    fi
    grep -qF "spec rewrite: $2" $WORK/rewrite-prose.log \
        || { echo "FAIL FR-SPEC-290 — $1 was refused in other words than its own"; cat $WORK/rewrite-prose.log; exit 1; }
}

# verifies: FR-SPEC-290
# A section in the middle: more than one paragraph survives, and the sections
# on either side of it stay as they were.
writes "a section in the middle" introduction "1.2 Scope" <<'TEXT'
What this project covers, and what it leaves to the people around it.

A second paragraph, which is part of the body.
TEXT
grep -qF "introduction — 1.2 Scope rewritten" $WORK/rewrite-prose.log \
    || { echo "FAIL FR-SPEC-290 — the answer does not name the document and the section"
         cat $WORK/rewrite-prose.log; exit 1; }
# The document and the section, not the file of the specification.
absent "01-introduction" $WORK/rewrite-prose.log
python3 - <<'PY'
import sys

held = open("specs/01-introduction.md", encoding="utf-8").read()
for owed in ("# §1. Introduction", "## 1.1 Purpose", "## 1.2 Scope", "## 1.3 Audience",
             "What this project covers, and what it leaves to the people around it.",
             "A second paragraph, which is part of the body."):
    if owed not in held:
        sys.exit("FAIL FR-SPEC-290 - the write lost %r:\n%s" % (owed, held))
if "What is inside the system boundary" in held:
    sys.exit("FAIL FR-SPEC-290 - the body the starter carried is still there:\n%s" % held)
if "Who reads this specification" not in held:
    sys.exit("FAIL FR-SPEC-290 - the section after it lost its body:\n%s" % held)
PY

# The last section of a document: its body ends at the end of the file, and
# nothing of the old one is left under the new.
writes "the last section" introduction "1.3 Audience" <<'TEXT'
Whoever maintains it, and whatever agent they work through.
TEXT
absent "Who reads this specification" "$HELD"
grep -qF "Whoever maintains it, and whatever agent they work through." "$HELD" \
    || { echo "FAIL FR-SPEC-290 — the last section was not replaced"; cat "$HELD"; exit 1; }

# Another document of the set, and a heading in the project's own words
# rather than in any this operation carries.
cat > specs/02-overview.md <<'MD'
# §2. Общее описание

## 2.1 Место продукта

Старое место.

## 2.2 Классы пользователей

Старые классы.
MD
writes "a heading the project worded itself" overview "2.1 Место продукта" <<'TEXT'
Новое место продукта, одной строкой.
TEXT
grep -qF "Новое место продукта, одной строкой." specs/02-overview.md \
    || { echo "FAIL FR-SPEC-290 — a heading in the project's own words was not found"
         cat specs/02-overview.md; exit 1; }
grep -qF "Старые классы." specs/02-overview.md \
    || { echo "FAIL FR-SPEC-290 — the section beside it lost its body"; cat specs/02-overview.md; exit 1; }

# A record is still addressed by its identifier through the same operation.
writes "a record's statement" FR-CORE-010 statement <<'TEXT'
The system **shall** carry the thing.
TEXT
grep -qF "FR-CORE-010 — statement rewritten" $WORK/rewrite-prose.log \
    || { echo "FAIL FR-SPEC-290 — a record is no longer rewritten by this operation"
         cat $WORK/rewrite-prose.log; exit 1; }

# Every refusal, with the document left byte for byte.
BEFORE=$(cksum < "$HELD")
refuses "a heading the document does not carry" \
    "no section 'Scope' of the introduction — it carries 1.1 Purpose, 1.2 Scope, 1.3 Audience" \
    introduction "Scope" <<'TEXT'
Something.
TEXT
refuses "a word that is neither a record nor a document" \
    "intro is neither a record's identifier nor a prose document of this specification" \
    intro "1.2 Scope" <<'TEXT'
Something.
TEXT
# --- verifies: IF-SPEC-040 — which words are a record's identifier is the area
# --- grammar this specification declares, and this operation reads it rather
# --- than spelling it again: an area joining its words with a single
# --- underscore is one, a doubled underscore is not, and a digit inside an
# --- area is allowed and so was refused by a second spelling of the rule.
refuses "an area the grammar does not allow" \
    "FR-A__B-010 is neither a record's identifier nor a prose document of this specification" \
    FR-A__B-010 "1.2 Scope" <<'TEXT'
Something.
TEXT
# The text goes in on the standard input, as every other call of this suite
# sends it: the operation reads what it is to write before it resolves the
# identifier, so a call carrying nothing waits on a stream nobody will close,
# and a check that waits on its own standard input hangs whatever runs it from
# a terminal rather than failing.
rc=0
printf 'Something.\n' | ./srs-dd/spec rewrite FR-V2-010 "1.2 Scope" > $WORK/rewrite-prose.log 2>&1 || rc=$?
[ "$rc" = 2 ] \
    || { echo "FAIL IF-SPEC-040 — a record this project does not hold was written"
         cat $WORK/rewrite-prose.log; exit 1; }
grep -qF "spec rewrite: no record FR-V2-010" $WORK/rewrite-prose.log \
    || { echo "FAIL IF-SPEC-040 — the refusal does not name the record it could not find"
         cat $WORK/rewrite-prose.log; exit 1; }
absent "neither a record's identifier" $WORK/rewrite-prose.log
echo "rewrite-prose-smoke: which words name a record is the declared area grammar"
# srs-end: IF-SPEC-040
printf '' | refuses "nothing on the standard input" \
    "nothing on the standard input: a section of no characters is not a rewriting but a deletion" \
    introduction "1.2 Scope"
refuses "a section that holds other sections" \
    "§1. Introduction of the introduction holds the sections 1.1 Purpose, 1.2 Scope, 1.3 Audience" \
    introduction "§1. Introduction" <<'TEXT'
Something.
TEXT
AFTER=$(cksum < "$HELD")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-290 — a refused call wrote into the document"; exit 1; }

# A body an operation of its own writes: the table of a document, and a
# record standing in its own metadata block.
cat > specs/50-verification.md <<'MD'
# Verification

## The suites

| Check | What it covers |
|---|---|
| `tests/thing.sh` | the thing |

## Known gaps

Nothing yet.
MD
refuses "a section whose body holds a table" \
    "The suites of the verification holds a table, which the operation that writes its rows writes" \
    verification "The suites" <<'TEXT'
Something.
TEXT
# A body of prose carrying an example in a fenced block is this operation's:
# a fence is not a record, and a record is addressed by its identifier or
# stands in a document this operation does not accept.
cat > specs/00-glossary.md <<'MD'
# Glossary

## How a term is written

The call that writes one:

```
## This line only looks like a heading
spec define TERM --means "what it means"
```

## What a meaning says

A sentence of its own.
MD
writes "a section whose body carries a fenced example" \
    glossary "How a term is written" <<'TEXT'
Plain prose, and the example that stood here went with the body it stood in.
TEXT
grep -qF "Plain prose, and the example that stood here went" specs/00-glossary.md \
    || { echo "FAIL FR-SPEC-290 — a body carrying a fenced example was not replaced"
         cat specs/00-glossary.md; exit 1; }
# A line inside a fence is no heading, so the body ended at the section after
# it and not at the example: the whole block went, and that section stayed.
absent "spec define TERM" specs/00-glossary.md
grep -qF "A sentence of its own." specs/00-glossary.md \
    || { echo "FAIL FR-SPEC-290 — the section after a fenced example lost its body"
         cat specs/00-glossary.md; exit 1; }
# The constitution is no document of this set: its sections are articles,
# which are records, and the operation that writes one writes them. The
# refusal names the four documents there are, so a caller is told the set
# rather than left to guess which word it was.
refuses "the constitution, whose sections are records" \
    "constitution is neither a record's identifier nor a prose document of this specification \
(glossary, introduction, overview, verification)" \
    constitution "ART-010 — The only one" <<'TEXT'
Something.
TEXT
# A document whose every section an operation of its own writes: the listing
# has nothing to offer, so it says why rather than naming what it would
# refuse next.
cat > specs/00-glossary.md <<'MD'
# Glossary

| Term | Meaning |
|---|---|
| Thing | What the thing is |
MD
refuses "a document carrying no section this operation writes" \
    "no section 'Terms' of the glossary — it carries no section this operation writes: \
Glossary holds a table, which the operation that writes its rows writes" \
    glossary "Terms" <<'TEXT'
Something.
TEXT
rm specs/00-glossary.md
refuses "a document the project does not carry" "this project carries no glossary" \
    glossary "How a term is written" <<'TEXT'
Something.
TEXT
# srs-end: FR-SPEC-290

cd - >/dev/null
rm -rf "$LAB"
echo "rewrite-prose-smoke: a section of a prose document is replaced by the heading the document spells, and eight calls are refused"
