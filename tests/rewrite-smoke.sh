#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Replacing one part of what a record says: the part named is rewritten in
# place, the marker opening it is the operation's and keeps the punctuation
# the record carried, the other part and every record around it are byte for
# byte what they were, a part the record has none of is written where a
# reader expects it, and a question's parts are its own.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-rewrite
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-020 — The one being rewritten

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** say what it said when it was written.

**Rationale.** Because somebody wrote it that way.

### FR-CORE-030 — The neighbour that must not move

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** stand where it stood.

**Rationale.** It is the control.

### FR-CORE-040 — The one with no reasons written down

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** carry no rationale until one is written.
MD

# verifies: FR-SPEC-230
cp specs/10-fr-core.md $WORK/rewrite-before.md
./srs-dd/spec rewrite FR-CORE-020 rationale > $WORK/rewrite.log 2>&1 <<'TEXT'
Because the first reason stopped being true.

And this one runs to two paragraphs.
TEXT
grep -qF "FR-CORE-020 — rationale rewritten" $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the answer does not name the record and the part"; cat $WORK/rewrite.log; exit 1; }
# The record and the part, not the file they stand in.
if grep -q "10-fr-core" $WORK/rewrite.log; then
    echo "FAIL FR-SPEC-230 — the answer hands out the file the record stands in"; cat $WORK/rewrite.log; exit 1
fi
./srs-dd/spec rewrite FR-CORE-020 statement > $WORK/rewrite.log 2>&1 <<'TEXT'
The system **shall** say what it says now.
TEXT
grep -qF "statement rewritten" $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the statement was not rewritten"; cat $WORK/rewrite.log; exit 1; }
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

text = open("specs/10-fr-core.md", encoding="utf-8").read()
lines = text.split("\n")
first = lines.index("### FR-CORE-020 — The one being rewritten")
last = lines.index("### FR-CORE-030 — The neighbour that must not move")
record = lines[first:last]
for owed in ("The system **shall** say what it says now.",
             "**Rationale.** Because the first reason stopped being true.",
             "And this one runs to two paragraphs."):
    if owed not in record:
        sys.exit("FAIL FR-SPEC-230 - the record does not carry %r:\n%s" % (owed, "\n".join(record)))
for gone in ("The system **shall** say what it said when it was written.",
             "**Rationale.** Because somebody wrote it that way."):
    if gone in text:
        sys.exit("FAIL FR-SPEC-230 - what the part said before is still there: %r" % gone)
# The metadata block of the record is untouched, and so is its heading.
if "status: deferred" not in record or "created: 2026-11-16" not in record:
    sys.exit("FAIL FR-SPEC-230 - the block was damaged:\n%s" % "\n".join(record))
# One blank line between the parts, as a record is written.
statement = record.index("The system **shall** say what it says now.")
marker = record.index("**Rationale.** Because the first reason stopped being true.")
if record[statement + 1 : marker] != [""]:
    sys.exit("FAIL FR-SPEC-230 - the blank lines between the parts are %r" % record[statement + 1 : marker])
# One blank line between the last line of the part and the next heading: a
# record whose prose runs into the heading under it renders as one paragraph.
if record[-1] != "" or record[-2] == "":
    sys.exit("FAIL FR-SPEC-230 - the blank lines before the next record are %r" % record[-3:])
# And every record around it is byte for byte what it was.
before = open(WORK + "/rewrite-before.md", encoding="utf-8").read().split("\n")
neighbour = before.index("### FR-CORE-030 — The neighbour that must not move")
if before[neighbour:] != lines[last:]:
    sys.exit("FAIL FR-SPEC-230 - the records under it moved")
PY
./srs-dd/spec check > $WORK/rewrite-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the specification does not pass after the rewriting"; cat $WORK/rewrite-check.log; exit 1; }

# A part the record carries none of is written where a reader expects to meet
# it, under the part before it, with the marker the project declares.
./srs-dd/spec rewrite FR-CORE-040 rationale > $WORK/rewrite.log 2>&1 <<'TEXT'
Because a record with no reasons written down is one nobody can judge later.
TEXT
grep -qF "rationale rewritten" $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — a part the record did not carry was not written"; cat $WORK/rewrite.log; exit 1; }
python3 - <<'PY'
import sys

lines = open("specs/10-fr-core.md", encoding="utf-8").read().split("\n")
first = lines.index("### FR-CORE-040 — The one with no reasons written down")
record = [line for line in lines[first:] if line.strip()]
if not any(line.startswith("**Rationale.** ") for line in record):
    sys.exit("FAIL FR-SPEC-230 - the rationale was written without the marker the project declares:\n%s" % record)
PY
./srs-dd/spec check > $WORK/rewrite-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the record does not pass after a part was added"; cat $WORK/rewrite-check.log; exit 1; }

# A question's parts are its own, and the marker it carries keeps the
# punctuation its author wrote inside the bold.
./srs-dd/spec ask > $WORK/rewrite.log 2>&1 <<'MD'
Whether the parts of a question are the parts of a requirement

**Found:** while rewriting prose.

**Decision needed:** they are not.
MD
./srs-dd/spec rewrite Q-010 decision > $WORK/rewrite.log 2>&1 <<'TEXT'
They are not, and this is what has to be decided now.
TEXT
grep -qF "decision rewritten" $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the decision of a question was not rewritten"; cat $WORK/rewrite.log; exit 1; }
./srs-dd/spec rewrite Q-010 statement > $WORK/rewrite.log 2>&1 <<'TEXT'
**Found:** while rewriting prose, and said again.
TEXT
python3 - <<'PY'
import sys

text = open("specs/91-open-issues.md", encoding="utf-8").read()
if "**Decision needed:**" not in text:
    sys.exit("FAIL FR-SPEC-230 - the marker's own punctuation was not kept:\n%s" % text)
if "**Found:** while rewriting prose, and said again." not in text:
    sys.exit("FAIL FR-SPEC-230 - what the question asks was not rewritten:\n%s" % text)
if "**Found:** while rewriting prose.\n" in text:
    sys.exit("FAIL FR-SPEC-230 - what it asked before is still there:\n%s" % text)
if "status: open" not in text:
    sys.exit("FAIL FR-SPEC-230 - the question's block was damaged:\n%s" % text)
PY
./srs-dd/spec check > $WORK/rewrite-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the specification does not pass after a question was rewritten"; cat $WORK/rewrite-check.log; exit 1; }

# Nothing is written for a part of the other kind, a record nobody holds, or
# a text that says nothing.
cp specs/10-fr-core.md $WORK/rewrite-before.md
refused() {
    local why="$1" id="$2" part="$3" rc=0
    ./srs-dd/spec rewrite "$id" "$part" > $WORK/rewrite.log 2>&1 <<< "$4" || rc=$?
    [ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — $why was accepted"; cat $WORK/rewrite.log; exit 1; }
    grep -qF "spec rewrite:" $WORK/rewrite.log \
        || { echo "FAIL FR-SPEC-230 — the refusal of $why does not name the operation"; cat $WORK/rewrite.log; exit 1; }
    cmp -s specs/10-fr-core.md $WORK/rewrite-before.md \
        || { echo "FAIL FR-SPEC-230 — $why changed the file"; exit 1; }
}
refused "a part of the other kind" FR-CORE-020 decision "Something"
refused "a part the format does not declare" FR-CORE-020 banana "Something"
refused "a record nobody holds" FR-NOPE-999 statement "Something"
refused "a text of no characters" FR-CORE-020 statement "   "
rc=0
./srs-dd/spec rewrite FR-CORE-020 decision > $WORK/rewrite.log 2>&1 <<< "Something" || rc=$?
grep -qF "no part decision of a requirement — the format declares statement, rationale" $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the refusal does not say which parts the kind has"; cat $WORK/rewrite.log; exit 1; }
# srs-end: FR-SPEC-230

# verifies: FR-SPEC-230
# A decision is the record whose format names no part of its prose: it is cut
# into sections the project words itself, so the heading is what a call names
# and the sections a record carries are what a refusal says.
printf 'The decision the suite rewrites\n\n## Context and problem statement\n\nSomething had to be chosen, and this says what.\n\n## Considered options\n\n1. **This one.**\n2. **The other.**\n\n## Decision outcome\n\nThe first, as written when the record was made.\n\n## Consequences\n\nThis section must not move.\n' \
    | ./srs-dd/spec decide --status accepted --about FR-CORE-020 > $WORK/rewrite-decide.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the lab has no decision to rewrite"; cat $WORK/rewrite-decide.log; exit 1; }
adr=$(grep -o 'ADR-[0-9]\{4\}' $WORK/rewrite-decide.log | head -1)
[ -n "$adr" ] || { echo "FAIL FR-SPEC-230 — the operation that records a decision named none"; exit 1; }
file=$(grep -rl "^# $adr — " specs/adr)
printf 'The first, and the record now says why in a sentence nobody typed into the file.\n' \
    | ./srs-dd/spec rewrite "$adr" "Decision outcome" > $WORK/rewrite.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — a section of a decision was not rewritten"; cat $WORK/rewrite.log; exit 1; }
grep -qx "$adr — Decision outcome rewritten" $WORK/rewrite.log \
    || { echo "FAIL INV-SPEC-190 — the answer does not name the record and the section"; cat $WORK/rewrite.log; exit 1; }
grep -qF 'The first, and the record now says why in a sentence nobody typed into the file.' "$file" \
    || { echo "FAIL FR-SPEC-230 — the section does not carry what was written"; cat "$file"; exit 1; }
grep -qF 'This section must not move.' "$file" \
    || { echo "FAIL FR-SPEC-230 — the section after the one rewritten was taken with it"; cat "$file"; exit 1; }
grep -qF 'Something had to be chosen, and this says what.' "$file" \
    || { echo "FAIL FR-SPEC-230 — the section before the one rewritten moved"; cat "$file"; exit 1; }
grep -qF 'The first, as written when the record was made.' "$file" \
    && { echo "FAIL FR-SPEC-230 — the body that was replaced is still there"; cat "$file"; exit 1; }
./srs-dd/spec decisions | grep -qF "$adr — The decision the suite rewrites (accepted)" \
    || { echo "FAIL FR-SPEC-230 — the head of the decision did not survive the rewriting"; ./srs-dd/spec decisions; exit 1; }

# A heading the record does not carry is answered with the ones this operation
# would write, in the project's own words rather than this format's.
rc=0
printf 'nothing\n' | ./srs-dd/spec rewrite "$adr" "Decision Outcome" > $WORK/rewrite.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — a section the decision does not carry was written"; exit 1; }
grep -qF 'Considered options' $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the refusal does not say which sections the decision carries"; cat $WORK/rewrite.log; exit 1; }
# And the heading naming the record is not among them: it holds every section
# under it, so a call naming it back is the one call this refusal has already
# told the caller to make and the next one would refuse.
absent "The decision the suite rewrites" $WORK/rewrite.log

# The heading that names the record is no part of its prose: what stands
# under it is the head the operation that wrote the record writes.
rc=0
printf 'nothing\n' | ./srs-dd/spec rewrite "$adr" "$adr — The decision the suite rewrites" > $WORK/rewrite.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — the whole of a decision was replaced through its own heading"; exit 1; }
grep -qF 'the head' $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the refusal does not say that the heading carries the record's head"; cat $WORK/rewrite.log; exit 1; }

# Nothing on the standard input is a deletion and not a rewriting, here as well.
cksum_before=$(cksum < "$file")
rc=0
printf '' | ./srs-dd/spec rewrite "$adr" "Consequences" > $WORK/rewrite.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — a section of a decision was emptied"; exit 1; }
[ "$(cksum < "$file")" = "$cksum_before" ] \
    || { echo "FAIL FR-SPEC-230 — a refused rewriting changed the decision"; exit 1; }
./srs-dd/spec check > $WORK/rewrite.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the specification does not pass after a decision was rewritten"; cat $WORK/rewrite.log; exit 1; }
# srs-end: FR-SPEC-230

# verifies: FR-SPEC-230
# A section standing above subsections has prose of its own, and those
# subsections are other parts of the same record: writing one leaves the
# others where they stood. Before this the one section of such a record that
# no operation could reach was the one that says what was decided, because
# every record of that shape carries its steps and its costs under it.
printf 'The decision whose outcome carries subsections\n\n## Context and problem statement\n\nSomething had to be chosen.\n\n## Decision outcome\n\nThe first, as written when the record was made.\n\n### How it works\n\nIn steps that must not move.\n\n### Consequences\n\nAnd a cost that must not move either.\n' \
    | ./srs-dd/spec decide --status accepted --about FR-CORE-020 > $WORK/rewrite-decide.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the lab has no decision carrying subsections"; cat $WORK/rewrite-decide.log; exit 1; }
deep=$(grep -o 'ADR-[0-9]\{4\}' $WORK/rewrite-decide.log | head -1)
[ -n "$deep" ] || { echo "FAIL FR-SPEC-230 — the operation that records a decision named none"; exit 1; }
deepfile=$(grep -rl "^# $deep — " specs/adr)
printf 'The first, and this body was written through the operation.\n' \
    | ./srs-dd/spec rewrite "$deep" "Decision outcome" > $WORK/rewrite.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — a section standing above subsections was not written"; cat $WORK/rewrite.log; exit 1; }
grep -qF 'The first, and this body was written through the operation.' "$deepfile" \
    || { echo "FAIL FR-SPEC-230 — the section does not carry what was written"; cat "$deepfile"; exit 1; }
grep -qF 'The first, as written when the record was made.' "$deepfile" \
    && { echo "FAIL FR-SPEC-230 — the body that was replaced is still there"; cat "$deepfile"; exit 1; }
for kept in '### How it works' 'In steps that must not move.' '### Consequences' 'And a cost that must not move either.'; do
    grep -qF "$kept" "$deepfile" \
        || { echo "FAIL FR-SPEC-230 — a body written above subsections took '$kept' with it"; cat "$deepfile"; exit 1; }
done
# A subsection is still a section of its own, named as the record spells it.
printf 'In steps nobody typed into the file.\n' \
    | ./srs-dd/spec rewrite "$deep" "How it works" > $WORK/rewrite.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — a subsection of a decision was not written"; cat $WORK/rewrite.log; exit 1; }
grep -qF 'In steps nobody typed into the file.' "$deepfile" \
    || { echo "FAIL FR-SPEC-230 — the subsection does not carry what was written"; cat "$deepfile"; exit 1; }
# And a heading the record does not carry is answered with that section among
# the ones this operation writes, where before it was named by none of them.
rc=0
printf 'nothing\n' | ./srs-dd/spec rewrite "$deep" "No heading of this shape" > $WORK/rewrite.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — a section the decision does not carry was written"; exit 1; }
grep -qF 'Decision outcome' $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — a section standing above subsections is not among the ones it would write"; cat $WORK/rewrite.log; exit 1; }
# The heading that names the record stays out of reach, and the head it
# carries survives every one of those writes.
rc=0
printf 'nothing\n' | ./srs-dd/spec rewrite "$deep" "$deep — The decision whose outcome carries subsections" > $WORK/rewrite.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-230 — the head of a decision was replaced through its own heading"; exit 1; }
grep -qF 'the head' $WORK/rewrite.log \
    || { echo "FAIL FR-SPEC-230 — the refusal does not say that the heading carries the record's head"; cat $WORK/rewrite.log; exit 1; }
./srs-dd/spec decisions | grep -qF "$deep — The decision whose outcome carries subsections (accepted)" \
    || { echo "FAIL FR-SPEC-230 — the head did not survive the writes"; ./srs-dd/spec decisions; exit 1; }
./srs-dd/spec check > $WORK/rewrite.log 2>&1 \
    || { echo "FAIL FR-SPEC-230 — the specification does not pass after a decision was rewritten"; cat $WORK/rewrite.log; exit 1; }
# srs-end: FR-SPEC-230

cd - >/dev/null
rm -rf "$LAB"
echo "rewrite-smoke: one part of what a record says is replaced, and nothing else moves"
