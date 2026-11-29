#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Deleting a record whole: one the history does not hold goes out of its file
# with the records around it untouched, one the history holds is refused with
# the lifecycle named, a number standing in another record's reasons is not
# the record, and a project outside git has published nothing.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-drop
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-240
# A record is published when a commit carries its heading. The fixture commits
# one requirement and one question, then writes two more that nobody has seen,
# and the reasons of the committed one name a number no record ever had.
cat >> specs/10-fr-core.md <<'MD'

### FR-CORE-020 — The one the history holds

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** stand in the history.

**Rationale.** And its reasons name `FR-CORE-015`, which no record is yet.
MD
./srs-dd/spec ask > /dev/null 2>&1 <<'MD'
The question the history holds

**Decision needed:** keep it.
MD
git init -q .
git add -A
git -c user.email=ci@example.com -c user.name=CI commit -qm published >/dev/null

./srs-dd/spec new --area CORE --type FR > /dev/null 2>&1 <<'MD'
The one nobody has seen

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** be deleted whole.

**Rationale.** Written in the wrong place.
MD
./srs-dd/spec ask > /dev/null 2>&1 <<'MD'
The question nobody has seen

**Decision needed:** delete it.
MD
cp specs/10-fr-core.md $WORK/drop-before.md
./srs-dd/spec drop FR-CORE-030 > $WORK/drop.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — a record no commit carries was not deleted"; cat $WORK/drop.log; exit 1; }
grep -qF "FR-CORE-030 deleted" $WORK/drop.log \
    || { echo "FAIL FR-SPEC-240 — the answer does not name the record deleted"; cat $WORK/drop.log; exit 1; }
if grep -q "10-fr-core" $WORK/drop.log; then
    echo "FAIL FR-SPEC-240 — the answer hands out the file the record stood in"; cat $WORK/drop.log; exit 1
fi
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

text = open("specs/10-fr-core.md", encoding="utf-8").read()
if "FR-CORE-030" in text:
    sys.exit("FAIL FR-SPEC-240 - something of the record is still in the file:\n%s" % text)
if "The one nobody has seen" in text or "Written in the wrong place." in text:
    sys.exit("FAIL FR-SPEC-240 - the record went but its prose stayed")
# The records around it are byte for byte what they were, and the file does
# not gain a gap where something used to be.
before = open(WORK + "/drop-before.md", encoding="utf-8").read().split("\n")
kept = [line for line in before if "FR-CORE-030" not in line]
if "\n\n\n" in text:
    sys.exit("FAIL FR-SPEC-240 - the file carries a gap where the record stood")
for line in ("### FR-CORE-020 — The one the history holds", "The system **shall** stand in the history.",
             "### FR-CORE-010 — The first requirement"):
    if line not in text and line in "\n".join(kept):
        sys.exit("FAIL FR-SPEC-240 - a record around it lost a line: %r" % line)
PY
./srs-dd/spec drop Q-020 > $WORK/drop.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — a question no commit carries was not deleted"; cat $WORK/drop.log; exit 1; }
grep -qF "Q-020 deleted" $WORK/drop.log \
    || { echo "FAIL FR-SPEC-240 — the question was not answered for by its identifier"; cat $WORK/drop.log; exit 1; }
if grep -q "^## Q-020" specs/91-open-issues.md; then
    echo "FAIL FR-SPEC-240 — the question is still in the document"; exit 1
fi
grep -q "^## Q-010" specs/91-open-issues.md \
    || { echo "FAIL FR-SPEC-240 — the question the history holds went with it"; exit 1; }
./srs-dd/spec check > $WORK/drop-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — the specification does not pass after the deletions"; cat $WORK/drop-check.log; exit 1; }

# A record the history holds is refused, and the refusal names the lifecycle
# rather than only saying no.
cp specs/10-fr-core.md $WORK/drop-before.md
cp specs/91-open-issues.md $WORK/drop-questions.md
for id in FR-CORE-020 Q-010; do
    rc=0
    ./srs-dd/spec drop "$id" > $WORK/drop.log 2>&1 || rc=$?
    [ "$rc" != 0 ] || { echo "FAIL FR-SPEC-240 — $id is in the history and was deleted"; exit 1; }
    grep -qF "is in the history of this project" $WORK/drop.log \
        || { echo "FAIL FR-SPEC-240 — the refusal of $id does not say why"; cat $WORK/drop.log; exit 1; }
    grep -qF "withdrawn" $WORK/drop.log \
        || { echo "FAIL FR-SPEC-240 — the refusal does not name what to do instead"; cat $WORK/drop.log; exit 1; }
done
cmp -s specs/10-fr-core.md $WORK/drop-before.md \
    || { echo "FAIL FR-SPEC-240 — a refused deletion changed the file"; exit 1; }
cmp -s specs/91-open-issues.md $WORK/drop-questions.md \
    || { echo "FAIL FR-SPEC-240 — a refused deletion changed the questions"; exit 1; }

# A number standing in another record's reasons is not that record: the
# committed requirement's reasons name FR-CORE-015, so the history holds that
# number in a line of prose, and a record written under it now is deletable.
./srs-dd/spec new --beside FR-CORE-010 > $WORK/drop.log 2>&1 <<'MD'
The one whose number was named in somebody else's reasons

```yaml
status: deferred
verification: T
created: 2026-11-16
code: []
tests: []
```

The system **shall** be deletable all the same.
MD
written=$(sed -n 's/^\(FR-CORE-[0-9]*\) written$/\1/p' $WORK/drop.log)
[ "$written" = "FR-CORE-015" ] \
    || { echo "FAIL FR-SPEC-240 — the fixture wrote $written, not the number the committed reasons name"; cat $WORK/drop.log; exit 1; }
./srs-dd/spec drop "$written" > $WORK/drop.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — a record whose number appears in another's reasons was refused"; cat $WORK/drop.log; exit 1; }

# A record nobody holds at all.
rc=0
./srs-dd/spec drop FR-NOPE-999 > $WORK/drop.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-240 — a record nobody holds was deleted"; exit 1; }
grep -qF "no record FR-NOPE-999" $WORK/drop.log \
    || { echo "FAIL FR-SPEC-240 — the refusal does not name the record nobody holds"; cat $WORK/drop.log; exit 1; }

# A decision is addressable by its identifier since the engine writes one,
# and it is a file of its own: there is no file to take it out of, so the call
# is refused and the record is left exactly as it stood.
printf '%s' 'A decision nobody has seen

It stands on nothing.

## Context

The lab wrote it.

## Decision

This.
' | ./srs-dd/spec decide --status accepted > $WORK/drop-decide.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — the fixture could not write a decision"; cat $WORK/drop-decide.log; exit 1; }
adr=$(sed -n 's/^\(ADR-[0-9]*\) written$/\1/p' $WORK/drop-decide.log)
[ -n "$adr" ] || { echo "FAIL FR-SPEC-240 — the fixture's decision has no identifier"; cat $WORK/drop-decide.log; exit 1; }
before=$(cksum specs/adr/"$adr"-*.md)
rc=0
./srs-dd/spec drop "$adr" > $WORK/drop.log 2>&1 || rc=$?
[ "$rc" != 0 ] || { echo "FAIL FR-SPEC-240 — a decision was deleted out of its own file"; cat $WORK/drop.log; exit 1; }
grep -qF "is a decision" $WORK/drop.log \
    || { echo "FAIL FR-SPEC-240 — the refusal does not say that the record is a decision"; cat $WORK/drop.log; exit 1; }
[ "$(cksum specs/adr/"$adr"-*.md)" = "$before" ] \
    || { echo "FAIL FR-SPEC-240 — the refused deletion changed the decision"; exit 1; }

# A project outside git has published nothing, so its records are deletable.
rm -rf .git
./srs-dd/spec drop FR-CORE-020 > $WORK/drop.log 2>&1 \
    || { echo "FAIL FR-SPEC-240 — a project outside git could not delete a record"; cat $WORK/drop.log; exit 1; }
# srs-end: FR-SPEC-240

cd - >/dev/null
rm -rf "$LAB"
echo "drop-smoke: a record the history does not hold is deleted whole, and one it holds is refused"
