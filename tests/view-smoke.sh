#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-dd/spec against a freshly installed target: every reading of it,
# and the self-contained page (no CDN, deterministic, no bytecode).
set -eo pipefail
# A bare assertion below says nothing when it fails, and this suite is long:
# the trap names the line, so a failure is read rather than hunted for.
trap 'echo "view-smoke: FAILED at line $LINENO" >&2' ERR

# implements: FR-CI-090
# A hook runs with GIT_INDEX_FILE and GIT_DIR pointing at the commit being
# prepared, and everything this suite starts inherits them — so a `git add`
# meant for the throwaway target below would write that target's paths into
# the commit in progress (FR-CI-090). Cleared here, once, before anything.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# Its own directory: the whole suite runs in one session. The root is kept
# because the suite spends most of its length inside the target, where the
# installer does not exist — it never travels.
FRAMEWORK=$(pwd)

# The shared assertions (FR-CI-080). Sourced from tools/ because a
# file under tests/ would be run as a suite by the self-test.
. tools/test_lib.sh
rm -rf $WORK/srs-view
python3 tools/srs_init.py $WORK/srs-view --defaults --ci none >/dev/null

# srs-end: FR-CI-090
# verifies: FR-VIEW-160, INV-SPEC-130
# Two linked requirements, one of them the target of a refinement, and one
# dependency across them: enough to exercise the tree, the incoming links,
# and a graph that draws every kind of link (FR-VIEW-160).
cat >> $WORK/srs-view/specs/10-fr-core.md <<'MD'

### FR-CORE-020 — Second requirement & an ampersand

```yaml
status: implemented
verification: T
created: 2026-01-05
derives_from: [FR-CORE-010]
depends_on: [FR-CORE-030]
code: [src/app.py]
tests: []
```

The system **shall** carry a link.

**Rationale.** Exercises the graph and the incoming links.

### FR-CORE-030 — Third requirement

```yaml
status: draft
verification: T
created: 2026-01-05
refines: [FR-CORE-020]
depends_on: [FR-CORE-010]
```

The system **shall** refine the second one.

### FR-CORE-070 — Exists in the first baseline only

```yaml
status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]
```

The system **shall** stand here until the next baseline drops it.
MD

mkdir -p $WORK/srs-view/src
# srs-ignore: the annotation below is a fixture written into the target,
# not a claim about this repository.
printf '# implements: FR-CORE-020\n' > $WORK/srs-view/src/app.py  # srs-ignore

cd $WORK/srs-view
# A baseline is a row in the log; the tag beside it is the optional
# bookmark, and it is here so the tag-resolution path gets exercised too
# (INV-SPEC-040). The tagless path is baseline-smoke's business.
python3 - <<'PY0'
import re
path = 'specs/92-baselines.md'
text = open(path, encoding='utf-8').read()
anchor = re.search(r'^\|---\|---\|---\|---\|$', text, re.M)
row = '| 0.0.1 | 2026-01-01 | `spec/v0.0.1` | The first baseline. |'
open(path, 'w', encoding='utf-8').write(
    text[:anchor.end()] + '\n' + row + text[anchor.end():])
PY0
git init -q . && git add -A
git -c user.email=ci@example.com -c user.name=CI commit -qm baseline
git tag spec/v0.0.1

# srs-end: FR-VIEW-160
# verifies: FR-VIEW-050
# Change the specification after the baseline so the diff has content — all
# three kinds of it. A field that differs was the only kind exercised, so
# `--diff` could have stopped reporting what a baseline gained or lost and
# this suite would not have noticed (FR-VIEW-050).
# Python rather than sed: `sed -i` wants a backup suffix on BSD and
# refuses one on GNU, and this suite also runs locally on macOS.
python3 - <<'PY'
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
text = text.replace('status: draft', 'status: deferred')
# A requirement whose only difference across the two baselines is one field
# — FR-CORE-020 is implemented, so the replace above leaves it alone. The
# page carries a snapshot per baseline and folds it in the browser, and a
# field missing from that snapshot is a change the fold cannot see however
# right --diff is about it (FR-VIEW-100). conflicts_with is the field that
# can move on its own: superseded_by drags status with it, and status is
# compared either way.
text = text.replace('depends_on: [FR-CORE-030]\ncode: [src/app.py]',
                    'depends_on: [FR-CORE-030]\n'
                    'conflicts_with: [FR-CORE-010]\ncode: [src/app.py]')
# FR-CORE-070 is last in the file and exists to be dropped here; FR-CORE-080
# arrives in its place. A path in `tests` comes with it, because the code
# field alone answered every --code query the suite ever made.
text = text[:text.index('### FR-CORE-070')] + '''### FR-CORE-080 — Arrived after the first baseline

```yaml
status: deferred
verification: T
created: 2026-01-05
derives_from: [FR-CORE-010]
tests: [tests/probe.sh]
```

The system **shall** appear only in the second baseline.
'''
open(path, 'w', encoding='utf-8').write(text)
PY
mkdir -p tests && printf 'true\n' > tests/probe.sh
# srs-end: FR-VIEW-050
# verifies: FR-VIEW-020
# A file that carries an annotation and is named by no requirement's `code`
# field: the only way the annotation half of FR-VIEW-020 gets its own
# answer, since src/app.py is listed and annotated at once.
# srs-ignore: written into the target, not a claim about this repository.
printf '# implements: FR-CORE-030\n' > src/extra.py  # srs-ignore

./srs-dd/spec list > $WORK/v-list.log
grep -q "FR-CORE-030" $WORK/v-list.log

# srs-end: FR-VIEW-020
# --- verifies: FR-VIEW-250 — the areas, with what each holds.
# Three assertions, each catching a different way to be wrong. The count
# answers the flag at all; the zero proves the list is the declared areas
# and not the ones in use, which is the half a project reads to see where
# it drew a partition and has not filled it; and `absent` is what catches
# an --areas that delegated to --list and printed requirements instead.
./srs-dd/spec areas > $WORK/v-areas.log
grep -qE "CORE +[0-9]+" $WORK/v-areas.log
grep -qE "SEC +0" $WORK/v-areas.log
absent "FR-CORE-030" $WORK/v-areas.log

# The flag is one spelling; what the requirement binds is the line beside
# the count, which prints before an answer nobody asked to filter.
./srs-dd/spec coverage > $WORK/v-areas-sum.log
grep -qE "CORE +[0-9]+" $WORK/v-areas-sum.log
echo "view-smoke: the areas are named with what each holds"

# srs-end: FR-VIEW-250
# --- verifies: FR-VIEW-270 — a search reaches the prose as well.
# The term is appended because the skeleton ships the glossary as a
# template with no terms in it: a fixture asserting a word only the
# glossary carries has to put one there first.
printf '| Zarquon | A word no requirement uses |\n' >> specs/00-glossary.md
./srs-dd/spec list --grep Zarquon > $WORK/v-prose.log
grep -q "specs/00-glossary.md:" $WORK/v-prose.log

# The three registers the requirement excludes, and nothing else here
# would notice if they stopped being excluded: the matrix answers an
# ordinary word with lines the requirement above each already answered,
# and the open issues hold sentences they have since retracted, which a
# search returns one line at a time. The word is planted first and the
# planting asserted, so the absence below is an absence and not an empty
# file.
for reg in 90-traceability 91-open-issues 92-baselines; do
    cp "specs/$reg.md" "$WORK/v-$reg.md"
    printf '\nQuuxword appears only here.\n' >> "specs/$reg.md"
done
grep -q Quuxword specs/91-open-issues.md
./srs-dd/spec list --grep Quuxword > $WORK/v-registers.log
absent Quuxword $WORK/v-registers.log
for reg in 90-traceability 91-open-issues 92-baselines; do
    mv "$WORK/v-$reg.md" "specs/$reg.md"
done

# srs-end: FR-VIEW-270
# --- verifies: FR-VIEW-280 — a search says what it left out.
# Three assertions, one per case, because each fails on its own and each
# fails silently: a suppression nobody is told about reads as "the prose
# holds nothing", a missing document reads the same, and a truncated list
# reads as complete.
./srs-dd/spec list --grep Zarquon --area CORE > $WORK/v-prose-f.log
absent "specs/00-glossary.md:" $WORK/v-prose-f.log
grep -q "prose not searched" $WORK/v-prose-f.log
# Asking about a file is the same statement, and it is the one of the five
# a later reader would most plausibly not count as a filter.
./srs-dd/spec list --grep Zarquon --code src/app.py > $WORK/v-prose-p.log
absent "specs/00-glossary.md:" $WORK/v-prose-p.log
grep -q "prose not searched" $WORK/v-prose-p.log

mv specs/02-overview.md $WORK/v-overview.md
./srs-dd/spec list --grep Zarquon > $WORK/v-prose-m.log
grep -q "the project has no 02-overview.md" $WORK/v-prose-m.log
# A project owes a constitution only where it has principles of its own, and
# the framework ships none, so the one it does not have is not something it
# lacks. The run above names every document missing in one list, which is
# where a file wrongly expected would show.
absent "constitution.md" $WORK/v-prose-m.log
mv $WORK/v-overview.md specs/02-overview.md

python3 - <<'PY2'
with open('specs/03-notes.md', 'w', encoding='utf-8') as handle:
    handle.write('# Notes\n\n')
    for n in range(60):
        handle.write('Zarquon line %d.\n' % n)
PY2
./srs-dd/spec list --grep Zarquon > $WORK/v-prose-c.log
grep -q "more line(s) in the prose are not shown" $WORK/v-prose-c.log
rm -f specs/03-notes.md

# srs-end: FR-VIEW-280
# --- verifies: FR-VIEW-290 — a path is answered by the mode for paths.
# Two assertions: the hint, and that the results are still there. In
# addition rather than instead, because a needle can be a path and a word
# at once and a hint that replaced the answer would drop the one asked for.
printf '# implements: FR-CORE-020\n' > src/pathprobe.py  # srs-ignore
./srs-dd/spec list --grep src/pathprobe.py > $WORK/v-path.log
grep -q -- "--code src/pathprobe.py" $WORK/v-path.log
./srs-dd/spec list --grep Zarquon > $WORK/v-path2.log
grep -q "specs/00-glossary.md:" $WORK/v-path2.log
# An index of decisions is commonly named README.md, and it is not the
# standard: the exclusions are whole paths, so only the one at the top of
# specs/ is skipped.
# The same word goes into both, so the two halves tell them apart.
printf 'Decisions about Zarquon.\n' > specs/adr/README.md
printf '\nThe standard does not discuss Zarquon.\n' >> srs-dd/standard.md
./srs-dd/spec list --grep Zarquon > $WORK/v-adr.log
grep -q "specs/adr/README.md:" $WORK/v-adr.log
absent "srs-dd/standard.md:[0-9]" $WORK/v-adr.log
rm -f specs/adr/README.md
# And not for a name the project does not carry. Run from somewhere else
# in the tree, the hint used to fire on whatever file happened to sit in
# the reader's working directory, sending them to a mode with nothing to
# answer. The viewer finds its own root, so it works from anywhere.
rm -rf $WORK/srs-view-elsewhere
mkdir -p $WORK/srs-view-elsewhere
: > $WORK/srs-view-elsewhere/decoy.md
(cd $WORK/srs-view-elsewhere \
 && $WORK/srs-view/srs-dd/spec list --grep decoy.md) > $WORK/v-path3.log
absent "--code decoy.md" $WORK/v-path3.log
# Nor spelled in full from here: joining an absolute path onto the root
# drops the root, so that route reached outside the project as well.
./srs-dd/spec list --grep $WORK/srs-view-elsewhere/decoy.md \
    > $WORK/v-path4.log
absent "is a path" $WORK/v-path4.log
rm -rf $WORK/srs-view-elsewhere
echo "view-smoke: a search reaches the prose and says what it left out"
./srs-dd/spec show FR-CORE-020 > $WORK/v-card.log
grep -q "^  refined_by: \[FR-CORE-030" $WORK/v-card.log
# srs-end: FR-VIEW-290
# verifies: FR-VIEW-010
# The whole card, not the incoming half alone (FR-VIEW-010): the metadata,
# the statement, and the links resolved downwards as well as up. With only
# "refined by" asserted, print_card could have stopped printing the
# statement and every check here stayed green. A fragment rather than the
# sentence, because the statement is wrapped on its way out.
grep -q "^  status: implemented$" $WORK/v-card.log
grep -q "^  verification: T$" $WORK/v-card.log
grep -q "carry a link" $WORK/v-card.log
grep -q "^  derives_from: \[FR-CORE-010" $WORK/v-card.log
grep -q "^  depends_on: \[FR-CORE-030" $WORK/v-card.log
# Several identifiers in one call, which is the whole of why the statement
# says "one or more": every card whole, in the order the call named them.
# One call per identifier charges the context again per identifier, and the
# funnel this reading sits in asks for the requirements behind a file.
./srs-dd/spec show FR-CORE-020 FR-CORE-010 FR-CORE-030 > $WORK/v-cards.log
[ "$(grep -c '^  status: ' $WORK/v-cards.log)" = 3 ] \
    || { echo "three identifiers did not come back as three cards"; cat $WORK/v-cards.log; exit 1; }
[ "$(grep -o '^FR-CORE-0[0-9]*' $WORK/v-cards.log | paste -sd' ' -)" = "FR-CORE-020 FR-CORE-010 FR-CORE-030" ] \
    || { echo "the cards did not come back in the order the call named them"; cat $WORK/v-cards.log; exit 1; }
# One statement apiece, so a loop printing the first card three times fails here.
grep -q "carry a link" $WORK/v-cards.log
# An unknown identifier among known ones: that one said, the rest still
# printed, exit 1 — the code one identifier of its own already ends on.
rc=0; ./srs-dd/spec show FR-CORE-020 FR-CORE-990 > $WORK/v-cards-bad.log 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "an unknown identifier among known ones left exit $rc, expected 1"; cat $WORK/v-cards-bad.log; exit 1; }
grep -q "^FR-CORE-020:$" $WORK/v-cards-bad.log
grep -q "no requirement FR-CORE-990" $WORK/v-cards-bad.log
echo "view-smoke: several identifiers are one call, in order, and an unknown one among them is said"
./srs-dd/spec show --tree FR-CORE-010 > $WORK/v-tree.log
grep -q "FR-CORE-030" $WORK/v-tree.log
# srs-end: FR-VIEW-010
# verifies: FR-VIEW-430
# The same card with the expensive half left out (FR-VIEW-430): the
# metadata, the statement and both directions of the links, and no
# rationale. The absence is asserted over the rationale's own sentence
# and not over the word, which stands in the fixture's prose as well.
./srs-dd/spec show --bare FR-CORE-020 > $WORK/v-bare.log
grep -q "^  status: implemented$" $WORK/v-bare.log
grep -q "carry a link" $WORK/v-bare.log
grep -q "^  derives_from: \[FR-CORE-010" $WORK/v-bare.log
grep -q "^  refined_by: \[FR-CORE-030" $WORK/v-bare.log
grep -q "^    - src/app.py$" $WORK/v-bare.log
absent "Exercises the graph" $WORK/v-bare.log
# Several identifiers, as the reading it narrows already takes them.
./srs-dd/spec show --bare FR-CORE-020 FR-CORE-010 > $WORK/v-bare-two.log
[ "$(grep -c '^  status: ' $WORK/v-bare-two.log)" = 2 ] \
    || { echo "--bare over two identifiers came back as $(grep -c '^  status: ' $WORK/v-bare-two.log) records"; cat $WORK/v-bare-two.log; exit 1; }
absent "Exercises the graph" $WORK/v-bare-two.log
echo "view-smoke: the bare reading drops the rationale and keeps the links"
# srs-end: FR-VIEW-430
# verifies: FR-VIEW-440
# The requirements its links name, printed under it and bare as well
# (FR-VIEW-440). The fixture is built for the two ways this goes wrong: its
# record names FR-CORE-010 over two fields and FR-CORE-030 over two more, so
# a printer with no guard against a repeat prints five records rather than
# three; and FR-CORE-010 names FR-CORE-080, which this record does not, so a
# printer that walks a second level prints that one too.
./srs-dd/spec show --linked FR-CORE-020 > $WORK/v-linked.log
[ "$(grep -c '^  status: ' $WORK/v-linked.log)" = 3 ] \
    || { echo "--linked came back as $(grep -c '^  status: ' $WORK/v-linked.log) records, expected 3"; cat $WORK/v-linked.log; exit 1; }
grep -q "^FR-CORE-010:$" $WORK/v-linked.log
grep -q "^FR-CORE-030:$" $WORK/v-linked.log
absent "^FR-CORE-080:" $WORK/v-linked.log
absent "Exercises the graph" $WORK/v-linked.log
# A record named by the call and already printed as another's link keeps its
# own links: FR-CORE-010 is what FR-CORE-020 derives from, and FR-CORE-080
# hangs off FR-CORE-010 alone, so a loop that skips the second identifier
# whole answers a two-identifier call with less than the same call split.
./srs-dd/spec show --linked FR-CORE-020 FR-CORE-010 > $WORK/v-linked-both.log
grep -q "^FR-CORE-080:$" $WORK/v-linked-both.log \
    || { echo "a named record printed as another's link lost its own links"; cat $WORK/v-linked-both.log; exit 1; }
[ "$(grep -c '^FR-CORE-010:$' $WORK/v-linked-both.log)" = 1 ] \
    || { echo "the record named twice over was printed twice"; cat $WORK/v-linked-both.log; exit 1; }
echo "view-smoke: the linked requirements come with it, one level, none twice"
# srs-end: FR-VIEW-440
# verifies: FR-VIEW-450, FR-VIEW-470
# The form itself, read off an answer rather than described: the identifier
# keys the block, every field of the record stands under it at one indent in
# one order, a field the record carries nothing for stands there with the
# sign for absence, nothing is padded to a width, and a value that spans
# lines is a block under its own name.
./srs-dd/spec show FR-CORE-020 > $WORK/v-form.log
python3 - <<'FORM'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
order = ["title", "status", "verification", "statement", "rationale",
         "derives_from", "refines", "depends_on", "conflicts_with", "superseded_by",
         "derived_by", "refined_by", "required_by", "conflicted_by", "supersedes",
         "code", "tests", "exempt", "decisions", "created"]
lines = open(WORK + "/v-form.log", encoding="utf-8").read().split("\n")
assert lines[0] == "FR-CORE-020:", lines[:1]
fields = [l[2:].split(":", 1)[0] for l in lines[1:]
          if l.startswith("  ") and not l.startswith("    ") and ":" in l]
# In the one order, each field once, every one of them there whether the
# record carries it or not — this one's `tests` is an empty list in the file
# and nothing supersedes it, and both stand in the answer as absent.
assert fields == order, fields
assert "  tests: N/A" in lines and "  superseded_by: N/A" in lines, lines
# One space after the colon, nothing aligned: the column is what this drops.
for line in lines[1:]:
    if line.startswith("  ") and not line.startswith("    ") and ": " in line:
        assert not line.split(": ", 1)[1].startswith(" "), line
# A value that spans lines opens as a block under its name, indented inside it.
first = lines.index("  statement: |")
assert lines[first + 1].startswith("    ") and lines[first + 1].strip(), lines[first : first + 2]
# FR-VIEW-470: what a field holds several of is a dash under the field's name.
assert "  code:" in lines and "    - src/app.py" in lines, lines
FORM
# A field the record carries nothing for: asked for on its own it comes
# back absent rather than leaving the identifier with nothing under it,
# which is the one answer indistinguishable from output that stopped early.
./srs-dd/spec show FR-CORE-020 --fields exempt > $WORK/v-form-absent.log
printf 'FR-CORE-020:\n  exempt: N/A\n' > $WORK/v-form-absent.want
diff -u $WORK/v-form-absent.want $WORK/v-form-absent.log \
    || { echo "a field asked for and carried by nothing came back as a bare identifier"; exit 1; }
# Asked for with the others, it is the one line in its place in the order,
# and the sign is the same one wherever the absence is.
./srs-dd/spec show FR-CORE-020 --fields exempt,tests,created > $WORK/v-form-absent-three.log
printf 'FR-CORE-020:\n  tests: N/A\n  exempt: N/A\n  created: 2026-01-05\n' > $WORK/v-form-absent-three.want
diff -u $WORK/v-form-absent-three.want $WORK/v-form-absent-three.log \
    || { echo "a reading asked for three fields did not answer about all three"; exit 1; }
# And the fields two readings share are the same line in both of them.
./srs-dd/spec list --code src/app.py > $WORK/v-form-list.log
grep -q "^  title: Second requirement & an ampersand$" $WORK/v-form-list.log \
    || { echo "the listing does not print the title the card prints"; cat $WORK/v-form-list.log; exit 1; }
grep -q "^  title: Second requirement & an ampersand$" $WORK/v-form.log \
    || { echo "the card does not print the title the listing prints"; cat $WORK/v-form.log; exit 1; }
echo "view-smoke: every reading prints a record in the one form"
# srs-end: FR-VIEW-450, FR-VIEW-470
# verifies: FR-VIEW-460
# The fields are the call's to choose: named on their own they replace what
# the reading prints by default, and named with a sign they widen or narrow
# it. Over the listing, whose default is two fields, and over the card, which
# is where a field the record does not hold — the places it is realized at —
# is worth asking for.
./srs-dd/spec list --code src/app.py --fields status > $WORK/v-fields-one.log
grep -q "^  status: implemented$" $WORK/v-fields-one.log \
    || { echo "--fields status did not print the status"; cat $WORK/v-fields-one.log; exit 1; }
absent "^  title: " $WORK/v-fields-one.log
./srs-dd/spec list --code src/app.py --fields +statement > $WORK/v-fields-more.log
grep -q "^  title: " $WORK/v-fields-more.log && grep -q "^  statement: |$" $WORK/v-fields-more.log \
    || { echo "--fields +statement did not widen the listing's own fields"; cat $WORK/v-fields-more.log; exit 1; }
# Spelled with an `=`: a value opening with a hyphen is a flag to the parser,
# and this is the one of the two signs that collides with one.
./srs-dd/spec list --code src/app.py --fields=-status > $WORK/v-fields-less.log
grep -q "^  title: " $WORK/v-fields-less.log || { echo "--fields -status dropped more than the status"; exit 1; }
absent "^  status: " $WORK/v-fields-less.log
# The region is printed beneath the annotation it marks (FR-VIEW-380), so
# the field that holds it brings the places with it, as `--source` brought
# `--where` when both of them were flags.
./srs-dd/spec show FR-CORE-020 --fields source > $WORK/v-fields-source.log
grep -q "^  where:$" $WORK/v-fields-source.log && grep -q "^      source:$" $WORK/v-fields-source.log \
    || { echo "--fields source did not bring the places the regions stand under"; cat $WORK/v-fields-source.log; exit 1; }
# Named in any order, printed in the one order a block keeps.
./srs-dd/spec list --code src/app.py --fields statement,title > $WORK/v-fields-order.log
[ "$(grep -n '^  title: ' $WORK/v-fields-order.log | head -1 | cut -d: -f1)" -lt \
  "$(grep -n '^  statement: |' $WORK/v-fields-order.log | head -1 | cut -d: -f1)" ] \
    || { echo "--fields printed the fields in the order the call named them"; cat $WORK/v-fields-order.log; exit 1; }
# A field no record of its own holds: where it is realized, asked for by name.
./srs-dd/spec show FR-CORE-020 --fields title,where > $WORK/v-fields-where.log
grep -q "^  where:$" $WORK/v-fields-where.log && grep -q "^    - file: src/app.py$" $WORK/v-fields-where.log \
    || { echo "--fields where did not bring the places into the card"; cat $WORK/v-fields-where.log; exit 1; }
# A name nothing prints is refused, and the refusal names what there is —
# the guard, not the way the fields are learned.
rc=0; ./srs-dd/spec list --fields nonsense > $WORK/v-fields-bad.log 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "an unknown field left the reading with exit $rc, expected 2"; cat $WORK/v-fields-bad.log; exit 1; }
grep -q "no field nonsense" $WORK/v-fields-bad.log && grep -q "statement" $WORK/v-fields-bad.log \
    || { echo "the refusal does not name the field or the ones a reading prints"; cat $WORK/v-fields-bad.log; exit 1; }
# The two spellings are not mixed: a call cannot both replace and adjust.
rc=0; ./srs-dd/spec list --fields=title,+code > $WORK/v-fields-mixed.log 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "a mixed --fields left the reading with exit $rc, expected 2"; cat $WORK/v-fields-mixed.log; exit 1; }
grep -q "not both" $WORK/v-fields-mixed.log \
    || { echo "a mixed --fields was not refused for being mixed"; cat $WORK/v-fields-mixed.log; exit 1; }
echo "view-smoke: a reading prints the fields the call names, over the ones it prints by default"
# srs-end: FR-VIEW-460
# verifies: FR-VIEW-540
# One field of one record, answered as a value rather than as a card: a
# caller that means to write the value back parses nothing, and what this
# reading answers is what the write takes.
./srs-dd/spec show FR-CORE-020 --value status > $WORK/v-value.log
[ "$(cat $WORK/v-value.log)" = "implemented" ] \
    || { echo "--value status did not answer the status alone"; cat $WORK/v-value.log; exit 1; }
# A list in the form the write takes: comma-separated, without the brackets
# a card prints around one.
./srs-dd/spec show FR-CORE-020 --value derives_from > $WORK/v-value-list.log
[ "$(cat $WORK/v-value-list.log)" = "FR-CORE-010" ] \
    || { echo "--value derives_from did not answer the link alone"; cat $WORK/v-value-list.log; exit 1; }
absent "\[" $WORK/v-value-list.log
# A field the record carries nothing for is nothing, rather than the sign a
# card prints: this answer is handed to a write, which would store the word.
./srs-dd/spec show FR-CORE-020 --value exempt > $WORK/v-value-absent.log
[ ! -s $WORK/v-value-absent.log ] \
    || { echo "--value answered a field the record carries nothing for"; cat $WORK/v-value-absent.log; exit 1; }
# One field to a call: two values in plain text cannot be told apart.
rc=0; ./srs-dd/spec show FR-CORE-020 --value status,title > $WORK/v-value-two.log 2>&1 || rc=$?
[ "$rc" = 2 ] \
    || { echo "--value naming two fields left the reading with exit $rc, expected 2"; cat $WORK/v-value-two.log; exit 1; }
grep -q "one field" $WORK/v-value-two.log \
    || { echo "the refusal does not say one field to a call"; cat $WORK/v-value-two.log; exit 1; }
# One record to a call, for the same reason.
rc=0; ./srs-dd/spec show FR-CORE-010 FR-CORE-020 --value status > $WORK/v-value-pair.log 2>&1 || rc=$?
[ "$rc" = 2 ] \
    || { echo "--value over two records left the reading with exit $rc, expected 2"; cat $WORK/v-value-pair.log; exit 1; }
# A name that is no field of that record, refused with what it carries.
rc=0; ./srs-dd/spec show FR-CORE-020 --value nonsense > $WORK/v-value-bad.log 2>&1 || rc=$?
[ "$rc" = 2 ] \
    || { echo "--value nonsense left the reading with exit $rc, expected 2"; cat $WORK/v-value-bad.log; exit 1; }
grep -q "no field nonsense" $WORK/v-value-bad.log && grep -q "statement" $WORK/v-value-bad.log \
    || { echo "the refusal does not name the field or what the record carries"; cat $WORK/v-value-bad.log; exit 1; }
# An identifier nothing holds, refused in the word of the kind it names.
rc=0; ./srs-dd/spec show FR-CORE-990 --value status > $WORK/v-value-none.log 2>&1 || rc=$?
[ "$rc" = 2 ] \
    || { echo "--value over an unknown record left the reading with exit $rc, expected 2"; cat $WORK/v-value-none.log; exit 1; }
grep -q "no requirement FR-CORE-990" $WORK/v-value-none.log \
    || { echo "the refusal does not name the kind the identifier names"; cat $WORK/v-value-none.log; exit 1; }
# Read a field and write it back: the round trip the comma form exists for,
# over a list of two and over a record of another kind, in a target of its
# own so that nothing else in this suite reads what the write changed.
VALUE=$WORK/srs-value
rm -rf $VALUE
python3 $FRAMEWORK/tools/srs_init.py $VALUE --defaults --ci none >/dev/null
(cd $VALUE \
  && ./srs-dd/spec set FR-CORE-010 tests=tests/one.sh,tests/two.sh >/dev/null \
  && ./srs-dd/spec show FR-CORE-010 --value tests > $WORK/v-value-pair-read.log)
[ "$(cat $WORK/v-value-pair-read.log)" = "tests/one.sh,tests/two.sh" ] \
    || { echo "--value did not answer a list of two in the form the write takes"; cat $WORK/v-value-pair-read.log; exit 1; }
(cd $VALUE && ./srs-dd/spec set FR-CORE-010 tests="$(cat $WORK/v-value-pair-read.log)" >/dev/null \
  && ./srs-dd/spec show FR-CORE-010 --value tests > $WORK/v-value-round.log)
[ "$(cat $WORK/v-value-round.log)" = "tests/one.sh,tests/two.sh" ] \
    || { echo "writing back what the reading answered changed the field"; cat $WORK/v-value-round.log; exit 1; }
# Every kind of record, because the record is resolved the way a card
# resolves one: a question, written into that target and read by its number.
(cd $VALUE && printf 'Whether this is read back\n\nWhat is being asked: nothing.\n' \
  | ./srs-dd/spec ask > $WORK/v-value-ask.log)
ASKED=$(grep -oE 'Q-[0-9]+' $WORK/v-value-ask.log | head -1)
[ -n "$ASKED" ] || { echo "no question was written for this reading"; cat $WORK/v-value-ask.log; exit 1; }
(cd $VALUE && ./srs-dd/spec show $ASKED --value title > $WORK/v-value-question.log)
[ "$(cat $WORK/v-value-question.log)" = "Whether this is read back" ] \
    || { echo "--value did not answer a field of a question"; cat $WORK/v-value-question.log; exit 1; }
echo "view-smoke: one field of one record is answered as its value"
# srs-end: FR-VIEW-540
# verifies: FR-VIEW-030
# And the opposite direction under the upward flag (FR-VIEW-030). Only the
# downward walk was asserted, so `--up` could have printed the same tree, or
# nothing, without this suite noticing.
./srs-dd/spec show --tree FR-CORE-020 --up > $WORK/v-up.log
grep -q "FR-CORE-010" $WORK/v-up.log
absent "FR-CORE-030" $WORK/v-up.log
./srs-dd/spec list --code src/app.py > $WORK/v-code.log
grep -q "FR-CORE-020" $WORK/v-code.log
# A directory as well as a file (FR-VIEW-020): the statement offers both and
# only the file was ever passed.
./srs-dd/spec list --code src > $WORK/v-dir.log
grep -q "FR-CORE-020" $WORK/v-dir.log
# The other two ways the statement offers to find a requirement from a path,
# each with its own file so that neither can be answered by the other. Both
# could have been deleted from requirements_for_path while src/app.py — which
# is listed in `code` *and* annotated — kept answering for all three.
./srs-dd/spec list --code src/extra.py > $WORK/v-annot.log
grep -q "FR-CORE-030" $WORK/v-annot.log
./srs-dd/spec list --code tests/probe.sh > $WORK/v-tests.log
grep -q "FR-CORE-080" $WORK/v-tests.log
# srs-end: FR-VIEW-030
# verifies: FR-VIEW-300
# A line asks a narrower question than a file. Two annotations in one file,
# with room between them, so that each line lands in exactly one region and
# the answer for a line is not the answer for the file. Its own file, listed
# in no `code` field: src/app.py is listed by FR-CORE-020, and a path mode
# narrowed to one annotation would still answer that one from the field.
printf '# implements: FR-CORE-020\n\n\n\n# implements: FR-CORE-030\n\n\n' > src/lines.py  # srs-ignore
./srs-dd/spec list --code src/lines.py:2 > $WORK/v-line1.log
grep -q "FR-CORE-020" $WORK/v-line1.log
absent "FR-CORE-030" $WORK/v-line1.log
./srs-dd/spec list --code src/lines.py:6 > $WORK/v-line2.log
grep -q "FR-CORE-030" $WORK/v-line2.log
absent "FR-CORE-020" $WORK/v-line2.log
# The count beside the answer is the file's, not the line's: whoever is
# handed one requirement is told it is one of two.
grep -q "answers for 2 requirement" $WORK/v-line2.log
# The wide answer did not narrow. This is the probe that reddens the day
# somebody "simplifies" the line mode into a filter on the path mode.
./srs-dd/spec list --code src/lines.py > $WORK/v-whole.log
grep -q "FR-CORE-020" $WORK/v-whole.log
grep -q "FR-CORE-030" $WORK/v-whole.log
# A directory before the colon is not a file with lines.
./srs-dd/spec list --code src:1 > $WORK/v-dirline.log
grep -q "a line belongs to a file" $WORK/v-dirline.log
./srs-dd/spec coverage > $WORK/v-cov.log
grep -q "Realized without listed tests" $WORK/v-cov.log
# srs-end: FR-VIEW-300
# verifies: FR-VIEW-040
# The fourth gap is a proportion, not a count (FR-VIEW-040): one
# unreferenced file means nothing without how many there are.
grep -qE "Code files no requirement references: [0-9]+ of [0-9]+" $WORK/v-cov.log
# And a cancelled requirement does not count as referencing its files: the
# checker calls such a file unclaimed (FR-CHK-210), and the two tools
# describing one file differently in one tree is worse than either answer.
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
before = open(WORK + '/v-cov.log', encoding='utf-8').read()
n = int(re.search(r'Code files no requirement references: (\d+) of', before).group(1))
open(WORK + '/v-cov-before', 'w').write(str(n))
PY2
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-090 — Withdrawn, and its file stayed

```yaml
status: withdrawn
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]
code: [src/dropped.py]
```

The system **shall** have done something dropped.
MD
printf 'print("left behind")\n' > src/dropped.py
./srs-dd/spec coverage > $WORK/v-cov2.log
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
n_before = int(open(WORK + '/v-cov-before').read())
after = open(WORK + '/v-cov2.log', encoding='utf-8').read()
found = re.search(r'Code files no requirement references: (\d+) of (\d+)', after)
n_after, total = int(found.group(1)), int(found.group(2))
assert n_after == n_before + 1, (
    'a file only a withdrawn requirement names must still count as '
    'unreferenced: %d -> %d of %d' % (n_before, n_after, total))
PY2
# srs-end: FR-VIEW-040
# verifies: INV-SPEC-050
# While it stands: a requirement cancelled with no successor is kept, as
# `withdrawn` — the checker accepts it with no `superseded_by`, and the page
# still carries it, under that status. The half of the invariant a suite can
# hold; that nobody deletes one instead is the other half, read in review.
srs-dd/spec check --no-write > $WORK/v-withdrawn.log 2>&1 \
    || { echo "FAIL INV-SPEC-050 — the checker refused a withdrawn requirement"; cat $WORK/v-withdrawn.log; exit 1; }
./srs-dd/spec page >/dev/null
grep -q '<article id="FR-CORE-090" data-id="FR-CORE-090" data-status="withdrawn"' .srs-site/index.html \
    || { echo "FAIL INV-SPEC-050 — the page does not keep the withdrawn requirement as withdrawn"; exit 1; }
# Put the fixture back: everything below reads a specification of four.
python3 - <<'PY2'
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
open(path, 'w', encoding='utf-8').write(
    text[:text.index('### FR-CORE-090')].rstrip('\n') + '\n')
PY2
rm -f src/dropped.py

# srs-end: INV-SPEC-050
# verifies: FR-VIEW-040
# The second of the four gap lists, read off standard output — and this is
# the only place it is. The first and the fourth are asserted above; the
# third has a target of its own further down, where the count and both of
# its rows are read from the terminal. Every other mention of "Draft with
# code" in this suite reads the rendered page (FR-VIEW-200), which is a
# different renderer, so without the block below the one in print_coverage
# could be deleted with all of them green.
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-091 — Approved by nobody, built anyway

```yaml
status: draft
verification: T
created: 2026-01-05
code: [src/app.py]
```

The system **shall** have been written before anyone said it should.

### FR-CORE-092 — Realized on top of it

```yaml
status: implemented
verification: T
created: 2026-01-05
depends_on: [FR-CORE-091]
code: [src/app.py]
```

The system **shall** stand on a requirement nobody approved.
MD
./srs-dd/spec coverage > $WORK/v-cov3.log
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
log = open(WORK + '/v-cov3.log', encoding='utf-8').read()
for heading, entry in (
        ('Draft with code — implementation ahead of approval', 'FR-CORE-091'),
        ('Realized but resting on a draft', 'FR-CORE-092')):
    assert heading in log, 'the coverage report dropped: %s' % heading
    section = log[log.index(heading):]
    section = section[:section.index('\n\n')] if '\n\n' in section else section
    assert entry in section, (
        '%s is on the report but empty of what belongs in it' % heading)
PY2
# Named files, not new ones: src/app.py is already listed and already
# annotated, so the orphan proportion the assertion above reads does not move.
python3 - <<'PY2'
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
open(path, 'w', encoding='utf-8').write(
    text[:text.index('### FR-CORE-091')].rstrip('\n') + '\n')
PY2
./srs-dd/spec diff spec/v0.0.1 > $WORK/v-diff.log
# The same baseline named by version rather than by tag (FR-VIEW-050): a
# baseline need not have been tagged to be compared against.
./srs-dd/spec diff 0.0.1 > $WORK/v-diff-version.log
cmp <(tail -n +2 $WORK/v-diff.log) <(tail -n +2 $WORK/v-diff-version.log)
grep -q "^  status: draft -> deferred$" $WORK/v-diff.log
# All three lists the statement names, not the changed one alone.
sed -n '/^added /,/^removed /p' $WORK/v-diff.log | grep -q "^FR-CORE-080:$"
sed -n '/^removed /,/^changed /p' $WORK/v-diff.log | grep -q "^FR-CORE-070:$"
# --- verifies: FR-VIEW-450 — the comparison answers in the one form too. A
# --- field a call asks for and the comparison found moved stood on two lines,
# --- once as the value the record holds now and once as the movement, and a
# --- side the record carried nothing on read as the empty of its kind. Found
# --- in a target project on 2026-11-09, where every reading but this one had
# --- already been brought into the form.
./srs-dd/spec diff 0.0.1 --fields status,conflicts_with > $WORK/v-diff-fields.log
grep -q "^  conflicts_with: N/A -> \[FR-CORE-010\]$" $WORK/v-diff-fields.log
absent "^  conflicts_with: \[\] -> " $WORK/v-diff-fields.log
absent " -> —$" $WORK/v-diff-fields.log
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
log = open(WORK + '/v-diff-fields.log', encoding='utf-8').read()
changed = log[log.index('changed ('):]
block, names = None, []
for line in changed.splitlines():
    if re.match(r'^\S+:$', line):
        block, names = line, []
        continue
    found = re.match(r'^  ([a-z_]+):', line)
    if found and block:
        assert found.group(1) not in names, (
            'the comparison printed %s twice under %s' % (found.group(1), block))
        names.append(found.group(1))
assert block, 'the comparison printed no changed record, so nothing was judged'
PY2
# srs-end: FR-VIEW-450

# srs-end: FR-VIEW-040
# --- verifies: FR-VIEW-050 — a statement counts as different by its words,
# --- not by where its lines end. Without this the release that reflowed every
# --- paragraph in the framework wrote a baseline row naming 176 requirements
# --- as changed, one of which had changed.
python3 - <<'PY2'
import re
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
head, sep, rest = text.partition('### FR-CORE-010')
block, sep2, tail = rest.partition('### FR-CORE-0')
# The statement is the first paragraph after the metadata block; break one of
# its spaces into a line ending and change nothing else.
before, fence, body = block.partition('```\n\n')
line, nl, remainder = body.partition('\n')
assert ' ' in line[20:], line
cut = line.index(' ', 20)
open(path, 'w', encoding='utf-8').write(
    head + sep + before + fence + line[:cut] + '\n' + line[cut + 1:] + nl
    + remainder + sep2 + tail)
PY2
./srs-dd/spec diff 0.0.1 > $WORK/v-diff-reflow.log
sed -n '/^changed /,$p' $WORK/v-diff-reflow.log > $WORK/v-diff-reflow-changed.log
absent "^FR-CORE-010:" $WORK/v-diff-reflow-changed.log

# And a word that actually changed is still reported.
python3 - <<'PY2'
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
head, sep, rest = text.partition('### FR-CORE-010')
open(path, 'w', encoding='utf-8').write(
    head + sep + rest.replace('**shall**', '**shall** promptly', 1))
PY2
./srs-dd/spec diff 0.0.1 > $WORK/v-diff-word.log
sed -n '/^changed /,$p' $WORK/v-diff-word.log | grep -q "^FR-CORE-010:$" \
    || { echo "view-smoke: a changed word is no longer reported as a change"
         exit 1; }
echo "view-smoke: a reflowed statement is not a change, a changed word is"

# srs-end: FR-VIEW-050
# verifies: IF-VIEW-010
# The model is what two suites parse — this one, and the payload-isolation
# check that guards CON-SPEC-020 — so what it promises is asserted rather
# than assumed: the block's own fields and the incoming links, which exist
# in no source file. What it no longer promises is asserted as well.
./srs-dd/spec model $WORK/model.json >/dev/null
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
model = json.load(open(WORK + '/model.json'))
assert len(model['requirements']) == 4, model
entry = next(e for e in model['requirements'] if e['id'] == 'FR-CORE-020')
for field in ('status', 'verification', 'derives_from', 'depends_on',
              'refines', 'conflicts_with', 'code', 'tests', 'statement',
              'title'):
    assert field in entry, 'the model dropped %s' % field
assert entry['status'] == 'implemented' and entry['code'] == ['src/app.py'], entry
# And not where it was read from: a record of this specification is reached
# by its identifier, so the published model carries neither the file nor the
# line. The decision below keeps its file, which is the file it is.
assert 'path' not in entry and 'line' not in entry, entry
# And the half no source file holds: FR-CORE-030 refines FR-CORE-020, so
# the reverse of that link is the model's own work.
assert ['refines', 'FR-CORE-030'] in model['incoming']['FR-CORE-020'], \
    'the computed reverse links are gone from the model'
PY2

# srs-end: IF-VIEW-010
# verifies: IF-VIEW-020
# The decisions in the published model, which is where the page and the
# architecture layer read them from. Keyed by the identifier its heading
# carries and not by the name of its file, which resolves nothing: a record
# named without its identifier is the commoner shape in the field. The
# field alone, never the prose, and a file under adr/ carrying no decision
# heading — the template every target is installed with — is no decision.
{ printf '# ADR-0007 — Named without its identifier\n\n'
  printf -- '- **Status:** accepted\n'
  printf -- '- **Related requirements:** FR-CORE-010\n\n'
  printf 'FR-CORE-020 stands in the prose and is not the field.\n'
} > specs/adr/0007-named-without-its-identifier.md
./srs-dd/spec model $WORK/model-adr.json >/dev/null
python3 - <<'PY3'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
found = json.load(open(WORK + '/model-adr.json'))['decisions']
entry = found['ADR-0007']
assert entry['title'] == 'Named without its identifier', entry
assert entry['path'] == 'specs/adr/0007-named-without-its-identifier.md', entry
assert entry['status'] == 'accepted', entry
assert entry['requirements'] == ['FR-CORE-010'], entry
assert not [path for path in (e['path'] for e in found.values())
            if path.endswith('template.md')], found
PY3
rm -f specs/adr/0007-named-without-its-identifier.md
echo "view-smoke: the published model carries every decision by the identifier in its heading"

# srs-end: IF-VIEW-020
# verifies: FR-VIEW-220
# Narrowing, which is the answer to almost every question asked of a
# specification of any size. Every filter, not any: two of them together
# ask for the intersection, and a union would return more than either
# alone. Over the metadata and over the text, because both questions
# arrive in the same breath.
./srs-dd/spec list --status implemented > $WORK/v-f1.log
grep -q "FR-CORE-020" $WORK/v-f1.log
absent "FR-CORE-030" $WORK/v-f1.log
./srs-dd/spec list --verification D > $WORK/v-f2.log
grep -q "FR-CORE-010" $WORK/v-f2.log
absent "FR-CORE-020" $WORK/v-f2.log
# Every field a requirement carries, not the two that were easiest to
# write: the statement says metadata, and a fixture for half of it leaves
# the other half deletable. Area and type match everything in this fixture,
# so what proves them is that a wrong value matches nothing.
./srs-dd/spec list --area CORE > $WORK/v-f2a.log
grep -q "FR-CORE-020" $WORK/v-f2a.log
./srs-dd/spec list --area NOPE > $WORK/v-f2b.log
absent "FR-CORE-" $WORK/v-f2b.log
./srs-dd/spec list --type FR > $WORK/v-f2c.log
grep -q "FR-CORE-020" $WORK/v-f2c.log
./srs-dd/spec list --type INV > $WORK/v-f2d.log
absent "FR-CORE-" $WORK/v-f2d.log
# A word out of the statement, not out of the title.
./srs-dd/spec list --grep "carry a link" > $WORK/v-f3.log
grep -q "FR-CORE-020" $WORK/v-f3.log
absent "FR-CORE-010" $WORK/v-f3.log
# Two at once, and the intersection is smaller than either. Each filter on
# its own matches something; together they match nothing, which a union
# could not produce.
./srs-dd/spec list --status implemented --verification D > $WORK/v-f4.log
absent "FR-CORE-" $WORK/v-f4.log

# srs-end: FR-VIEW-220
# verifies: FR-VIEW-060
# One self-contained file: content, a graph, escaping, and nothing fetched
# over the network. The other four things the statement names are asserted
# further down, each where its own machinery lives.
./srs-dd/spec page 
grep -q "FR-CORE-030" .srs-site/index.html
grep -q "<svg" .srs-site/index.html
grep -q "&amp;" .srs-site/index.html          # SVG/HTML escaping
if grep -q "https://cdn" .srs-site/index.html; then
    echo "the page must not reference a CDN"
    exit 1
fi
# A CDN is one way to reach the network; every way a page can load
# something is refused. A link a reader follows is not a request the page
# makes, so <a href> to the repository stays.
python3 - <<'PY_NET'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
loads = [(name, rx) for name, rx in (
    ("a script loaded from elsewhere", r"<script[^>]*\bsrc="),
    ("a stylesheet or resource linked in", r"<link[^>]*\bhref="),
    ("an image fetched over the network", r"<img[^>]*\bsrc=[\"']?https?:"),
    ("a CSS url() over the network", r"url\(\s*['\"]?https?:"),
    ("a CSS @import", r"@import"),
    ("a fetch", r"\bfetch\("),
    ("an XMLHttpRequest", r"XMLHttpRequest"),
    ("a dynamic import", r"\bimport\("),
    ("an embedded frame or object", r"<(iframe|object|embed)\b"),
) if re.search(rx, page)]
assert not loads, 'FR-VIEW-060 — the page requests something over the network: %s' % [n for n, _ in loads]
PY_NET

# srs-end: FR-VIEW-060
# verifies: INV-SPEC-140
# --- The directory the tool chose for the page ignores itself, so nothing
# --- has to be added to the project's own ignore list; a path the caller
# --- named is left exactly as they named it.
test -f .srs-site/.gitignore
test "$(cat .srs-site/.gitignore)" = '*'
./srs-dd/spec page named-page/index.html >/dev/null
test -f named-page/index.html
test ! -e named-page/.gitignore
rm -rf named-page

# srs-end: INV-SPEC-140
# verifies: FR-VIEW-310
# With no URL the page links relatively; told where the repository is, it
# links there — files by path, requirements by path and line — and the
# command line wins over the configuration, since the pipeline knows the
# commit and the configuration names a branch.
absent 'href="https://example.invalid' .srs-site/index.html
./srs-dd/spec page --repo-url https://example.invalid/blob/abc123
grep -q 'href="https://example.invalid/blob/abc123/src/app.py"' .srs-site/index.html
grep -qE 'href="https://example.invalid/blob/abc123/specs/10-fr-core.md#L[0-9]+"' .srs-site/index.html
python3 - <<'PY_URL'
import json
path = 'specs/srs-config.json'
cfg = json.load(open(path))
cfg['repo_url'] = 'https://example.invalid/blob/main/'
json.dump(cfg, open(path, 'w'), indent=2)
PY_URL
./srs-dd/spec page 
grep -q 'href="https://example.invalid/blob/main/src/app.py"' .srs-site/index.html
./srs-dd/spec page --repo-url https://example.invalid/blob/abc123
grep -q 'href="https://example.invalid/blob/abc123/src/app.py"' .srs-site/index.html
absent 'blob/main/' .srs-site/index.html
python3 - <<'PY_URL'
import json
path = 'specs/srs-config.json'
cfg = json.load(open(path))
cfg.pop('repo_url', None)
json.dump(cfg, open(path, 'w'), indent=2)
PY_URL
./srs-dd/spec page 

# srs-end: FR-VIEW-310
# --- verifies: FR-VIEW-260 — every file that carries no requirements is offered.
# Sliced to the Documents list rather than the aside around it: the aside
# also holds the file filter's chips, which name every requirement file, so
# an assertion over the whole of it would pass on the chips and say nothing
# about the list. The named ones are what the page never offered while its
# list was a hand-made copy of the checker's skipped set; 10-fr-core.md is
# the one file the target carries requirements in, and it must stay out.
# The constitution is the project's own file and the framework ships none, so
# the target writes one here: what the page owes is every prose file it finds.
printf '# Constitution\n\n- **Version:** 1.0.0\n\n## ART-010 — Ours\n\nSomething this project decided.\n' \
    > specs/constitution.md
./srs-dd/spec page >/dev/null
python3 - <<'PY2'
page = open('.srs-site/index.html', encoding='utf-8').read()
listing = page[page.index('<h2>Documents</h2>'):]
listing = listing[:listing.index('</ul>')]
for name in ('00-glossary.md', '01-introduction.md', '02-overview.md',
             '50-verification.md', 'constitution.md'):
    assert name in listing, 'the page does not offer %s' % name
assert '10-fr-core.md' not in listing, 'a file carrying requirements reached the list'
PY2

# The assertions above pass just as well on a list kept by hand,
# which is what stood here and fell behind. These two do not: a file the
# skeleton never shipped, and one under the archive the map calls
# not normative.
printf '# Context\n\nWhat this project sits inside.\n' > specs/03-context.md
mkdir -p specs/archive
printf '# Old\n\nAbsorbed.\n' > specs/archive/absorbed.md
./srs-dd/spec page >/dev/null
python3 - <<'PY2'
page = open('.srs-site/index.html', encoding='utf-8').read()
listing = page[page.index('<h2>Documents</h2>'):]
listing = listing[:listing.index('</ul>')]
assert '03-context.md' in listing, 'a file added to specs/ is not offered'
assert 'absorbed.md' not in listing, 'the archive reached the list'
PY2
rm -f specs/03-context.md specs/archive/absorbed.md
./srs-dd/spec page >/dev/null
echo "view-smoke: the page offers every file that carries no requirements"

# Search and filters are two of the five things FR-VIEW-060 names, and
# neither was asserted: the aside could have lost either one with every
# check here still green. The limit is the graph's limit — what is proved is
# the markup and the wiring, not the filtering, which happens in a browser
# this project does not depend on.
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
assert '<input id="search"' in page, 'the search box is gone'
assert "getElementById('search')" in page and \
    "search.addEventListener('input'" in page, 'the search box controls nothing'
assert '__FILTERS__' not in page, 'the filter placeholder was never substituted'
for key in ('status', 'type', 'area', 'file'):
    assert re.search(r'<span class="chip"[^>]*data-key="%s"' % key, page), \
        'no filter chips for %s' % key
assert "querySelectorAll('.chip')" in page and \
    "chip.addEventListener('click'" in page, 'the chips are not controls'
PY2

# srs-end: FR-VIEW-260
# --- verifies: FR-VIEW-410 — the filter by file offers every file as a choice of
# --- its own, named by its path under specs/: two files of one name in two
# --- directories are two buttons, each card carries the key of its own, and a
# --- file directly under specs/ keeps its plain name.
mkdir -p specs/one specs/two
printf '### FR-CORE-910 — In one\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\n```\n\nThe system **shall** be in one.\n' > specs/one/storage.md
printf '### FR-CORE-920 — In two\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\ndepends_on: [FR-CORE-910]\n```\n\nThe system **shall** be in two.\n' > specs/two/storage.md
./srs-dd/spec page >/dev/null
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
chips = dict(re.findall(r'data-key="file" data-value="([^"]*)">[^<]*<span class="n">(\d+)</span>', page))
assert chips.get('one/storage.md') == '1' and chips.get('two/storage.md') == '1', \
    'two files of one name are not two choices: %r' % chips
assert 'storage.md' not in chips, 'a file is still offered by its name alone: %r' % chips
assert '10-fr-core.md' in chips, 'a file directly under specs/ lost its plain name: %r' % chips
for rid, key in (('FR-CORE-910', 'one/storage.md'), ('FR-CORE-920', 'two/storage.md')):
    assert re.search(r'data-id="%s"[^>]*data-file="%s"' % (rid, re.escape(key)), page), \
        '%s does not carry the key of its file' % rid
PY2
rm -rf specs/one specs/two
./srs-dd/spec page >/dev/null
echo "view-smoke: the filter by file names every file by its path under specs/"

# srs-end: FR-VIEW-410
# verifies: FR-VIEW-070
# Deterministic output: no timestamps, so two runs must be identical.
cp .srs-site/index.html $WORK/first.html
./srs-dd/spec page >/dev/null
cmp $WORK/first.html .srs-site/index.html

# srs-end: FR-VIEW-070
# verifies: FR-VIEW-190
# The dashboard counts every status (FR-VIEW-190). `withdrawn` is one of
# them, and a lifecycle that lost it would show up here as a census the
# page cannot render.
# The fixture stands at
# two deferred and one implemented, which leaves three statuses carried by
# nobody — and those are the half of the rule that matters, because a
# census of whatever happens to be present passes the other half without
# meaning to.
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
section = page[page.index('<section id="view-dash"'):]
section = section[:section.index('</section>')]
# Expected counts come from the model rather than from constants: the
# fixture leans on whatever status the installer gives its placeholder, and
# a hard-coded number would fail here naming the dashboard when what moved
# was srs_init.py. The two sides are still independent — the page's census
# is rendered by render_dashboard, this reads what load_model parsed.
import json
model = json.load(open(WORK + '/model.json'))
expected = {}
for entry in model['requirements']:
    expected[entry['status']] = expected.get(entry['status'], 0) + 1
for status in ('draft', 'deferred', 'partial', 'implemented', 'superseded',
               'withdrawn'):
    found = re.search(r'st-%s">%s</span></td><td>(\d+)</td>'
                      % (status, status), section)
    assert found, 'the dashboard gives no count for %s' % status
    assert int(found.group(1)) == expected.get(status, 0), \
        'the dashboard counts %s as %s, the model says %d' \
        % (status, found.group(1), expected.get(status, 0))
# Three of the six are carried by nobody here, which is the half of the
# rule a census of whatever happens to be present would pass by accident.
assert len([s for s in ('draft', 'deferred', 'partial', 'implemented',
                        'superseded', 'withdrawn')
            if not expected.get(s)]) >= 3, \
    'the fixture no longer exercises statuses that nothing carries'
PY2

# srs-end: FR-VIEW-190
# verifies: FR-VIEW-200
# The coverage gaps are on the page, not only in the terminal
# (FR-VIEW-200). The --coverage assertion above reads standard output and
# says nothing about what the page carries; the lists are checked by their
# headings and by an entry underneath one of them, or a dashboard emitting
# four empty sections would pass.
python3 - <<'PY2'
page = open('.srs-site/index.html', encoding='utf-8').read()
section = page[page.index('<section id="view-dash"'):]
section = section[:section.index('</section>')]
for heading in ('Realized without listed tests',
                'Draft with code',
                'Realized but resting on a draft',
                'Code files no requirement references'):
    assert heading in section, 'the dashboard dropped: %s' % heading
# FR-CORE-020 is implemented and lists no test, so the first gap has it.
untested = section[section.index('Realized without listed tests'):]
untested = untested[:untested.index('<h2>', 1)]
assert 'FR-CORE-020' in untested, \
    'the gap lists are on the page but empty of what belongs in them'
PY2

# Baselines: a second one, so there is a pair to compare.
python3 - <<'PY2'
path = 'specs/10-fr-core.md'
text = open(path, encoding='utf-8').read()
open(path, 'w', encoding='utf-8').write(
    text.replace('status: deferred', 'status: implemented', 1)
        .replace('code: []', 'code: [src/app.py]', 1))
PY2
python3 - <<'PY3'
import re
path = 'specs/92-baselines.md'
text = open(path, encoding='utf-8').read()
anchor = re.search(r'^\|---\|---\|---\|---\|$', text, re.M)
row = '| 0.0.2 | 2026-01-02 | `spec/v0.0.2` | One requirement realized. |'
open(path, 'w', encoding='utf-8').write(
    text[:anchor.end()] + '\n' + row + text[anchor.end():])
PY3
git add -A
git -c user.email=ci@example.com -c user.name=CI commit -qm second
git tag spec/v0.0.2
./srs-dd/spec page 

# srs-end: FR-VIEW-200
# verifies: FR-VIEW-090
# The page says what it is showing (FR-VIEW-090).
grep -q "baseline 0.0.2" .srs-site/index.html
# The version that generated it, not any version: a fixed "srs_check " is
# in the footer whatever number follows.
version=$(python3 -c "import sys; sys.dont_write_bytecode = True; sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools'); from srs_cli.read import parse; print(parse.__version__)")
grep -qF "srs_check $version" .srs-site/index.html \
    || { echo "FAIL FR-VIEW-090 — the page does not name the version that generated it ($version)"; exit 1; }

# srs-end: FR-VIEW-090
# verifies: FR-VIEW-100
# And carries a snapshot per baseline, with a picker over them
# (FR-VIEW-100). The comparison itself runs in the browser; what the
# suite can check is that the data it runs on is there and correct —
# byte for byte the same verdict git gives for the same pair.
grep -q 'id="base-from"' .srs-site/index.html
grep -q 'id="base-to"' .srs-site/index.html
python3 - <<'PY2'
import json, re, sys
# Before the import, not after: the loader writes __pycache__ as it
# resolves the module, and the assertion below forbids leaving any in
# the target — the same rule CONTRIBUTING states for the tools.
sys.dont_write_bytecode = True
sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
from srs_cli.read import view_model as v

page = open('.srs-site/index.html', encoding='utf-8').read()
data = json.loads(re.search(
    r'<script id="baselines-data" type="application/json">(.*?)</script>',
    page, re.S).group(1))
assert [d['version'] for d in data] == ['0.0.1', '0.0.2'], data
assert 'full' in data[0] and 'put' in data[1], 'later baselines are deltas'

def fold(index):
    # The page's snapshotAt, transliterated: the JS itself is not run
    # here — no engine is a dependency of this project — but the data it
    # folds, and the verdict that folding yields, are checked against git.
    state = {}
    for step in data[:index + 1]:
        if 'full' in step:
            state = dict(step['full'])
            continue
        for rid in step.get('drop', []):
            state.pop(rid, None)
        state.update(step.get('put', {}))
    return state

# The page's own two lists. Kept short here this comparison would agree
# with a page carrying less than --diff does, so they are read back out of
# the page as well: a snapshot missing a field, or a script that stopped
# comparing one, are two ways to lose the same answer and this fixture is
# a transliteration of the script rather than the script itself.
FLAT = ['title', 'status', 'verification', 'statement', 'superseded_by']
LIST = ['code', 'tests', 'derives_from', 'depends_on', 'refines',
        'conflicts_with', 'exempt']
for name, mine in (('FLAT_FIELDS', FLAT), ('LIST_FIELDS', LIST)):
    theirs = re.search(r'var %s = (\[[^;]*\]);' % name, page).group(1)
    theirs = [f.strip().strip("'") for f in theirs.strip('[]').split(',')]
    assert sorted(theirs) == sorted(mine), \
        'the page compares %s, this fixture %s' % (sorted(theirs), sorted(mine))
a, b = fold(0), fold(1)
missing = [f for f in FLAT + LIST if f not in a[sorted(a)[0]]]
assert not missing, \
    'the page carries no %s per requirement, so its comparison cannot see ' \
    'a change to one' % missing
from_page = (sorted(i for i in b if i not in a),
             sorted(i for i in a if i not in b),
             sorted(i for i in set(a) & set(b)
                    if [f for f in FLAT + LIST if a[i][f] != b[i][f]]))
ref = v.Difference(v.Revision('spec/v0.0.1').model(),
                   v.Revision('spec/v0.0.2').model()).data()
from_git = (sorted(e['id'] for e in ref['added']),
            sorted(e['id'] for e in ref['removed']),
            sorted(c['entry']['id'] for c in ref['changed']))
assert from_page == from_git, (from_page, from_git)
# Every list non-empty, or the comparison is two empty lists agreeing with
# each other: the pair adds, drops and rewrites a requirement, and the page
# has to show all three the way `--diff` does.
assert all(from_page), \
    'the fixture added, removed and changed; the pair must show all three'
PY2

# The graph can be explored: the page carries the stage to pan, the box
# size edges are recomputed from, and the handlers. The gestures
# themselves are not exercised — no browser is a dependency of this
# project — so what is checked is that nothing silently dropped out.
python3 - <<'PY2'
page = open('.srs-site/index.html', encoding='utf-8').read()
for token in ('id="graph-stage"', 'data-nw=', "getElementById('graph-svg')",
              "addEventListener('wheel'", "addEventListener('pointerdown'",
              '#graph-svg.focused', 'id="graph-reset"', 'getScreenCTM',
              'toDrawing('):
    assert token in page, 'the graph lost %s' % token
# The canvas is the panel, not the drawing: sized in CSS, with no width or
# height baked in from the content, or a small specification gets a postage
# stamp to work in.
import re as _re
svg = _re.search(r'<svg id="graph-svg"[^>]*>', page).group(0)
assert ' width=' not in svg and ' height=' not in svg, svg
assert 'viewBox=' in svg and 'preserveAspectRatio=' in svg, svg
assert 'height: 70vh' in page
# The zoom anchor goes through the inverse matrix, not through the scale
# alone: the drawing is centred in the panel, and dividing by the scale
# ignores that margin.
assert 'getBoundingClientRect' not in page.split("addEventListener('wheel'")[1][:400], \
    'the wheel handler is measuring the element instead of inverting the matrix'
# Pointer events, not mouse ones: the CSS turns native scrolling off, so
# handling only mice would leave a touch device unable to move the graph.
assert "addEventListener('mousedown'" not in page, 'mouse-only dragging is back'
assert 'touch-action' in page
PY2

# A lane is an area and a row is a number: position is arithmetic, so the
# drawing needs no heuristic kept stable for it (ADR-0012). Checked on the
# rendered page rather than on a fixture, because the arithmetic is not
# where this can go wrong — the grouping is.
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
nodes = re.findall(r'<g class="node[^"]*"[^>]*data-id="([^"]+)"[^>]*'
                   r'data-area="([^"]+)" data-x="(\d+)" data-y="(\d+)" '
                   r'data-x0="(\d+)" data-y0="(\d+)"', page)
assert nodes, 'no nodes carry an area'
lanes = {}
for rid, area, x, y, x0, y0 in nodes:
    assert rid.split('-')[1] == area, (rid, area)
    assert (x, y) == (x0, y0), 'a node is not drawn where it belongs'
    lanes.setdefault(area, set()).add(x)
for area, xs in lanes.items():
    assert len(xs) == 1, 'area %s is spread over %d columns' % (area, len(xs))
assert len(set().union(*lanes.values())) == len(lanes), 'two areas share a column'

# srs-end: FR-VIEW-100
# verifies: FR-VIEW-110
# Every lane declared in the configuration and holding a linked requirement
# has a header, and the header is what folds the column away (FR-VIEW-110).
headers = re.findall(r'<g class="lane" data-area="([^"]+)" data-x="\d+" '
                     r'data-y="\d+" data-h="(\d+)"', page)
assert set(a for a, _h in headers) == set(lanes), (headers, sorted(lanes))
assert len(headers) == len(set(headers)), 'a lane is drawn twice'
for token in ("querySelectorAll('g.lane')", "classList.toggle('collapsed'",
              "dataset.x0", 'edgePath(', 'LANE_FOLD_H'):
    assert token in page, 'collapsing an area lost %s' % token
# The header is the control and the backdrop is decoration. Catching the
# click on the backdrop folded an area away when the reader clicked in the
# gap between two boxes; and a drag is a movement past a threshold, because
# counting a one-pixel nudge as one swallowed the click it belonged to and
# left the control working on every second attempt.
assert re.search(r'<rect class="lane-head"', page), 'the lane header is gone'
assert re.search(r'\.lane-band \{[^}]*pointer-events: none', page), \
    'the backdrop takes clicks again'
assert 'DRAG_SLOP' in page and re.search(r'>\s*DRAG_SLOP', page), \
    'any movement counts as a drag again'
# The capture is taken when a drag starts, never on pointerdown. While an
# element holds the pointer capture the browser dispatches the click to it
# instead of to the descendant under the cursor, so capturing up front sent
# every click to the canvas and no node or lane header ever saw one. The
# handlers were all present the whole time, which is exactly why this is
# asserted on where the call sits rather than on whether it exists.
down = page.split("addEventListener('pointerdown'")[1]
down = down[:down.index("addEventListener('pointermove'")]
assert 'setPointerCapture' not in down, \
    'the canvas captures the pointer before a drag, which steals every click'
move = page.split("addEventListener('pointermove'")[1][:700]
assert 'setPointerCapture' in move, 'a drag no longer keeps the pointer'
# The band shrinks with the column, and its full height is on the lane so
# unfolding can put it back — without that a collapsed area leaves an empty
# stripe exactly where the reader asked for the space.
assert "band.setAttribute('height'" in page and 'lane.dataset.h' in page, \
    'a collapsed lane no longer shrinks to a block'
# Returning the view returns the folded columns too (FR-VIEW-110): the
# reset handler has to go through the same function the header uses.
after_reset = page.split("getElementById('graph-reset')")[1][:600]
assert 'setLane(' in after_reset, 'reset view leaves the folded areas folded'
# An edge is walkable from either end. Built one way, "the neighbourhood
# of this requirement" quietly means "what it points at", and a reader
# who asks about a leaf gets the leaf — with every handler, control and
# class still present, which is why this counts the two pushes rather
# than looking for the index at all.
built = page[page.index('var neighbours = {}'):]
built = built[:built.index('function narrow(')]
assert built.count('.push(') == 2, \
    'the neighbour index is built in one direction again'
# And a pointer resting on a node is one of the two ways the graph is
# explored; the wheel and the drag above are the other.
assert "addEventListener('pointerenter'" in page, \
    'a node no longer answers a pointer resting on it'

# srs-end: FR-VIEW-110
# verifies: FR-VIEW-180
# The status is the node's colour (FR-VIEW-180). The class alone proves
# nothing — it sat on every node for two releases while a stroke named in
# the rule painted over it, so what is asserted is the mechanism: the box
# takes its colour from the node, and the node's class supplies one.
assert 'stroke: currentColor' in page and 'fill: currentColor' in page, \
    'the node box no longer takes its colour from its status class'
assert not re.search(r'\.graph \.node rect \{[^}]*stroke: var\(--line\)', page), \
    'a neutral stroke is painting over the status colour again'
for status in ('draft', 'deferred', 'partial', 'implemented', 'superseded',
               'withdrawn'):
    assert re.search(r'\.st-%s \{ color: var\(--%s\)' % (status, status), page), \
        'no colour for status %s' % status
    assert re.search(r'<span class="key st-%s">.{0,40}%s</span>'
                     % (status, status), page), \
        'the legend does not name %s' % status
# Both legends are lists and read down the rail; neither floats over the
# drawing, where they covered the first column and the reader panned the
# graph out from under them.
assert 'id="graph-rail"' in page, 'the legends are back on top of the graph'
assert not re.search(r'#graph-(legend|controls) \{[^}]*position: absolute', page)
assert re.search(r'#graph-legend \{[^}]*flex-direction: column', page), \
    'the status legend runs across instead of down'
assert re.search(r'#graph-controls \{[^}]*flex-direction: column', page), \
    'the controls run across instead of down'
for field in ('derives_from', 'refines', 'depends_on', 'conflicts_with'):
    assert '<line class="edge %s"' % field in page, \
        'the legend has no swatch for %s' % field
    # srs-end: FR-VIEW-180
    # verifies: FR-VIEW-160
    # And the reader can leave that kind out (FR-VIEW-160). The suite runs
    # no browser, so what is asserted is the mechanism end to end: a swatch
    # that is a control, a rule that hides the kind when the drawing carries
    # its class, and a handler that puts the class there. The drawing half
    # of this requirement was built and marked implemented while this half
    # was never written — a control belonging to FR-VIEW-150 stood in for it.
    assert re.search(r'class="key kind"[^>]*aria-pressed="true"[^>]*'
                     r'data-kind="%s"' % field, page), \
        'the swatch for %s is not a control' % field
    assert '#graph-svg.hide-%s .edge.%s { display: none; }' % (field, field) \
        in page, 'nothing hides %s when the drawing is told to' % field
assert "classList.toggle('hide-' + kind" in page, \
    'the swatches are controls that control nothing'
# Reset restores the kinds too. The button already argued the principle for
# folded columns — a reader who cannot find the way back is worse off than
# before — and a dimmed swatch is easier to overlook than a missing column.
after_reset_kinds = page.split("getElementById('graph-reset')")[1][:900]
assert "remove('hide-' + key.dataset.kind)" in after_reset_kinds, \
    'reset view leaves the hidden link kinds hidden'
# Colour is not the only channel: the tooltip says the status in words.
assert re.search(r'<title>[^<]+\((draft|deferred|partial|implemented|'
                 r'superseded)\)</title>', page), \
    'a node no longer carries its status as a word'
PY2

# srs-end: FR-VIEW-160
# verifies: FR-VIEW-130
# The views that name a requirement in the rendered file name it in a way
# the page can follow (FR-VIEW-130). Baselines are not among them: that
# list is built in the page from the embedded snapshots, so there is
# nothing static to assert. The following of a link is browser behaviour
# and is inspected, not tested.
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
for name in ('view-dash', 'view-graph'):
    section = page[page.index('<section id="%s"' % name):]
    section = section[:section.index('</section>')]
    assert re.search(r'(href="#|data-id=")FR-CORE-0', section), \
        '%s names no requirement to reach' % name
# Reaching it is the other half, and the half a filter can take away: the
# card the link names may be hidden by the search box or a chip, so the
# jump clears both before scrolling. Without that the reader follows a
# link from the dashboard and lands on a page that scrolled nowhere.
jump = page.split('function jump(')[1][:800]
assert 'card.hidden' in jump and "search.value = ''" in jump \
        and "setAttribute('aria-pressed', 'false')" in jump, \
    'a link into a filtered-out card no longer clears what hides it'
PY2

# Every kind of link is drawn, and told apart by its own class
# (FR-VIEW-160). The class is the only thing on an edge: nothing marks a
# direction any more, because with a lane for an area and a row for a
# number no direction claims to be the forward one (ADR-0012).
# A drawn edge is a <path>; the legend draws a <line> for every kind
# whether or not an edge of it exists, so the element has to be named.
grep -q '<path class="edge derives_from"' .srs-site/index.html \
    || { echo "FAIL FR-VIEW-160 — no derives_from edge is drawn"; exit 1; }
grep -q '<path class="edge depends_on"' .srs-site/index.html \
    || { echo "FAIL FR-VIEW-160 — no depends_on edge is drawn"; exit 1; }
python3 - <<'PY3'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
assert 'class="edge back"' not in page, 'an edge lost its kind to `back`'
# An edge inside one lane bows out; a straight line would run underneath
# every box between its ends. The rule is written twice — here and in the
# script that redraws an edge when an area is collapsed — so both copies
# have to be present, or an edge changes shape as the reader watches.
bowed = re.findall(r'<path class="edge [^"]*"[^>]*d="M [^"]*Q', page)
assert bowed, 'no intra-lane edge bows past what is between its ends'
assert 'Math.min(BOW_MAX' in page, 'the script lost its copy of the bow'
PY3
# srs-end: FR-VIEW-130
# verifies: FR-VIEW-425
# The link the terminal card prints, printed on the page as a link that can
# be followed: the record is reachable from the requirement it names, and
# that requirement is the only end the link is not written at.
{ printf '# ADR-0003 — The page names it\n\n'
  printf -- '- **Status:** accepted\n'
  printf -- '- **Related requirements:** FR-CORE-010\n'
} > specs/adr/0003-the-page-names-it.md
./srs-dd/spec page >/dev/null
python3 - <<'PY4'
page = open('.srs-site/index.html', encoding='utf-8').read()


def card(rid):
    part = page[page.index('<article id="%s"' % rid):]
    return part[:part.index('</article>')]


named = card('FR-CORE-010')
assert 'ADR-0003 — The page names it' in named, named
assert '(accepted)' in named, named
assert 'specs/adr/0003-the-page-names-it.md"' in named, named
assert 'ADR-0003' not in card('FR-CORE-020'), card('FR-CORE-020')
PY4
rm -f specs/adr/0003-the-page-names-it.md
./srs-dd/spec page >/dev/null
echo "view-smoke: the page's card names the decisions that name the requirement, linked"

# srs-end: FR-VIEW-425
# verifies: FR-VIEW-150
# And the reader can narrow the drawing to one requirement's surroundings
# (FR-VIEW-150): the controls and the walk that hides the rest are there.
grep -q 'id="graph-root"' .srs-site/index.html
grep -q 'id="graph-depth"' .srs-site/index.html
grep -q 'function narrow(' .srs-site/index.html
# The control has to reach the walk. A depth read once and then ignored
# leaves all three settings drawing the same picture, and every token
# above is still there while it does.
grep -q 'var limit = depthSel ? +depthSel.value : 2;' .srs-site/index.html
grep -q 'while (step < limit) {' .srs-site/index.html

# srs-end: FR-VIEW-150
# verifies: FR-VIEW-140
# --open renders and opens in one act (FR-VIEW-140). No browser is a
# dependency of this project, but the opening itself need not go unwatched:
# $BROWSER names the command the standard library runs, and it runs it with
# the URL as an argument and waits for it, so a recorder script leaves the
# answer on disk. BROWSER pointed at a no-op before, and the assertions were
# that a page was written — which is FR-VIEW-060 and says nothing about
# opening it. The recorder's name must not be a browser the standard library
# knows, or it would substitute its own handler for the script.
cat > $WORK/srs-open-recorder <<'SH'
#!/bin/sh
printf '%s' "$1" > "${SRS_DD_WORK:-/tmp}/v-opened"
SH
chmod +x $WORK/srs-open-recorder
rm -f $WORK/v-open.html $WORK/v-opened
BROWSER=$WORK/srs-open-recorder ./srs-dd/spec page \
    $WORK/v-open.html --open > $WORK/v-open.log
grep -q 'Page written' $WORK/v-open.log
test -s $WORK/v-open.html
test "$(cat $WORK/v-opened)" = "file://$WORK/v-open.html"
# Without a path it renders the default one, and opens that one, so the
# whole act is one word. The path is matched rather than compared: the
# working directory here is reached through a symlink on macOS, and the
# tool resolves it while the shell does not.
rm -rf .srs-site; rm -f $WORK/v-opened
BROWSER=$WORK/srs-open-recorder ./srs-dd/spec page --open > $WORK/v-open2.log
test -s .srs-site/index.html
grep -qE '^file:///.*/\.srs-site/index\.html$' $WORK/v-opened
rm -f $WORK/srs-open-recorder

# A checkout without history — what CI gives by default — must not invent
# baselines out of the one commit it has. The log still names them, so the
# page says they could not be read rather than showing six identical
# snapshots that agree nothing ever changed.
rm -rf $WORK/srs-view-shallow
git clone --quiet --depth 1 --no-tags "file://$WORK/srs-view" $WORK/srs-view-shallow
(
  cd $WORK/srs-view-shallow
  ./srs-dd/spec page shallow/index.html >/dev/null
  grep -q 'baselines are recorded' shallow/index.html
  grep -q 'fetch-depth: 0' shallow/index.html
  # No picker, and no snapshot data to compare with.
  absent 'id="base-from"' shallow/index.html
  grep -q '<script id="baselines-data" type="application/json">\[\]' \
      shallow/index.html
  # The current baseline is read from the log, which needs no history.
  grep -q 'baseline 0.0.2' shallow/index.html
  python3 - <<'PY0'
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
from srs_cli.read.view_model import Baselines
assert Baselines().logged() == ['0.0.1', '0.0.2'], 'the log still reads'
assert all(Baselines().revision(v) is None
           for v in Baselines().logged()), \
    'a shallow checkout cannot locate a baseline, and must not claim to'
PY0
)

# The third coverage gap is counted by requirement, not by link
# (FR-VIEW-040 names requirements). Its own target: the fixture above has
# turned every draft into a deferred by the time --coverage runs, so there
# is nothing left there to rest on.
rm -rf $WORK/srs-view-resting
python3 "$FRAMEWORK/tools/srs_init.py" $WORK/srs-view-resting \
    --defaults --ci none >/dev/null
cat >> $WORK/srs-view-resting/specs/10-fr-core.md <<'MD'

### FR-CORE-040 — Rests on two drafts at once

```yaml
status: implemented
verification: I
created: 2026-01-05
derives_from: [FR-CORE-050]
depends_on: [FR-CORE-060]
code: [src/app.py]
```

The system **shall** rest on two drafts at once.

### FR-CORE-050 — A draft it derives from

```yaml
status: draft
verification: I
created: 2026-01-05
```

The system **shall** stand in for an unapproved parent.

### FR-CORE-060 — A draft it depends on

```yaml
status: draft
verification: I
created: 2026-01-05
code: [src/ahead.py]
```

The system **shall** stand in for an unapproved dependency.
MD
(
  cd $WORK/srs-view-resting
  mkdir -p src && printf 'x\n' > src/app.py && printf 'y\n' > src/ahead.py
  ./srs-dd/spec coverage > $WORK/v-resting.log
  # One requirement, both of its links. Counting the lines said two.
  grep -q "^Realized but resting on a draft: 1$" $WORK/v-resting.log
  sed -n '/^Realized but resting on a draft:/,/^Code files/p' $WORK/v-resting.log > $WORK/v-resting-gap.log
  grep -q "^  derives_from: \[FR-CORE-050\]  # FR-CORE-050 draft$" $WORK/v-resting-gap.log
  grep -q "^  depends_on: \[FR-CORE-060\]  # FR-CORE-060 draft$" $WORK/v-resting-gap.log
  # One block for the requirement, not one per link it rests on.
  [ "$(grep -c "^FR-CORE-040:$" $WORK/v-resting-gap.log)" = 1 ]
  # This target is also the only one where the second and third gaps have
  # anything in them: the main fixture turns every draft into a deferred
  # before the page is rendered, so there the two are checked by their
  # headings alone and could be emitted empty without failing (FR-VIEW-200).
  ./srs-dd/spec page >/dev/null
  python3 - <<'PY3'
page = open('.srs-site/index.html', encoding='utf-8').read()
sec = page[page.index('<section id="view-dash"'):]
sec = sec[:sec.index('</section>')]
def gap(heading):
    part = sec[sec.index(heading):]
    return part[:part.index('<h2>', 1)]
ahead = gap('Draft with code')
assert 'FR-CORE-060' in ahead, 'the draft carrying code is not listed'
resting = gap('Realized but resting on a draft')
assert 'FR-CORE-040' in resting, 'the requirement resting on a draft is not listed'
assert 'FR-CORE-050' not in resting and 'FR-CORE-060' not in resting, \
    'the page lists the drafts rested on instead of the requirement resting'
PY3
)

# srs-end: FR-VIEW-140
# verifies: FR-VIEW-210
# What outlived a cancelled requirement is on the page (FR-VIEW-210). Its
# own target: the fixture above never cancels anything, and this project's
# own specification has no cancelled requirement either, so the section
# would render empty wherever else it were asked for. Three kinds in one
# go, because a section built from one of them reads as done.
rm -rf $WORK/srs-view-outlived
python3 "$FRAMEWORK/tools/srs_init.py" $WORK/srs-view-outlived \
    --defaults --ci none >/dev/null
cat >> $WORK/srs-view-outlived/specs/10-fr-core.md <<'MD'

### FR-CORE-070 — Withdrawn, and its file stayed

```yaml
status: withdrawn
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]
code: [src/dropped.py]
```

The system **shall** have done something dropped.

### FR-CORE-080 — Live, and still standing on it

```yaml
status: implemented
verification: I
created: 2026-01-05
depends_on: [FR-CORE-070]
code: [src/live.py]
```

The system **shall** stand on what was withdrawn.
MD
(
  cd $WORK/srs-view-outlived
  mkdir -p src && printf 'x\n' > src/dropped.py
  # srs-ignore: fixtures written into the target, not claims about this repo
  printf '# implements: FR-CORE-080\n# implements: FR-CORE-070\n' > src/live.py  # srs-ignore
  ./srs-dd/spec page >/dev/null
  python3 - <<'PY3'
page = open('.srs-site/index.html', encoding='utf-8').read()
sec = page[page.index('<section id="view-dash"'):]
sec = sec[:sec.index('</section>')]
heading = 'Still pointing at a cancelled requirement'
assert heading in sec, 'the dashboard has no section for what outlived a cancellation'
part = sec[sec.index(heading):]
part = part[:part.index('<h2>', 1)]
# One entry per kind: a live requirement whose link survived its target, a
# file the withdrawal left behind, an annotation still naming the dead one.
assert 'FR-CORE-080' in part and 'depends_on' in part, \
    'a live requirement standing on a cancelled one is not listed'
assert 'src/dropped.py' in part, 'the file left by the withdrawal is not listed'
assert 'src/live.py' in part and 'annotated' in part, \
    'the annotation still naming the cancelled requirement is not listed'
# Reachable like every other view (FR-VIEW-130): the identifiers are links.
assert 'href="#FR-CORE-070"' in part, \
    'the cancelled requirement is named but cannot be followed'
PY3
)

# The baseline row is printed ready to paste, and names the previous
# baseline it was computed against.
./srs-dd/spec baseline 0.0.3 --row --date 2026-01-02 > $WORK/v-row.log
grep -q '^| 0.0.3 | 2026-01-02 | `spec/v0.0.3` |' $WORK/v-row.log
# It names the baseline it was computed against — whether anything
# changed since it or not.
grep -q '0.0.2' $WORK/v-row.log
grep -q 'requirements' $WORK/v-row.log

# No two functions in the page's script share a name. One declared inside
# a block is also assigned to the enclosing function's binding of the same
# name, so a duplicate silently replaces the other: the graph's transform
# and the filters were both called `apply`, and every filter click moved
# the graph instead. Nothing in a browser reports this, and no suite that
# only reads markup can see it — but the script is text, and text can be
# counted.
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
js = re.search(r'<script>\n(.*?)</script>', page, re.S).group(1)
names = re.findall(r'\bfunction\s+(\w+)\s*\(', js)
dupes = sorted({n for n in names if names.count(n) > 1})
assert not dupes, 'two functions share a name: %s' % dupes
PY2

# The page is text. A NUL byte makes grep, diff and every editor treat it
# as binary — and it got there because an escape written for JavaScript was
# eaten by the Python string carrying the script.
python3 - <<'PY2'
data = open('.srs-site/index.html', 'rb').read()
assert b'\x00' not in data, 'the page carries NUL bytes'
PY2

# srs-end: FR-VIEW-210
# verifies: FR-VIEW-230
# The page reaches a reader who has neither srs-dd/standard.md nor
# specs/50-verification.md, so every mark on a card answers for itself or is
# named where the marks are listed. Asserted over what the page actually
# draws rather than against a list written here: a mark added to the cards
# and explained nowhere is how this breaks, and a fixed list still passes.
python3 - <<'PY2'
import re
page = open('.srs-site/index.html', encoding='utf-8').read()
found = re.search(r'class="notation">(.*?)</p>', page, re.S)
assert found, 'the requirement list carries no legend for its marks'
legend = found.group(1)
badges = re.findall(r'<span class="(badge[^"]*)"[^>]*>([^<]+)</span>', page)
assert badges, 'no badge on any card'
letters = 0
for cls, body in badges:
    body = body.strip()
    if cls == 'badge':                      # the verification method
        letters += 1
        assert '<b>%s</b>' % body in legend, \
            'the page draws the letter %r and the legend does not name it' % body
    else:                                   # status and change badges
        assert len(body) > 1, \
            'the badge %r neither spells itself nor is in the legend' % body
assert letters, 'no verification letter is drawn, so nothing was checked'
# And the mark itself answers where the reader's eye already is. Filtering
# leaves the legend on screen — only cards carry `hidden` — but the list is
# long, and a letter met two hundred requirements below the legend is a
# letter the reader would have to scroll back to look up.
titled = re.findall(r'<span class="badge" title="([^"]*)">', page)
assert titled and all(t.strip() for t in titled), \
    'a verification letter carries no title of its own'
PY2
echo "view-smoke: every mark on a requirement card is explained"

# A viewer run must not litter the target with bytecode.
test -z "$(find . -name __pycache__)" \
    || { echo "FAIL FR-VIEW-080 — a viewer run left bytecode behind"; find . -name __pycache__; exit 1; }

# srs-end: FR-VIEW-230
# verifies: FR-VIEW-080
# Nor may it write into specs/ (FR-VIEW-080). That half of the prohibition
# went unasserted while the bytecode half above stood in for it: the viewer
# could have started regenerating the matrix, as the checker does, and every
# suite here would have stayed green. Every mode, because only some of them
# have any reason to touch a file at all.
find specs -type f | sort | xargs cksum > $WORK/v-specs-before
for mode in "list" "show FR-CORE-010" "show --tree FR-CORE-010" "show FR-CORE-020 --tree --up" \
            "list --code src/app.py" "coverage" "diff spec/v0.0.1" \
            "baseline 9.9.9 --row --date 2026-01-01" "model $WORK/v-nowrite.json" \
            "page $WORK/v-nowrite.html" "list --grep shall" "areas" \
            "cite FR-CORE-010" "vocabulary" "list --statements" \
            "show FR-CORE-010 --where" "show FR-CORE-010 --source" \
            "graph $WORK/v-nowrite.svg"; do
    # Word splitting is the point — each entry is a whole invocation. Errors
    # are not swallowed: a mode that fails writes nothing, so tolerating it
    # would leave this comparison passing for exactly the mode that broke.
    # shellcheck disable=SC2086
    ./srs-dd/spec $mode >/dev/null 2>&1
done
find specs -type f | sort | xargs cksum > $WORK/v-specs-after
diff $WORK/v-specs-before $WORK/v-specs-after \
    || { echo "the viewer modified specs/"; exit 1; }
# And the bytecode half over the same runs: the check above this block ran
# before most of them.
test -z "$(find . -name __pycache__)" \
    || { echo "FAIL FR-VIEW-080 — a viewer mode left bytecode behind"; find . -name __pycache__; exit 1; }

# srs-end: FR-VIEW-080
# --- verifies: IF-VIEW-010 — every field of the block, not only the ones
# --- this viewer has heard of. The format permits a key it declares
# --- neither required nor optional, so a block legitimately carries keys
# --- nothing here knows; dropping them published a model that was not the
# --- block's fields, and the register beside specs/ reads requirements
# --- through this and nothing else.
UNK=$WORK/srs-view-unknown
rm -rf "$UNK"; mkdir -p "$UNK/srs-dd/tools" "$UNK/specs"
engine_into "$UNK/srs-dd/tools"
command_into "$UNK/srs-dd"
printf '{"areas": {"CORE": {}}, "rules": {"unknown-key": "off"}}\n' \
    > "$UNK/specs/srs-config.json"
{ printf '# c\n\n### FR-CORE-010 — X\n\n'
  printf '```yaml\nstatus: deferred\nverification: T\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: []\n'
  printf 'tests: []\ncreated: 2026-08-21\n```\n\n'
  printf 'The system **shall** act.\n'
} > "$UNK/specs/10-fr-core.md"
( cd "$UNK" && ./srs-dd/spec model ) > $WORK/unknown-key.json 2>/dev/null
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
r = json.load(open(WORK + '/unknown-key.json'))['requirements'][0]
assert r.get('created') == '2026-08-21', \
    'a key the viewer does not know was dropped from the published model'
assert r['title'] == 'X', \
    'a block key overwrote a field computed from the heading'
PY
echo "view-smoke: an unknown block key reaches the published model"

# srs-end: IF-VIEW-010
# --- verifies: FR-VIEW-240 — the citation is printed, not typed. Its own
# --- project, like the fixture above: the form has to be asserted character
# --- for character, and a lab whose statuses are known is the only place
# --- that can be done. A cancelled requirement is here because the status
# --- is in the citation for the plan that names one.
CITE=$WORK/srs-view-cite
rm -rf "$CITE"; mkdir -p "$CITE/srs-dd/tools" "$CITE/specs"
engine_into "$CITE/srs-dd/tools"
command_into "$CITE/srs-dd"
printf '{"areas": {"CORE": {}}}\n' > "$CITE/specs/srs-config.json"
{ printf '# c\n\n### FR-CORE-010 — A live one\n\n'
  printf '```yaml\nstatus: implemented\nverification: T\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: [src/a.py]\n'
  printf 'tests: [t/a.sh]\ncreated: 2026-09-01\n```\n\n'
  printf 'The system **shall** act.\n\n'
  printf '### FR-CORE-020 — A cancelled one\n\n'
  printf '```yaml\nstatus: superseded\nsuperseded_by: FR-CORE-010\n'
  printf 'verification: T\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: []\n'
  printf 'tests: []\ncreated: 2026-09-01\n```\n\n'
  printf 'The system **shall** have acted.\n'
} > "$CITE/specs/10-fr-core.md"

( cd "$CITE" && ./srs-dd/spec cite FR-CORE-010 FR-CORE-020 ) \
    > $WORK/srs-cite.out
cat > $WORK/srs-cite.want <<'WANT'
FR-CORE-010 — A live one (implemented)
FR-CORE-020 — A cancelled one (superseded)
WANT
diff -u $WORK/srs-cite.want $WORK/srs-cite.out \
    || { echo "--cite printed something other than the form AGENTS.md asks"
         echo "for, or did not keep the order of its arguments"; exit 1; }
echo "view-smoke: --cite prints both requirements ready to paste"

# An identifier that resolves to nothing is refused the way the single
# requirement view refuses it: a line on stderr and a non-zero exit, so that
# a plan built from a citation cannot be built from a silent blank.
rc=0
( cd "$CITE" && ./srs-dd/spec cite FR-CORE-010 FR-CORE-990 ) \
    > $WORK/srs-cite-bad.out 2>$WORK/srs-cite-bad.err || rc=$?
[ "$rc" = 1 ] \
    || { echo "an unknown identifier left --cite with exit $rc"; exit 1; }
grep -q "no requirement FR-CORE-990" $WORK/srs-cite-bad.err \
    || { echo "--cite said nothing about what it could not resolve"; exit 1; }
grep -q "FR-CORE-010 — A live one" $WORK/srs-cite-bad.out \
    || { echo "--cite dropped the requirements it could resolve"; exit 1; }
echo "view-smoke: --cite refuses an identifier the specification does not carry"

# srs-end: FR-VIEW-240
# --- verifies: FR-VIEW-320 — a listed requirement is named by what a reader
# --- chooses it by: the identifier keying its block, its status and its
# --- title, and not the file it is written in.
( cd "$CITE" && ./srs-dd/spec list ) > $WORK/srs-list-file.out
grep -q "^FR-CORE-010:$" $WORK/srs-list-file.out \
    || { echo "--list did not key the block by the identifier"; cat $WORK/srs-list-file.out; exit 1; }
grep -q "^  status: implemented$" $WORK/srs-list-file.out \
    || { echo "--list printed no status for the requirement"; cat $WORK/srs-list-file.out; exit 1; }
grep -q "^  title: A live one$" $WORK/srs-list-file.out \
    || { echo "--list printed no title for the requirement"; cat $WORK/srs-list-file.out; exit 1; }
absent "10-fr-core" $WORK/srs-list-file.out
echo "view-smoke: --list names a requirement by its identifier, status and title, and not by its file"

# srs-end: FR-VIEW-320
# --- verifies: FR-VIEW-350 — a listing carries the statement of each
# --- requirement when asked, beneath its line, and never the rationale.
# --- Its own lab: one requirement with a rationale, so that its absence
# --- can be asserted, and one with no statement at all, so that the field
# --- asked for comes back absent rather than not at all.
STMT=$WORK/srs-view-stmt
rm -rf "$STMT"; cp -R "$CITE" "$STMT"; rm -rf "$STMT/specs/adr"
{ printf '\n### FR-CORE-030 — One with a rationale\n\n'
  printf '```yaml\nstatus: deferred\nverification: I\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: []\n'
  printf 'tests: []\ncreated: 2026-09-01\n```\n\n'
  printf 'When asked, the system **shall** answer with one sentence that is long enough to be wrapped by the viewer onto a second line.\n\n'
  printf '**Rationale.** Never printed in a list.\n\n'
  printf '### FR-CORE-040 — One with no statement\n\n'
  printf '```yaml\nstatus: draft\nverification: I\ncreated: 2026-01-05\n```\n'
} >> "$STMT/specs/10-fr-core.md"
mkdir -p "$STMT/src"
# srs-ignore: a fixture written into the lab, not a claim about this repository.
printf '# implements: FR-CORE-010\n' > "$STMT/src/a.py"  # srs-ignore

( cd "$STMT" && ./srs-dd/spec list --statements ) > $WORK/srs-stmt.out
cat > $WORK/srs-stmt.want <<'WANT'
FR-CORE-010:
  title: A live one
  status: implemented
  statement: |
    The system **shall** act.
FR-CORE-020:
  title: A cancelled one
  status: superseded
  statement: |
    The system **shall** have acted.
FR-CORE-030:
  title: One with a rationale
  status: deferred
  statement: |
    When asked, the system **shall** answer with one sentence that is long
    enough to be wrapped by the viewer onto a second line.
FR-CORE-040:
  title: One with no statement
  status: draft
  statement: N/A
WANT
diff -u $WORK/srs-stmt.want $WORK/srs-stmt.out \
    || { echo "--list --statements did not print each statement beneath its line, wrapped and indented, and absent for a record that has none"; exit 1; }
absent "Never printed in a list" $WORK/srs-stmt.out
echo "view-smoke: --list --statements prints the statement beneath each line and not the rationale"

# Without the flag the listing is the line of FR-VIEW-320 and nothing
# beneath it — the flag is the request, and a list that grew statements
# unasked would be the wrong answer to most questions the list is asked.
( cd "$STMT" && ./srs-dd/spec list ) > $WORK/srs-stmt-plain.out
absent "^    " $WORK/srs-stmt-plain.out
absent "shall" $WORK/srs-stmt-plain.out
echo "view-smoke: without --statements a listing prints what a reader chooses by and no more"

# Every listing, not only --list: the mode for a path, from the fields and
# from the annotations, and the mode for a line of a file.
( cd "$STMT" && ./srs-dd/spec list --code src/a.py --statements ) > $WORK/srs-stmt-code.out
grep -qF "    The system **shall** act." $WORK/srs-stmt-code.out \
    || { echo "--code --statements did not print the statement beneath the line"; cat $WORK/srs-stmt-code.out; exit 1; }
( cd "$STMT" && ./srs-dd/spec list --code src/a.py:1 --statements ) > $WORK/srs-stmt-line.out
grep -qF "    The system **shall** act." $WORK/srs-stmt-line.out \
    || { echo "--code PATH:LINE --statements did not print the statement beneath the line"; cat $WORK/srs-stmt-line.out; exit 1; }
# A filter that matches nothing says so exactly as it did, flag or no flag.
( cd "$STMT" && ./srs-dd/spec list --status withdrawn --statements ) > $WORK/srs-stmt-none.out
grep -q "^nothing matches$" $WORK/srs-stmt-none.out \
    || { echo "--statements over an empty selection printed something other than 'nothing matches'"; cat $WORK/srs-stmt-none.out; exit 1; }
# Twice, the same bytes (FR-VIEW-070).
( cd "$STMT" && ./srs-dd/spec list --statements ) > $WORK/srs-stmt-again.out
cmp -s $WORK/srs-stmt.out $WORK/srs-stmt-again.out \
    || { echo "--list --statements is not deterministic"; exit 1; }
echo "view-smoke: --statements holds in the path mode, the line mode and over an empty selection"

# srs-end: FR-VIEW-350
# --- verifies: FR-VIEW-360 — the vocabulary of the block is printed by the
# --- tool that enforces it: the checker's types, statuses, methods, fields
# --- and required fields, with the areas and modal verbs the project
# --- declares. Asserted character for character in the lab, whose
# --- configuration declares one area and nothing else — so every row below
# --- the areas is the format's own fallback, which is what a statement in
# --- that project would be read against.
( cd "$CITE" && ./srs-dd/spec vocabulary ) > $WORK/srs-vocab.out
cat > $WORK/srs-vocab.want <<'WANT'
types         FR NFR IF INV CON
statuses      draft deferred partial implemented superseded withdrawn
verification  T D I A
WANT
# The one row too wide for the line-width rule, which reads a heredoc body as
# source: written as the two literals that rule measures a line without, so the
# expected output stays the output and no line of this file is long.
printf '%s%s\n' "fields        title status verification superseded_by created " \
    "derives_from refines depends_on conflicts_with code tests exempt" >> $WORK/srs-vocab.want
cat >> $WORK/srs-vocab.want <<'WANT'
required      status verification created
areas         CORE
modal verbs   shall must should may
negations     not
rationale     Rationale
decision      Decision needed
code roots    src
test roots    tests
extensions    .py .ts .tsx .js .swift .kt .go .rs .java .c .cpp .h .m
WANT
diff -u $WORK/srs-vocab.want $WORK/srs-vocab.out \
    || { echo "--vocabulary did not print the checker's words, one kind per line"; exit 1; }
echo "view-smoke: --vocabulary prints the checker's vocabulary with the project's areas and verbs"

# The project's lexicon, not the framework's: verbs declared in the
# configuration are what is printed, in the order declared.
VOCAB=$WORK/srs-view-vocab
rm -rf "$VOCAB"; cp -R "$CITE" "$VOCAB"
printf '{"areas": {"ZWEI": {}, "EINS": {}}, "modal_verbs": ["muss", "soll"]}\n' > "$VOCAB/specs/srs-config.json"
( cd "$VOCAB" && ./srs-dd/spec vocabulary ) > $WORK/srs-vocab-de.out
grep -q "^areas         ZWEI EINS$" $WORK/srs-vocab-de.out \
    || { echo "--vocabulary did not print the project's areas in the order declared"; cat $WORK/srs-vocab-de.out; exit 1; }
grep -q "^modal verbs   muss soll$" $WORK/srs-vocab-de.out \
    || { echo "--vocabulary did not print the project's modal verbs"; cat $WORK/srs-vocab-de.out; exit 1; }
absent "shall" $WORK/srs-vocab-de.out
echo "view-smoke: --vocabulary prints the lexicon the project declared, not the default"

# --- verifies: FR-VIEW-480, FR-VIEW-490 — every setting the project declares,
# --- printed by the one reading that already prints the words a block may use.
# Seven of these keys had no reading at all, so a procedure needing one of
# them had the file and nothing else; and nothing the format does not define
# is printed, so a key a project wrote for itself reaches no reader here.
SETTINGS=$WORK/srs-view-settings
rm -rf "$SETTINGS"; cp -R "$CITE" "$SETTINGS"
cat > "$SETTINGS/specs/srs-config.json" <<'JSON'
{
  "areas": {"CORE": {"description": "Was der Kern tut"}, "UI": {}},
  "code_roots": ["src", "lib"],
  "test_roots": ["t"],
  "code_extensions": [".py", ".sh"],
  "rules": {"annotation-unended": "off"},
  "repo_url": "https://example.invalid/blob/main",
  "framework_url": "https://example.invalid/srs-dd",
  "project_name": "Beispiel",
  "line_width": 100,
  "modal_verbs": ["muss"],
  "negation_words": ["nicht"],
  "rationale_markers": ["Begruendung"],
  "private_note": "/home/somebody/a path of their own"
}
JSON
( cd "$SETTINGS" && ./srs-dd/spec vocabulary ) > $WORK/srs-settings.out
while IFS= read -r want; do
    grep -qF "$want" $WORK/srs-settings.out         || { echo "FAIL FR-VIEW-480 — the reading does not print: $want"; cat $WORK/srs-settings.out; exit 1; }
done <<'WANT'
areas         CORE UI
  CORE        Was der Kern tut
modal verbs   muss
negations     nicht
rationale     Begruendung
code roots    src lib
test roots    t
extensions    .py .sh
rules         annotation-unended=off
framework url https://example.invalid/srs-dd
repo url      https://example.invalid/blob/main
project name  Beispiel
line width    100
WANT
# An area that declares nothing gets no line of its own: the name in the row
# above it is the whole of what the project said about it.
if grep -qE "^  UI " $WORK/srs-settings.out; then
    echo "FAIL FR-VIEW-480 — an area that declares nothing was given a line"; cat $WORK/srs-settings.out; exit 1
fi
# What the format does not define, and the value under it, reach nobody.
absent "private_note" $WORK/srs-settings.out
absent "a path of their own" $WORK/srs-settings.out
echo "view-smoke: --vocabulary prints every setting the project declares, and nothing else the file holds"

# A setting declared empty is declared: the row stands with nothing under it,
# because a row that vanished would read exactly like a key the project never
# wrote, and the two are answered differently — one is the project's decision,
# the other is the format's fallback.
cat > "$SETTINGS/specs/srs-config.json" <<'JSON'
{
  "areas": {"CORE": {}},
  "rules": {},
  "repo_url": "",
  "code_roots": []
}
JSON
( cd "$SETTINGS" && ./srs-dd/spec vocabulary ) > $WORK/srs-settings-empty.out
for label in "rules" "repo url" "code roots"; do
    grep -qE "^$label +$" $WORK/srs-settings-empty.out \
        || { echo "FAIL FR-VIEW-480 — a setting declared empty was given no row: $label"
             cat $WORK/srs-settings-empty.out; exit 1; }
done
echo "view-smoke: a setting the project declared empty keeps its row"

# --- verifies: FR-VIEW-480 — the configuration of a layer the project keeps,
# --- printed by the same reading. `period` is declared in the register's own
# --- configuration and no reading printed it at all, so the one procedure that
# --- needed it named the file; a layer's keys arrive from that layer's own
# --- reading, so the fallback a key takes stays where the format declares it.
# The fixture is a project installed without either layer, so the readings of
# them are not in it: put them there as the installer does for a project that
# keeps them, since what a key falls back to is each layer's own to answer.
cp "$FRAMEWORK/srs-dd/tools/srs_cli/read/grounds.py" \
   "$FRAMEWORK/srs-dd/tools/srs_cli/read/arch.py" "$SETTINGS/srs-dd/tools/srs_cli/read/"
mkdir -p "$SETTINGS/grounds" "$SETTINGS/arch"
printf '{"period": "month"}\n' > "$SETTINGS/grounds/grounds-config.json"
printf '{"requirements": "derived", "layers": [["E-010", "E-020"], ["E-030"]]}\n' \
    > "$SETTINGS/arch/arch-config.json"
( cd "$SETTINGS" && ./srs-dd/spec vocabulary ) > $WORK/srs-settings-layers.out
while IFS= read -r want; do
    grep -qF "$want" $WORK/srs-settings-layers.out \
        || { echo "FAIL FR-VIEW-480 — the reading does not print: $want"
             cat $WORK/srs-settings-layers.out; exit 1; }
done <<'WANT'
grounds period month
grounds confidence 0.95
arch requirements derived
arch layers   E-010 E-020 / E-030
WANT
echo "view-smoke: --vocabulary prints what a layer the project keeps is configured with"

# A layer kept with no configuration of its own is kept all the same — the
# directory beside specs/ is what every reading of a layer and both of its
# operations decide its presence by — so the fallbacks its format declares
# print, which is the half of the statement a missing file would otherwise eat.
rm -f "$SETTINGS/grounds/grounds-config.json" "$SETTINGS/arch/arch-config.json"
( cd "$SETTINGS" && ./srs-dd/spec vocabulary ) > $WORK/srs-settings-unset.out
while IFS= read -r want; do
    grep -qF "$want" $WORK/srs-settings-unset.out \
        || { echo "FAIL FR-VIEW-480 — a layer kept with no configuration printed no fallback: $want"
             cat $WORK/srs-settings-unset.out; exit 1; }
done <<'WANT'
grounds period quarter
arch requirements written
WANT
echo "view-smoke: a layer kept with no configuration of its own prints the format's fallbacks"

# A layer the project does not keep declares nothing, whatever the engine
# ships: the configuration beside the records is what the pipeline reads the
# layer's presence by, and the defaults of a layer nobody keeps are nobody's
# settings.
rm -rf "$SETTINGS/grounds" "$SETTINGS/arch"
( cd "$SETTINGS" && ./srs-dd/spec vocabulary ) > $WORK/srs-settings-nolayer.out
absent "grounds period" $WORK/srs-settings-nolayer.out
absent "arch requirements" $WORK/srs-settings-nolayer.out
echo "view-smoke: a layer the project does not keep prints no settings of its own"

# srs-end: FR-VIEW-480, FR-VIEW-490

# The two places the words are spelled cannot drift apart unnoticed: what
# the viewer prints for the statuses is the Lifecycle section of the
# standard, in its order, and the fields and the required ones are the
# rows of its Fields table. Read off the framework's own copy — the one
# every target receives.
python3 - "$FRAMEWORK/srs-dd/standard.md" $WORK/srs-vocab.out <<'PY'
import re, sys
readme = open(sys.argv[1], encoding="utf-8").read()
printed = dict(re.match(r"(\S+(?: \S+)?)\s+(.*)", line).groups()
               for line in open(sys.argv[2], encoding="utf-8").read().splitlines())
life = readme.split("\n## Lifecycle\n", 1)[1].split("\n## ", 1)[0]
statuses = []
for line in life.splitlines():
    if line.startswith("- `"):
        statuses += re.findall(r"`(\w+)`", line.split(" — ", 1)[0])
assert statuses, "no status bullets found under Lifecycle"
assert printed["statuses"].split() == statuses, (printed["statuses"], statuses)
fields = readme.split("\n### Fields\n", 1)[1].split("\n### ", 1)[0]
rows = re.findall(r"^\| `(\w+)` \| (\*\*yes\*\*|no) \|", fields, re.M)
assert rows, "no field rows found under Fields"
assert set(printed["fields"].split()) == {name for name, _ in rows}, (printed["fields"], rows)
assert set(printed["required"].split()) == {name for name, req in rows if req == "**yes**"}
methods = re.search(r"^\| `verification` \| \*\*yes\*\* \| (.*?) \|", fields, re.M).group(1)
assert printed["verification"].split() == re.findall(r"`(\w)`", methods)
PY
echo "view-smoke: --vocabulary agrees with the Lifecycle section and the Fields table of the standard"

# srs-end: FR-VIEW-360
# --- verifies: FR-VIEW-370 — where a requirement is realized, by line:
# --- every annotation naming it as path:line with its keyword, from the
# --- files its fields name and from the annotated sources, and each file
# --- the fields name that carries none, said so. Its own lab: a Python
# --- file with the annotation above one def and as the first comment of
# --- another, a shell file annotated once, a file named and not
# --- annotated, a directory named whose files carry nothing, and an
# --- annotation for the requirement in a source file no field names.
WHERE=$WORK/srs-view-where
rm -rf "$WHERE"; mkdir -p "$WHERE/srs-dd/tools" "$WHERE/specs" "$WHERE/src/pkg" "$WHERE/tests" "$WHERE/data"
engine_into "$WHERE/srs-dd/tools"
command_into "$WHERE/srs-dd"
printf '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["tests"], "code_extensions": [".py", ".sh"]}\n' > "$WHERE/specs/srs-config.json"
{ printf '# c\n\n### FR-CORE-010 — Realized in places\n\n'
  printf '```yaml\nstatus: implemented\nverification: T\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: [src/app.py, src/plain.py, data]\n'
  printf 'tests: [tests/app.sh]\ncreated: 2026-09-01\n```\n\n'
  printf 'The system **shall** act.\n\n'
  printf '### FR-CORE-020 — Realized nowhere\n\n'
  printf '```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\n```\n\n'
  printf 'The system **shall** wait.\n'
} > "$WHERE/specs/10-fr-core.md"
# The fixtures are assembled in Python from parts, so that no line of this
# suite carries an annotation the checker would read as a claim.
python3 - "$WHERE" <<'PY'
import os, sys
lab = sys.argv[1]
def ann(keyword, rid):
    return "# " + keyword + ": " + rid
app = "\n".join([
    "import os", "", "",
    ann("implements", "FR-CORE-010"),
    "def first():", '    """Annotation on the line above."""', "    return 1", "", "",
    "def second():", "    " + ann("implements", "FR-CORE-010"), "    if True:", "        return 2", "    return 3", "", "",
    "class Third(object):", "    " + ann("implements", "FR-CORE-020"), "    def method(self):", "        return 3", "", "",
    "def after():", "    return 4", ""])
open(os.path.join(lab, "src/app.py"), "w").write(app)
open(os.path.join(lab, "src/plain.py"), "w").write("x = 1\n")
open(os.path.join(lab, "data/table.txt"), "w").write("k = v\n")
open(os.path.join(lab, "src/pkg/extra.py"), "w").write(ann("implements", "FR-CORE-010") + "\ndef elsewhere():\n    return 5\n")
open(os.path.join(lab, "tests/app.sh"), "w").write("\n".join([
    "#!/usr/bin/env bash", ann("verifies", "FR-CORE-010"), "echo one", "echo two",
    ann("verifies", "FR-CORE-020"), "echo three", "echo four", ""]))
open(os.path.join(lab, "tests/long.sh"), "w").write("\n".join(
    ["#!/usr/bin/env bash", ann("verifies", "FR-CORE-010")] + ["echo %d" % i for i in range(1, 100)]) + "\n")
PY
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 --where ) > $WORK/srs-where.out
cat > $WORK/srs-where.want <<'WANT'
FR-CORE-010:
  where:
    - file: src/plain.py
      line: N/A
      kind: N/A
      note: named in the fields, no annotation names it
    - file: data
      line: N/A
      kind: N/A
      note: named in the fields, no annotation names it
    - file: src/app.py
      line: 4
      kind: implements
    - file: src/app.py
      line: 11
      kind: implements
    - file: tests/app.sh
      line: 2
      kind: verifies
    - file: src/pkg/extra.py
      line: 1
      kind: implements
    - file: tests/long.sh
      line: 2
      kind: verifies
WANT
diff -u $WORK/srs-where.want $WORK/srs-where.out \
    || { echo "--where did not print every annotation with its line and keyword, the unannotated file and directory first, and the annotated source no field names"; exit 1; }
absent "src/app.py:18" $WORK/srs-where.out      # the other requirement's annotation is not this one's
echo "view-smoke: --where prints where a requirement is realized, by line, and which named files say nothing"

# A requirement realized nowhere says so in one line; an unknown one is
# refused as the card refuses it.
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-020 --where ) > $WORK/srs-where-none.out
grep -q "^      line: 18$" $WORK/srs-where-none.out && grep -q "^    - file: tests/app.sh$" $WORK/srs-where-none.out \
    || { echo "--where missed an annotation for a requirement whose fields name nothing"; cat $WORK/srs-where-none.out; exit 1; }
printf '### FR-CORE-030 — Nothing at all\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\n```\n\nThe system **shall** idle.\n' >> "$WHERE/specs/10-fr-core.md"
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-030 --where ) > $WORK/srs-where-nil.out
printf 'FR-CORE-030:\n  where: N/A\n' > $WORK/srs-where-nil.want
diff -u $WORK/srs-where-nil.want $WORK/srs-where-nil.out \
    || { echo "--where over a requirement realized nowhere did not answer with the field absent"; exit 1; }
# The same question in its other two spellings, answered the same way: the
# field on its own, and the field added to the card.
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-030 --fields where ) > $WORK/srs-where-nil-field.out
cmp -s $WORK/srs-where-nil.out $WORK/srs-where-nil-field.out \
    || { echo "--fields where and --where answered differently about a requirement nothing realizes"; exit 1; }
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-030 --fields=+where ) > $WORK/srs-where-nil-card.out
grep -q "^  where: N/A$" $WORK/srs-where-nil-card.out \
    || { echo "--fields=+where left the field out of the card of a requirement nothing realizes"; cat $WORK/srs-where-nil-card.out; exit 1; }
absent "names no file" $WORK/srs-where-nil-card.out
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-990 --where ) > /dev/null 2>$WORK/srs-where-bad.err || rc=$?
[ "$rc" = 1 ] && grep -q "no requirement FR-CORE-990" $WORK/srs-where-bad.err \
    || { echo "--where over an unknown identifier did not refuse it with exit 1"; exit 1; }
echo "view-smoke: --where says when nothing realizes a requirement, and refuses an unknown one"

# --- The card takes several identifiers; the readings behind the selectors
# --- are each written for one requirement, so several under one of them is
# --- answered with a sentence naming the selector, exit 2 — not the usage
# --- block. Any other stray argument is refused as before.
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 FR-CORE-020 --where ) > $WORK/srs-two.out 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "two identifiers under --where left the reading with exit $rc, expected 2"; cat $WORK/srs-two.out; exit 1; }
grep -q "^spec show: --where takes one requirement — FR-CORE-010 FR-CORE-020 is 2; call it once per identifier$" $WORK/srs-two.out \
    || { echo "two identifiers under --where were not answered with the sentence naming it"; cat $WORK/srs-two.out; exit 1; }
absent "usage:" $WORK/srs-two.out
# The same for the other two selectors, so the sentence names the reading
# that refused rather than one of them standing for all three.
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 FR-CORE-020 --tree ) > $WORK/srs-two-tree.out 2>&1 || rc=$?
[ "$rc" = 2 ] && grep -q "^spec show: --tree takes one requirement — " $WORK/srs-two-tree.out \
    || { echo "two identifiers under --tree were not refused by name"; cat $WORK/srs-two-tree.out; exit 1; }
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 FR-CORE-020 --source ) > $WORK/srs-two-src.out 2>&1 || rc=$?
[ "$rc" = 2 ] && grep -q "^spec show: --source takes one requirement — " $WORK/srs-two-src.out \
    || { echo "two identifiers under --source were not refused by name"; cat $WORK/srs-two-src.out; exit 1; }
# And with no selector the same two come back as two cards, in this target too.
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 FR-CORE-020 ) > $WORK/srs-two-ok.out 2>&1
[ "$(grep -c '^  status: ' $WORK/srs-two-ok.out)" = 2 ] \
    || { echo "two identifiers with no selector did not come back as two cards"; cat $WORK/srs-two-ok.out; exit 1; }
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 --bogus ) > $WORK/srs-bogus.out 2>&1 || rc=$?
[ "$rc" = 2 ] && grep -q "unrecognized arguments: --bogus" $WORK/srs-bogus.out \
    || { echo "a stray flag is no longer refused as unrecognized"; cat $WORK/srs-bogus.out; exit 1; }
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 nonsense ) > $WORK/srs-stray.out 2>&1 || rc=$?
[ "$rc" = 2 ] && grep -q "^spec show: unrecognized arguments: nonsense$" $WORK/srs-stray.out \
    || { echo "a stray word beside an identifier was not refused as unrecognized"; cat $WORK/srs-stray.out; exit 1; }
absent "one requirement at a time" $WORK/srs-stray.out
echo "view-smoke: two identifiers get one sentence and exit 2; a stray flag, and a stray word beside an identifier, are refused as before"

# srs-end: FR-VIEW-370
# --- verifies: IF-SPEC-040 — an identifier whose area joins two words with an
# --- underscore is read as one identifier, so the second on the line is taken
# --- as a record this target does not hold rather than as a stray argument.
rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 FR-MAP_ILAND-020 ) > $WORK/srs-two-und.out 2>&1 || rc=$?
[ "$rc" = 1 ] && grep -q "no requirement FR-MAP_ILAND-020" $WORK/srs-two-und.out \
    || { echo "IF-SPEC-040 — an identifier with an underscore in its area was not read as one"; cat $WORK/srs-two-und.out; exit 1; }
absent "unrecognized arguments" $WORK/srs-two-und.out
echo "view-smoke: an area of two words is read as one segment"
# srs-end: IF-SPEC-040
# --- verifies: FR-VIEW-530 — an identifier of another kind stands beside a
# --- requirement in one call: each is read as a record of its own kind this
# --- target does not hold, rather than refused as a stray argument.
# A number no project ships, so that a skeleton which later carries a
# constitution or a layer cannot turn this red.
for pair in "Q-999 question" "ADR-9999 decision" "ART-999 article" "E-999 element" "H-999 record"; do
    set -- $pair
    rc=0; ( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 "$1" ) > $WORK/srs-two-kind.out 2>&1 || rc=$?
    [ "$rc" = 1 ] && grep -q "no $2 $1" $WORK/srs-two-kind.out \
        || { echo "FAIL FR-VIEW-530 — $1 beside a requirement was not read as a $2"; cat $WORK/srs-two-kind.out; exit 1; }
    absent "unrecognized arguments" $WORK/srs-two-kind.out
done
echo "view-smoke: an identifier of any kind the project holds stands beside a requirement in one call"
# srs-end: FR-VIEW-530
# --- verifies: FR-VIEW-380, FR-VIEW-300, FR-VIEW-400 — the region an annotation
# --- marks, read the same in every language: a block down to its end marker,
# --- a block inside it included; without one, to the next block, the bound
# --- or the end of the file, said in the header and never among the file's
# --- numbered lines; an annotation after code its line; a `file` annotation
# --- the file. A line is answered from the narrowest region holding it.
# --- The lab is Swift, YAML and shell, assembled from parts so that this
# --- suite carries no annotation or end marker of its own.
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 --source ) > $WORK/srs-source.out
REG=$WORK/srs-view-regions
rm -rf "$REG"; mkdir -p "$REG/srs-dd/tools" "$REG/specs" "$REG/src" "$REG/t"
engine_into "$REG/srs-dd/tools"
command_into "$REG/srs-dd"
printf '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".swift", ".yaml", ".sh"]}\n' > "$REG/specs/srs-config.json"
python3 - "$REG" <<'PY'
import os, sys
lab = sys.argv[1]
spec = ["# c", ""]
for n in range(10, 110, 10):
    spec += ["### FR-CORE-%03d — Region %d" % (n, n), "", "```yaml", "status: deferred", "verification: T", "created: 2026-01-05", "```", "",
             "The system **shall** do %d." % n, ""]
open(os.path.join(lab, "specs/10-fr-core.md"), "w").write("\n".join(spec))
def ann(keyword, n, lead="// "):
    return lead + keyword + ": FR-CORE-%03d" % n
def end(n, lead="// "):
    return lead + "srs" + "-end: FR-CORE-%03d" % n
cart = [
    "import Foundation", "",                                        # 1-2
    ann("implements", 10), "final class Cart {",                    # 3-4
    "    " + ann("implements", 20), "    " + ann("verifies", 30),   # 5-6
    "    func add() {", "        guard ok else { return }",         # 7-8
    "        " + ann("implements", 40), "        if seen { merge() }", "        " + end(40),   # 9-11
    "        save()", "    }", "    " + end(20),                    # 12-14
    "    let limit = 5  " + ann("implements", 50), "}", end(10), "", # 15-18
    ann("implements", 60), "func loose() {", "    one()", "}", "",  # 19-23
    ann("implements", 70), "func twice() {", "    " + ann("implements", 70), "    inner()",   # 24-27
    "    " + end(70), "    outer()", "}", end(70), "",              # 28-32
    ann("implements", 80), "func last() {", "}"]                    # 33-35
open(os.path.join(lab, "src/Cart.swift"), "w").write("\n".join(cart) + "\n")
yaml = ["# file " + ann("implements", 90, lead="")] + ["key_%d: %d" % (i, i) for i in range(70)]
open(os.path.join(lab, "src/config.yaml"), "w").write("\n".join(yaml) + "\n")
# A block inside another naming the same two requirements: its one marker
# names both and ends it alone, not reaching past it to the block around it.
pair = [ann("implements", 20), ann("implements", 30), "func pair() {",
        "    " + ann("implements", 20) + ", FR-CORE-030", "    step()", "    " + end(20) + ", FR-CORE-030",
        "    rest()", "}", end(20) + ", FR-CORE-030"]
open(os.path.join(lab, "src/Pair.swift"), "w").write("\n".join(pair) + "\n")
# A form feed on a line of its own above a block: every reader numbers lines
# by newlines alone, so the annotation is on line 2 for all of them.
open(os.path.join(lab, "src/Feed.swift"), "w").write("\x0c\n" + ann("implements", 80) + "\nfunc feed() {}\n" + end(80) + "\n")
long = ["#!/usr/bin/env bash", ann("verifies", 100, lead="# ")] + ["echo %d" % i for i in range(99)]
open(os.path.join(lab, "t/long.sh"), "w").write("\n".join(long) + "\n")
PY
for n in 010 030 040 050 060 070 080 090 100; do
    ( cd "$REG" && ./srs-dd/spec show FR-CORE-$n --source ) > $WORK/srs-reg-$n.out
done
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
def places(n):
    """Every place in that answer, as the block form writes one: the file, the
    line, the kind, and the region under it — its range, its note and the
    text itself, which is the file's own lines and nothing added to them."""
    held, current, reading = [], None, False
    for line in open(WORK + "/srs-reg-%s.out" % n, encoding="utf-8").read().split("\n"):
        if line.startswith("    - file: "):
            current = {"file": line.split(": ", 1)[1], "text": []}
            held.append(current)
            reading = False
        elif reading:
            current["text"].append(line[10:] if line.startswith(" " * 10) else line)
        elif line.startswith("        text: |"):
            reading = True
        elif current is not None and ": " in line:
            key, value = line.strip().split(": ", 1)
            current[key] = value
    while held and held[-1]["text"] and not held[-1]["text"][-1]:
        held[-1]["text"].pop()
    return held
def at(n, path, line):
    """The one place of that answer standing on that line of that file."""
    for place in places(n):
        if place["file"] == path and place.get("line") == str(line):
            return place
    raise AssertionError("no place %s:%s in %s" % (path, line, places(n)))
def region(n, path, line, lines, note=None):
    """A region's own numbers, with its text read back against the file it came from."""
    place = at(n, path, line)
    assert place.get("lines") == lines, (path, line, place)
    assert place.get("note") == note, (path, line, place)
    source = open(WORK + "/srs-view-regions/" + path, encoding="utf-8").read().split("\n")
    first, last = (int(part) for part in lines.split("-"))
    held = [l if l.strip() else "" for l in source[first - 1 : last]]
    # A blank line at the very end of the answer is not there to read: the
    # answer is handed back without its trailing newlines, so both sides are
    # compared without them.
    while held and not held[-1]:
        held.pop()
    assert place["text"] == held, (path, line, place["text"], held)
    return list(range(first, last + 1))
# FR-VIEW-380: the end marker ends a block; the block inside belongs to it.
assert region("010", "src/Cart.swift", 3, "3-17") == list(range(3, 18))
assert region("030", "src/Cart.swift", 6, "5-14") == list(range(5, 15))
assert region("040", "src/Cart.swift", 9, "9-11") == [9, 10, 11]
# An annotation after code marks its line alone.
assert region("050", "src/Cart.swift", 15, "15-15") == [15]
# A marker ends the nearest block still open: the inner block first.
assert region("070", "src/Cart.swift", 24, "24-31") == list(range(24, 32))
assert region("070", "src/Cart.swift", 26, "26-28") == [26, 27, 28]
assert region("030", "src/Pair.swift", 2, "1-9") == list(range(1, 10))
assert region("030", "src/Pair.swift", 4, "4-6") == [4, 5, 6]
# A `file` annotation marks the file, printed to the bound.
assert region("090", "src/config.yaml", 1, "1-60",
              "the whole file, 71 lines; the first 60 shown") == list(range(1, 61))
# FR-VIEW-400: where no marker ends a block, the region says where it stopped.
assert region("060", "src/Cart.swift", 19, "19-23",
              "no srs-end: stops at the next annotation, line 24; may be incomplete") == list(range(19, 24))
assert region("080", "src/Cart.swift", 33, "33-35",
              "no srs-end: runs to the end of the file") == [33, 34, 35]
assert region("080", "src/Feed.swift", 2, "2-4") == [2, 3, 4]
assert region("100", "t/long.sh", 2, "2-61",
              "no srs-end: cut at 60 lines; may be incomplete") == list(range(2, 62))
# The notice is the region's own field, never one of the file's lines.
for n in ("010", "030", "040", "050", "060", "070", "080", "090", "100"):
    for place in places(n):
        for line in place["text"]:
            assert "no srs-end:" not in line and "may be incomplete" not in line, line
# An ended region says nothing of itself beyond its range.
assert all(place.get("note") is None for place in places("010"))
PY
echo "view-smoke: --source prints the region an annotation marks, the same in every language, and says in its header where no marker ended it"
line() { ( cd "$REG" && ./srs-dd/spec list --code "$1" ) > $WORK/srs-reg-line.out; }
has()  { grep -q "$1" $WORK/srs-reg-line.out || { echo "FR-VIEW-300 — $2 lacks $1"; cat $WORK/srs-reg-line.out; exit 1; }; }
hasnt(){ ! grep -q "$1" $WORK/srs-reg-line.out || { echo "FR-VIEW-300 — $2 carries $1"; cat $WORK/srs-reg-line.out; exit 1; }; }
line src/Cart.swift:10; has FR-CORE-040 "a line of the inner block"; hasnt FR-CORE-020 "a line of the inner block"; hasnt FR-CORE-010 "a line of the inner block"
line src/Cart.swift:7;  has FR-CORE-020 "a line under a block of two"; has FR-CORE-030 "a line under a block of two"; hasnt FR-CORE-040 "a line above the inner block"
line src/Cart.swift:12; has FR-CORE-020 "a line after the inner block"; hasnt FR-CORE-040 "a line after the inner block"
line src/Cart.swift:15; has FR-CORE-050 "a line with an annotation after code"; hasnt FR-CORE-010 "a line with an annotation after code"
line src/Cart.swift:16; has FR-CORE-010 "a line of the outer block only"; hasnt FR-CORE-050 "a line of the outer block only"
line src/Cart.swift:2;  has "no annotation covers" "a line in no region"
# Asked from inside the project, with the path from there.
( cd "$REG/src" && ../srs-dd/spec list --code Cart.swift:10 ) > $WORK/srs-reg-line.out 2>&1
has FR-CORE-040 "a line asked for from a subdirectory"; has "is in the region of the annotation at line 9" "a line asked for from a subdirectory"
line src/Cart.swift:21; has FR-CORE-060 "a line of a region no marker ends"; has "no srs-end: stops at the next annotation, line 24" "a line of a region no marker ends"
line src/config.yaml:65; has FR-CORE-090 "a line past the bound of a file annotation"; has "is in no region; the file carries these as a whole" "a line past the bound of a file annotation"
echo "view-smoke: a line is answered from the narrowest region holding it, or else from the file, and a region no marker ends is said so"
# Without --source only the locations print; twice, the same bytes.
grep -q "def first" $WORK/srs-source.out \
    || { echo "FR-VIEW-380 — --source did not print the code under the annotation"; exit 1; }
absent "def first" $WORK/srs-where.out
( cd "$WHERE" && ./srs-dd/spec show FR-CORE-010 --source ) > $WORK/srs-source-again.out
cmp -s $WORK/srs-source.out $WORK/srs-source-again.out || { echo "--source is not deterministic"; exit 1; }
echo "view-smoke: --where prints no source unasked, and --source is deterministic"

# srs-end: FR-VIEW-380, FR-VIEW-300, FR-VIEW-400
# --- verifies: FR-VIEW-330 — a decision is cited like a requirement, by
# --- the identifier in its heading rather than by its file name, with the
# --- status its first lines carry. A file under adr/ whose heading is not
# --- a decision's — an index — is not one, and an unknown number is refused
# --- in the same run as the ones that resolve.
mkdir -p "$CITE/specs/adr"
{ printf '# ADR-0007 — Keep the number, rename the file\n\n'
  printf -- '- **Status:** accepted\n- **Date:** 2026-09-01\n\n## Context\n\nSome.\n'
} > "$CITE/specs/adr/ADR-0007-renamed-since.md"
printf '# Decisions\n\nAn index.\n' > "$CITE/specs/adr/README.md"
# A decision whose file opens with a blank line is still a decision, and
# one with no status line is cited with the status it lacks shown as such.
printf '\n# ADR-0009 — Opens with a blank line\n\nText.\n' \
    > "$CITE/specs/adr/ADR-0009-blank-first.md"
# srs-end: FR-VIEW-330
# --- verifies: IF-SPEC-030 — the head a decision has: the heading first,
# --- after nothing but an optional front matter, and the status from
# --- either place.
# A decision that opens with a front matter — the shape a project writing
# in its own language chose — is read past it to its heading, and its
# status is the front matter's `status:` key, as written; a `- **Status:**`
# line below the heading still wins where both are present.
printf -- '---\nstatus: принято\ndate: 2026-09-17\n---\n\n# ADR-0019 — Разрез слоя\n\nТекст.\n' \
    > "$CITE/specs/adr/0019-cut.md"
printf -- '---\nstatus: draft\n---\n# ADR-0021 — Both places\n\n- **Status:** accepted\n' \
    > "$CITE/specs/adr/0021-both.md"

( cd "$CITE" && ./srs-dd/spec cite ADR-0007 FR-CORE-010 ADR-0009 ADR-0019 ADR-0021 ) \
    > $WORK/srs-cite-adr.out 2>$WORK/srs-cite-adr.err \
    || { echo "--cite refused a decision the log carries"; cat $WORK/srs-cite-adr.err; exit 1; }
cat > $WORK/srs-cite-adr.want <<'WANT'
ADR-0007 — Keep the number, rename the file (accepted)
FR-CORE-010 — A live one (implemented)
ADR-0009 — Opens with a blank line (?)
ADR-0019 — Разрез слоя (принято)
ADR-0021 — Both places (accepted)
WANT
diff -u $WORK/srs-cite-adr.want $WORK/srs-cite-adr.out \
    || { echo "--cite did not print a decision in the form, or lost the order"; exit 1; }
rc=0
( cd "$CITE" && ./srs-dd/spec cite ADR-0008 ) \
    > $WORK/srs-cite-adr-bad.out 2>$WORK/srs-cite-adr-bad.err || rc=$?
[ "$rc" = 1 ] || { echo "an unknown decision left --cite with exit $rc"; exit 1; }
grep -q "no decision ADR-0008" $WORK/srs-cite-adr-bad.err \
    || { echo "--cite did not say which decision it could not resolve"; exit 1; }
echo "view-smoke: --cite prints a decision by the number in its heading"

# srs-end: IF-SPEC-030
# --- verifies: FR-VIEW-420 — the card of a requirement names every decision
# --- whose field names it, from either place the field may stand, in the form
# --- a decision is cited in and ordered by identifier. A requirement no
# --- decision names gets no such line, and a decision that names nothing is
# --- not printed under every requirement.
{ printf '# ADR-0031 — The bullet names it\n\n'
  printf -- '- **Status:** accepted\n'
  printf -- '- **Related requirements:** FR-CORE-030, FR-CORE-010\n'
} > "$CITE/specs/adr/0031-bullet-names-it.md"
printf -- '---\nstatus: принято\nrelated_requirements: FR-CORE-010\n---\n\n# ADR-0032 — Поле во фронт-материи\n' \
    > "$CITE/specs/adr/0032-front-matter-names-it.md"

( cd "$CITE" && ./srs-dd/spec show FR-CORE-010 ) > $WORK/srs-card-adr.log
grep -qF "    - ADR-0031 — The bullet names it (accepted)" \
    $WORK/srs-card-adr.log \
    || { echo "the card does not name the decision whose bullet names the requirement"; cat $WORK/srs-card-adr.log; exit 1; }
grep -qF "    - ADR-0032 — Поле во фронт-материи (принято)" \
    $WORK/srs-card-adr.log \
    || { echo "the card does not name the decision whose front matter names the requirement"; cat $WORK/srs-card-adr.log; exit 1; }
[ "$(grep -cE '^    - ADR-' $WORK/srs-card-adr.log)" = 2 ] \
    || { echo "the card named something other than the two decisions that name FR-CORE-010"; cat $WORK/srs-card-adr.log; exit 1; }
# Ordered by identifier, not by the order the field lists them in.
[ "$(grep -E '^    - ADR-' $WORK/srs-card-adr.log | head -1 | grep -c ADR-0031)" = 1 ] \
    || { echo "the decisions are not ordered by identifier"; cat $WORK/srs-card-adr.log; exit 1; }
( cd "$CITE" && ./srs-dd/spec show FR-CORE-020 ) > $WORK/srs-card-none.log
# The field stands there and says there is nothing, which is the answer; a
# card without the line would read as a card whose decisions were not asked
# for.
grep -q "^  decisions: N/A$" $WORK/srs-card-none.log \
    || { echo "the card of a requirement no decision names did not say so in the field"; cat $WORK/srs-card-none.log; exit 1; }
absent "^  decisions:$" $WORK/srs-card-none.log
rm -f "$CITE/specs/adr/0031-bullet-names-it.md" "$CITE/specs/adr/0032-front-matter-names-it.md"
echo "view-smoke: the card names the decisions that name the requirement, and no others"

# srs-end: FR-VIEW-420
# --- verifies: FR-VIEW-340 — the graph of a selection is written as an image
# --- of its own: one SVG file, well-formed, carrying its styles with no
# --- variable left unresolved, drawing the selected requirements and their
# --- links; the same bytes twice; nothing written where nothing links.
# Its own lab: the citation fixture carries no link field the graph draws,
# and the graph is about links.
GRAPH=$WORK/srs-view-graph
rm -rf "$GRAPH"; mkdir -p "$GRAPH/srs-dd/tools" "$GRAPH/specs"
engine_into "$GRAPH/srs-dd/tools"
command_into "$GRAPH/srs-dd"
printf '{"areas": {"CORE": {}}}\n' > "$GRAPH/specs/srs-config.json"
{ printf '# c\n\n### FR-CORE-010 — The root\n\n'
  printf '```yaml\nstatus: implemented\nverification: T\nderives_from: []\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: [src/a.py]\n'
  printf 'tests: [t/a.sh]\ncreated: 2026-09-01\n```\n\n'
  printf 'The system **shall** act.\n\n'
  printf '### FR-CORE-020 — The one that derives\n\n'
  printf '```yaml\nstatus: superseded\nsuperseded_by: FR-CORE-010\n'
  printf 'verification: T\nderives_from: [FR-CORE-010]\n'
  printf 'depends_on: []\nrefines: []\nconflicts_with: []\ncode: []\n'
  printf 'tests: []\ncreated: 2026-09-01\n```\n\n'
  printf 'The system **shall** have acted.\n'
} > "$GRAPH/specs/10-fr-core.md"
( cd "$GRAPH" && ./srs-dd/spec graph $WORK/srs-graph-1.svg ) > $WORK/srs-svg.out \
    || { echo "--svg refused a specification with a link in it"; cat $WORK/srs-svg.out; exit 1; }
grep -q "Graph written: $WORK/srs-graph-1.svg (2 requirements)" $WORK/srs-svg.out \
    || { echo "--svg did not report the file and the count"; cat $WORK/srs-svg.out; exit 1; }
python3 - <<'PY' || exit 1
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re, sys, xml.dom.minidom
text = open(WORK + "/srs-graph-1.svg", encoding="utf-8").read()
xml.dom.minidom.parseString(text)
for needle in ('<svg ', '<style>', 'FR-CORE-010', 'FR-CORE-020', 'class="edge', '.st-superseded', '.graph .node rect'):
    if needle not in text:
        sys.exit("the image lacks %r" % needle)
if "var(--" in text:
    sys.exit("the image still refers to a CSS variable an image renderer may not resolve")
if not text.startswith('<?xml version="1.0"'):
    sys.exit("the image does not open as an XML document")
PY
( cd "$GRAPH" && ./srs-dd/spec graph $WORK/srs-graph-2.svg ) > /dev/null
cmp -s $WORK/srs-graph-1.svg $WORK/srs-graph-2.svg \
    || { echo "two runs of --svg on an unchanged specification differ"; exit 1; }
echo "view-smoke: --svg writes the graph as one self-contained, deterministic image"

# --- Widened by one step: the implemented one alone has no link to draw,
# --- and with --around it brings the one that derives from it — and no
# --- more, since one step is the promise.
( cd "$GRAPH" && ./srs-dd/spec graph --status implemented --around $WORK/srs-graph-4.svg ) \
    > $WORK/srs-svg-around.out \
    || { echo "--around did not widen a linkless selection to its neighbour"; cat $WORK/srs-svg-around.out; exit 1; }
grep -q "(2 requirements)" $WORK/srs-svg-around.out \
    || { echo "--around widened to something other than the one neighbour"; cat $WORK/srs-svg-around.out; exit 1; }
grep -q "FR-CORE-020" $WORK/srs-graph-4.svg \
    || { echo "the widened image lacks the neighbour"; exit 1; }
# The other direction: select the one that derives, and --around brings
# what it derives from.
( cd "$GRAPH" && ./srs-dd/spec graph --status superseded --around $WORK/srs-graph-5.svg ) \
    > $WORK/srs-svg-around2.out \
    || { echo "--around did not widen to what the selection links to"; cat $WORK/srs-svg-around2.out; exit 1; }
grep -q "(2 requirements)" $WORK/srs-svg-around2.out \
    || { echo "--around from the deriving side widened to the wrong count"; cat $WORK/srs-svg-around2.out; exit 1; }
echo "view-smoke: --around widens the selection by one link in either direction"

# --- A selection with no link among its requirements has no graph: the
# --- viewer says so, exits 1, and writes no file.
rm -f $WORK/srs-graph-3.svg
rc=0
( cd "$GRAPH" && ./srs-dd/spec graph --status implemented $WORK/srs-graph-3.svg ) \
    > $WORK/srs-svg-none.out 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "--svg over a linkless selection exited $rc, expected 1"; exit 1; }
grep -q "nothing to draw: 1 requirement(s) selected" $WORK/srs-svg-none.out \
    || { echo "--svg did not say why it drew nothing"; cat $WORK/srs-svg-none.out; exit 1; }
[ -f $WORK/srs-graph-3.svg ] && { echo "--svg wrote a file for a selection with nothing to draw"; exit 1; }
echo "view-smoke: --svg writes nothing and says so where the selection has no link"
# srs-end: FR-VIEW-340

# --- verifies: INV-SPEC-130 — the page links exactly the published pages its
# --- caller named: nothing unasked, nothing outside the set, never itself.
( cd "$GRAPH" && ./srs-dd/spec page plain.html ) >/dev/null
grep -q 'nav class="pages"' "$GRAPH/plain.html" \
    && { echo "INV-SPEC-130 — nothing was named and the page links something"; exit 1; }
( cd "$GRAPH" && ./srs-dd/spec page linked.html \
      --link grounds.html,arch.html ) >/dev/null
python3 - <<'PYNAV'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re, sys
page = open(WORK + "/srs-view-graph/linked.html", encoding="utf-8").read()
strip = re.search(r'<nav class="pages">(.*?)</nav>', page, re.S)
if not strip:
    sys.exit("INV-SPEC-130 — the page carries no strip of links")
order = re.findall(r'href="([^"]+)"', strip.group(1))
if order != ["arch.html", "grounds.html"]:
    sys.exit("INV-SPEC-130 — the links read %s, not the set's own order" % order)
if "the architecture document" not in strip.group(1):
    sys.exit("INV-SPEC-130 — a link does not read by what the page it points at holds")
PYNAV
for bad in nope.html index.html; do
    rc=0
    ( cd "$GRAPH" && ./srs-dd/spec page refused.html --link "$bad" ) \
        >/dev/null 2>$WORK/srs-view-link.err || rc=$?
    [ "$rc" = 2 ] || { echo "INV-SPEC-130 — --link $bad exited $rc, expected 2"; exit 1; }
    grep -qF -- "$bad" $WORK/srs-view-link.err \
        || { echo "INV-SPEC-130 — the refusal does not name $bad"; cat $WORK/srs-view-link.err; exit 1; }
    [ -f "$GRAPH/refused.html" ] \
        && { echo "INV-SPEC-130 — a refused --link still wrote a page"; exit 1; }
done
# The pages beside this one are an argument of the reading that writes a page,
# so there is no call that names them with no page to link from: the refusal the
# viewer's two flags needed went with the flags.
# A specification past the graph's node limit, where the page's own note about
# what it dropped is built: the strip of links is read from the same call, and a
# name reused between the two would leave the page linking nothing. The bug this
# fixture exists for was invisible in a lab of two requirements.
NAV=$WORK/srs-view-nav
rm -rf "$NAV"; mkdir -p "$NAV/srs-dd/tools" "$NAV/specs"
engine_into "$NAV/srs-dd/tools"
command_into "$NAV/srs-dd"
cp "$GRAPH/specs/srs-config.json" "$NAV/specs/"
python3 - <<'PYBIG'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
lines = ["# Functional requirements — core", ""]
total = 160
for index in range(total):
    number = (index + 1) * 10
    nxt = (index + 2) * 10
    lines += ["### FR-CORE-%03d — Requirement %d" % (number, number), "",
              "```yaml", "status: implemented", "verification: T",
              "derives_from: []",
              "depends_on: [FR-CORE-%03d]" % nxt if index + 1 < total else "depends_on: []",
              "refines: []", "conflicts_with: []", "code: []", "tests: []",
              "created: 2026-10-06", "```", "",
              "The system **shall** act %d." % number, ""]
open(WORK + "/srs-view-nav/specs/10-fr-core.md", "w", encoding="utf-8").write("\n".join(lines))
PYBIG
( cd "$NAV" && ./srs-dd/spec page big.html --link arch.html ) >/dev/null
grep -q "are not drawn" "$NAV/big.html" \
    || { echo "INV-SPEC-130 — the lab did not reach the graph's limit, so the case is untested"; exit 1; }
grep -q '<a href="arch.html">the architecture document</a>' "$NAV/big.html" \
    || { echo "INV-SPEC-130 — the page dropped its links where the graph dropped nodes"; exit 1; }
echo "view-smoke: the links survive a page whose graph had to drop nodes"

# --- verifies: FR-VIEW-050 — a baseline whose row is written and whose commit is
# --- not made yet: the version resolves to nothing, and the sentence says which
# --- of the two is missing rather than handing over git's own error.
printf '# Baselines\n\n| Version | Date | Tag | What changed |\n|---|---|---|---|\n| 9.9.9 | 2026-10-06 | — | written, never committed |\n' \
    > "$NAV/specs/92-baselines.md"
rc=0
( cd "$NAV" && ./srs-dd/spec diff 9.9.9 ) >$WORK/srs-view-nocommit.out 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "FR-VIEW-050 — a baseline with no revision exited $rc, expected 2"; exit 1; }
grep -qF "9.9.9 is in the log and nothing in git history holds it" $WORK/srs-view-nocommit.out \
    || { echo "FR-VIEW-050 — it does not say the log holds the baseline and git does not"; cat $WORK/srs-view-nocommit.out; exit 1; }
echo "view-smoke: a baseline the log holds and git does not is said, not handed to git"
# srs-end: FR-VIEW-050

echo "view-smoke: the page links exactly the published pages its caller named"
# srs-end: INV-SPEC-130

# --- verifies: FR-VIEW-500 — an open question read by its identifier, through
# --- the reading that prints a record: its own fields and not a requirement's,
# --- the records its links name brought with it, and the kind named where
# --- nothing holds the identifier.
cat >> "$NAV/specs/91-open-issues.md" <<'MD'

## Q-040 — Whether the thing is read the way a record is read

```yaml
status: open
about: [FR-CORE-020]
settled_by: []
created: 2026-11-16
```

**Found:** while reading the specification.

**Decision needed:** whether this is printed by the reading that prints a requirement.
MD
( cd "$NAV" && ./srs-dd/spec show Q-040 ) > $WORK/srs-view-question.out 2>&1 \
    || { echo "FR-VIEW-500 — a question was not read by its identifier"; cat $WORK/srs-view-question.out; exit 1; }
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

printed = open(WORK + "/srs-view-question.out", encoding="utf-8").read()
for owed in ("Q-040:", "title: Whether the thing is read the way a record is read",
             "status: open", "about: [FR-CORE-020]", "created: 2026-11-16"):
    if owed not in printed:
        sys.exit("FAIL FR-VIEW-500 - the question was printed without %r:\n%s" % (owed, printed))
# What is being asked, and the paragraph saying what must be decided, are two
# fields: one answer carrying the body whole would print the second nowhere.
if "whether this is printed by the reading that prints a requirement." not in printed.split("decision:")[-1]:
    sys.exit("FAIL FR-VIEW-500 - what has to be decided is not a field of its own:\n%s" % printed)
if "while reading the specification." not in printed.split("statement:")[-1].split("decision:")[0]:
    sys.exit("FAIL FR-VIEW-500 - what is being asked did not come back:\n%s" % printed)
# The marker opening each paragraph is taken off, as a rationale's is.
if "**Decision needed:**" in printed:
    sys.exit("FAIL FR-VIEW-500 - the marker is printed as well as the field name:\n%s" % printed)
# And none of the thirteen fields a requirement has and a question has not.
for absent in ("verification:", "code:", "tests:", "depends_on:", "rationale:", "decisions:"):
    if absent in printed:
        sys.exit("FAIL FR-VIEW-500 - a field of the other kind was printed: %r\n%s" % (absent, printed))
PY
# A field of the other kind asked for by name is answered with the one sign,
# because a field asked for and carried by nothing is what it is for.
( cd "$NAV" && ./srs-dd/spec show Q-040 --fields title,verification,code ) > $WORK/srs-view-question.out 2>&1
grep -qE "^  verification: N/A$" $WORK/srs-view-question.out \
    || { echo "FR-VIEW-500 — a field the kind does not have was not answered with the one sign"; cat $WORK/srs-view-question.out; exit 1; }
# The records its links name come with it, which is the question a link is read for.
( cd "$NAV" && ./srs-dd/spec show Q-040 --linked ) > $WORK/srs-view-question.out 2>&1
grep -qE "^FR-CORE-020:" $WORK/srs-view-question.out \
    || { echo "FR-VIEW-500 — the record its link names did not come with it"; cat $WORK/srs-view-question.out; exit 1; }
# A requirement is read as it was before any of this.
( cd "$NAV" && ./srs-dd/spec show FR-CORE-020 ) > $WORK/srs-view-question.out 2>&1
grep -qE "^  verification: " $WORK/srs-view-question.out \
    || { echo "FR-VIEW-500 — a requirement lost a field of its own"; cat $WORK/srs-view-question.out; exit 1; }
# An identifier nothing holds is said in the words of the kind it names.
rc=0
( cd "$NAV" && ./srs-dd/spec show Q-990 ) > $WORK/srs-view-question.out 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FR-VIEW-500 — a question nobody holds exited $rc, expected 1"; exit 1; }
grep -qF "no question Q-990" $WORK/srs-view-question.out \
    || { echo "FR-VIEW-500 — it does not say which kind of record nobody holds"; cat $WORK/srs-view-question.out; exit 1; }
echo "view-smoke: an open question is read by its identifier, with its own fields and what its links name"
# srs-end: FR-VIEW-500

# --- verifies: FR-VIEW-510 — the questions a project holds, listed: the count
# --- with the tally of the statuses the format fixes, a line each in the form
# --- a citation takes, the archived ones among them, and the narrowing to one
# --- status.
mkdir -p "$NAV/specs/archive"
cat > "$NAV/specs/archive/91-open-issues.md" <<'MD'
# What this project has settled

## Q-020 — Whether a settled question is still listed

```yaml
status: settled
about: []
settled_by: [ADR-0001]
created: 2026-11-16
```

**Found:** while moving the settled ones out of the way.

**Decision needed:** nothing; this one is answered.
MD
( cd "$NAV" && ./srs-dd/spec questions ) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-510 — the questions were not listed"; cat $WORK/srs-view-list.out; exit 1; }
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

printed = open(WORK + "/srs-view-list.out", encoding="utf-8").read()
# The count, and the tally of the three statuses the format fixes for a question.
if "2 questions   open 1 · settled 1 · withdrawn 0" not in printed:
    sys.exit("FAIL FR-VIEW-510 - the count and the tally are not what the project holds:\n%s" % printed)
# A line each, in the form a citation takes, so that a line of this answer is
# what a report about that question has to carry anyway.
for owed in ("Q-020 — Whether a settled question is still listed (settled)",
             "Q-040 — Whether the thing is read the way a record is read (open)"):
    if owed not in printed:
        sys.exit("FAIL FR-VIEW-510 - the listing does not carry %r:\n%s" % (owed, printed))
# Ordered by number, which for a question moved to the archive is still its own.
if printed.index("Q-020 ") > printed.index("Q-040 "):
    sys.exit("FAIL FR-VIEW-510 - the questions are not ordered by number:\n%s" % printed)
PY
( cd "$NAV" && ./srs-dd/spec questions --status settled ) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-510 — the narrowing by status was refused"; cat $WORK/srs-view-list.out; exit 1; }
grep -qF "1 question settled" $WORK/srs-view-list.out \
    || { echo "FAIL FR-VIEW-510 — the narrowed count does not name the status"; cat $WORK/srs-view-list.out; exit 1; }
absent "Q-040 " $WORK/srs-view-list.out
( cd "$NAV" && ./srs-dd/spec questions --status withdrawn ) > $WORK/srs-view-list.out 2>&1
grep -qF "no question of that status among the 2 this project holds" $WORK/srs-view-list.out \
    || { echo "FAIL FR-VIEW-510 — an empty narrowing does not say what the project holds"; cat $WORK/srs-view-list.out; exit 1; }
echo "view-smoke: the questions are listed with their statuses tallied, the archived ones among them"
# srs-end: FR-VIEW-510

# --- verifies: FR-VIEW-520 — the decisions a project recorded, listed: a line
# --- each in the citation's form, ordered by number, the status as the project
# --- wrote it, and the narrowing to one status.
( cd "$NAV" && ./srs-dd/spec decide --status принято --about FR-CORE-020 <<'MD'
Первое решение этого проекта

Тело решения.
MD
) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-520 — the fixture's first decision was not written"; cat $WORK/srs-view-list.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec decide --status отклонено <<'MD'
Второе решение этого проекта

Тело решения.
MD
) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-520 — the fixture's second decision was not written"; cat $WORK/srs-view-list.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec decisions ) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-520 — the journal was not listed"; cat $WORK/srs-view-list.out; exit 1; }
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

printed = open(WORK + "/srs-view-list.out", encoding="utf-8").read()
if "2 decisions" not in printed:
    sys.exit("FAIL FR-VIEW-520 - the count is not what the journal holds:\n%s" % printed)
# The status as the project wrote it, never translated, and no tally: the
# format fixes no set of words for a decision's status.
for owed in ("ADR-0001 — Первое решение этого проекта (принято)",
             "ADR-0002 — Второе решение этого проекта (отклонено)"):
    if owed not in printed:
        sys.exit("FAIL FR-VIEW-520 - the journal does not carry %r:\n%s" % (owed, printed))
if "·" in printed:
    sys.exit("FAIL FR-VIEW-520 - a tally was printed over statuses the format does not fix:\n%s" % printed)
if printed.index("ADR-0001 ") > printed.index("ADR-0002 "):
    sys.exit("FAIL FR-VIEW-520 - the journal is not ordered by number:\n%s" % printed)
PY
( cd "$NAV" && ./srs-dd/spec decisions --status отклонено ) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-520 — the narrowing by status was refused"; cat $WORK/srs-view-list.out; exit 1; }
grep -qF "1 decision отклонено" $WORK/srs-view-list.out \
    || { echo "FAIL FR-VIEW-520 — the narrowed count does not name the status as written"; cat $WORK/srs-view-list.out; exit 1; }
absent "ADR-0001 " $WORK/srs-view-list.out
# A file under the log whose first heading is no decision — an index, a
# template, a draft nobody finished — is in no count and in no line.
printf '# Notes nobody finished\n' > "$NAV/specs/adr/notes.md"
( cd "$NAV" && ./srs-dd/spec decisions ) > $WORK/srs-view-list.out 2>&1 \
    || { echo "FAIL FR-VIEW-520 — the journal was not listed beside a file that is no decision"; cat $WORK/srs-view-list.out; exit 1; }
grep -qF "2 decisions" $WORK/srs-view-list.out \
    || { echo "FAIL FR-VIEW-520 — a file that is no decision was counted"; cat $WORK/srs-view-list.out; exit 1; }
absent "Notes nobody finished" $WORK/srs-view-list.out
echo "view-smoke: the decisions are listed in the citation's form, with the status the project wrote"
# srs-end: FR-VIEW-520

# --- verifies: FR-VIEW-530 — a decision read by its identifier, through the
# --- reading that prints a record: the fields its format declares, in the one
# --- form, and the status in the words the project wrote rather than any of
# --- the engine's. Two of them, because what the one carries and the other
# --- does not has to stand there as absent rather than be left out.
( cd "$NAV" && ./srs-dd/spec show ADR-0001 ) > $WORK/srs-view-adr.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — a decision was not read by its identifier"; cat $WORK/srs-view-adr.out; exit 1; }
# A field of identifiers stands on its own line as every other such field
# does, and not as the dashes a field of paths takes.
{ printf 'ADR-0001:\n  title: Первое решение этого проекта\n  status: принято\n'
  printf '  related_requirements: [FR-CORE-020]\n'; } > $WORK/srs-view-adr.want
diff -u $WORK/srs-view-adr.want $WORK/srs-view-adr.out \
    || { echo "FAIL FR-VIEW-530 — the decision was not printed in the one form"; exit 1; }
( cd "$NAV" && ./srs-dd/spec show ADR-0002 ) > $WORK/srs-view-adr.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — a decision naming no requirement was not read"; cat $WORK/srs-view-adr.out; exit 1; }
grep -qF "  related_requirements: N/A" $WORK/srs-view-adr.out \
    || { echo "FAIL FR-VIEW-530 — a field the decision carries nothing for was left out"; cat $WORK/srs-view-adr.out; exit 1; }
# The words of the refusal are the kind's, read off the identifier: until
# this, every identifier that was not a question was refused as a requirement.
rc=0
( cd "$NAV" && ./srs-dd/spec show ADR-0404 ) > $WORK/srs-view-adr.out 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-VIEW-530 — a decision nobody recorded was answered"; exit 1; }
grep -qF "no decision ADR-0404" $WORK/srs-view-adr.out \
    || { echo "FAIL FR-VIEW-530 — the refusal does not name the kind the identifier is of"; cat $WORK/srs-view-adr.out; exit 1; }
echo "view-smoke: a decision is read by its identifier, in the form every record is printed in"
# srs-end: FR-VIEW-530

# --- verifies: FR-VIEW-450 — a field this reading computes from a requirement's
# --- own fields comes back absent for a record that carries no such fields,
# --- rather than as a refusal or a traceback: the answer costs one call
# --- whatever the kind of the identifier in it.
( cd "$NAV" && ./srs-dd/spec show ADR-0001 --fields where ) > $WORK/srs-view-adr.out 2>&1 \
    || { echo "FAIL FR-VIEW-450 — a decision was not answered for the places it is realized"; cat $WORK/srs-view-adr.out; exit 1; }
grep -q "^  where: N/A$" $WORK/srs-view-adr.out \
    || { echo "FAIL FR-VIEW-450 — the places of a decision did not come back absent"; cat $WORK/srs-view-adr.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec show ADR-0001 --where ) > $WORK/srs-view-adr.out 2>&1 \
    || { echo "FAIL FR-VIEW-450 — a decision was not answered under the flag"; cat $WORK/srs-view-adr.out; exit 1; }
grep -q "^  where: N/A$" $WORK/srs-view-adr.out \
    || { echo "FAIL FR-VIEW-450 — the flag did not answer with the field absent"; cat $WORK/srs-view-adr.out; exit 1; }
echo "view-smoke: the places a decision is realized come back absent, not as a traceback"
# srs-end: FR-VIEW-450

# --- verifies: FR-VIEW-530 — what the reading says beside a field of
# --- identifiers is said of the records it keeps statuses for and of nothing
# --- else. A field of another kind names a decision, a part of a layer or the
# --- symbols a part declares, and each of those is a store this reading does
# --- not open: a question settled by a decision the project holds read
# --- `settled_by: [ADR-0001]  # ADR-0001 unknown`, which is the same words a
# --- requirement number nobody ever wrote gets, and a reader acts on them.
( cd "$NAV" && ./srs-dd/spec ask --about FR-CORE-020 <<'ASKED'
Вопрос, улаженный решением

Чем он улажен и почему именно так.
ASKED
) > $WORK/srs-view-noted.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — the fixture could not write a question"; cat $WORK/srs-view-noted.out; exit 1; }
NOTED=$(grep -o 'Q-[0-9][0-9]*' $WORK/srs-view-noted.out | head -1)
[ -n "$NOTED" ] \
    || { echo "FAIL FR-VIEW-530 — the fixture's question answered with no identifier"
         cat $WORK/srs-view-noted.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec set "$NOTED" settled_by=ADR-0001 ) > $WORK/srs-view-noted.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — the fixture could not name what settled the question"
         cat $WORK/srs-view-noted.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec show "$NOTED" --fields settled_by ) > $WORK/srs-view-noted.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — the settled question was not read"; cat $WORK/srs-view-noted.out; exit 1; }
grep -qxF "  settled_by: [ADR-0001]" $WORK/srs-view-noted.out \
    || { echo "FAIL FR-VIEW-530 — the reading says something beside a decision it does not index"
         cat $WORK/srs-view-noted.out; exit 1; }
# And the note a reader does act on stands: a requirement named in a link
# field that the specification holds no record for is said to be unknown,
# which is this reading's own index answering about its own kind.
# The number is one this lab holds no record at: its requirements run in
# steps of ten, so a number between two of them is nobody's.
( cd "$NAV" && ./srs-dd/spec set FR-CORE-020 depends_on=FR-CORE-995 ) > $WORK/srs-view-noted.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — the fixture could not write a link to a number nobody wrote"
         cat $WORK/srs-view-noted.out; exit 1; }
( cd "$NAV" && ./srs-dd/spec show FR-CORE-020 --fields depends_on ) > $WORK/srs-view-noted.out 2>&1 \
    || { echo "FAIL FR-VIEW-530 — the requirement was not read"; cat $WORK/srs-view-noted.out; exit 1; }
grep -qxF "  depends_on: [FR-CORE-995]  # FR-CORE-995 unknown" $WORK/srs-view-noted.out \
    || { echo "FAIL FR-VIEW-530 — a link nobody can follow is no longer said to be unknown"
         cat $WORK/srs-view-noted.out; exit 1; }
echo "view-smoke: a status is said beside a link only for the kind this reading keeps an index of"
# srs-end: FR-VIEW-530

# --- verifies: FR-VIEW-280 — a search says which documents it never reads,
# --- on a hit and on a miss alike: a reader never told that four files of the
# --- specification are out of reach concludes the search covers all of it,
# --- and reaches for a search of their own over the files.
( cd $WORK/srs-view && ./srs-dd/spec list --grep "zzz-nothing-holds-this" ) > $WORK/srs-view-grep.out 2>&1 \
    || { echo "FAIL FR-VIEW-280 — a search that matched nothing was refused"; cat $WORK/srs-view-grep.out; exit 1; }
grep -qF "nothing matches" $WORK/srs-view-grep.out \
    || { echo "FAIL FR-VIEW-280 — a search that matched nothing did not say so"; cat $WORK/srs-view-grep.out; exit 1; }
for named in 90-traceability.md 91-open-issues.md; do
    grep -qF "$named" $WORK/srs-view-grep.out \
        || { echo "FAIL FR-VIEW-280 — a search that matched nothing did not name $named as never read"
             cat $WORK/srs-view-grep.out; exit 1; }
done
# The archive of a project that has settled nothing is not among them: the
# directory ships with the framework and holds no document, so nothing of it
# was left out.
absent "specs/archive" $WORK/srs-view-grep.out
# And on a hit: the same sentence, so the answer does not change shape with
# whether anything was found.
( cd $WORK/srs-view && ./srs-dd/spec list --grep "statement" ) > $WORK/srs-view-grep.out 2>&1 \
    || { echo "FAIL FR-VIEW-280 — a search that matched was refused"; cat $WORK/srs-view-grep.out; exit 1; }
grep -qF "90-traceability.md" $WORK/srs-view-grep.out \
    || { echo "FAIL FR-VIEW-280 — a search that matched did not name what it never reads"
         cat $WORK/srs-view-grep.out; exit 1; }
# A filter says the question is about requirements, and then the prose was
# not searched at all: naming what is never read would be a second reason
# for the same silence.
( cd $WORK/srs-view && ./srs-dd/spec list --grep "statement" --area CORE ) > $WORK/srs-view-grep.out 2>&1 \
    || { echo "FAIL FR-VIEW-280 — a narrowed search was refused"; cat $WORK/srs-view-grep.out; exit 1; }
absent "90-traceability.md" $WORK/srs-view-grep.out
echo "view-smoke: a search names the documents it never reads, on a hit and on a miss"
# srs-end: FR-VIEW-280
