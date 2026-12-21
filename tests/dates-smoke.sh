#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-dd/spec dates: the one operation that writes requirement blocks.
#
# verifies: FR-SPEC-020, INV-SPEC-090
#
# It is run by a person, on purpose, once — so what matters is that it
# writes the date the history holds and not today's, that a second run
# costs nothing, and that it refuses rather than inventing a date where
# the history cannot be read.
set -eo pipefail

# srs-end: FR-SPEC-020, INV-SPEC-090
# implements: FR-CI-090
# The lab below runs `git init` and commits into it; a hook hands its own
# GIT_INDEX_FILE and GIT_DIR down to everything this suite starts, and
# without this the commits would land in the one being prepared.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-dates
rm -rf "$LAB"; mkdir -p "$LAB/srs-dd/tools" "$LAB/specs"
engine_into "$LAB/srs-dd/tools"
command_into "$LAB/srs-dd"
printf '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"]}\n' \
    > "$LAB/specs/srs-config.json"

block() {   # block <id> <title>
    printf '\n### %s — %s\n\n```yaml\nstatus: deferred\nverification: T\nderives_from: []\ndepends_on: []\nrefines: []\nconflicts_with: []\ncode: []\ntests: []\n```\n\nThe system **shall** act.\n' "$1" "$2"
}

( cd "$LAB" && git init -q . && git config user.email t@t && git config user.name t )
{ printf '# core\n'; block FR-CORE-010 "First"; } > "$LAB/specs/10-fr-core.md"
( cd "$LAB" && git add -A && git commit -qm first --date=2026-01-15T10:00:00 \
  && GIT_COMMITTER_DATE=2026-01-15T10:00:00 git commit -q --amend --no-edit --date=2026-01-15T10:00:00 )
{ printf '# core\n'; block FR-CORE-010 "First"; block FR-CORE-020 "Second"; } \
    > "$LAB/specs/10-fr-core.md"
( cd "$LAB" && git add -A && GIT_COMMITTER_DATE=2026-06-20T10:00:00 \
  git commit -q -m second --date=2026-06-20T10:00:00 )

# --dry-run writes nothing at all.
before=$(cksum < "$LAB/specs/10-fr-core.md")
( cd "$LAB" && srs-dd/spec dates --dry-run ) > $WORK/dates-dry.log 2>&1
[ "$(cksum < "$LAB/specs/10-fr-core.md")" = "$before" ] \
    || { echo "FAIL FR-SPEC-020 — --dry-run wrote to the specification"; exit 1; }
# verifies: INV-SPEC-190
# The report names the records it dated and not the files they sit in.
if grep -q "\.md" $WORK/dates-dry.log; then
    echo "FAIL INV-SPEC-190 — the report hands out the files the records are written in"
    cat $WORK/dates-dry.log; exit 1
fi
# srs-end: INV-SPEC-190
grep -qF "FR-CORE-010 created 2026-01-15" $WORK/dates-dry.log \
    || { echo "FAIL FR-SPEC-020 — the dry run did not name the date"
         cat $WORK/dates-dry.log; exit 1; }

# The real run writes the date each identifier first appeared — not today's,
# which is the whole point: a date invented now makes everything look new.
( cd "$LAB" && srs-dd/spec dates ) > $WORK/dates.log 2>&1
grep -qF "created: 2026-01-15" "$LAB/specs/10-fr-core.md" \
    || { echo "FAIL FR-SPEC-020 — the first requirement was not dated"
         cat "$LAB/specs/10-fr-core.md"; exit 1; }
grep -qF "created: 2026-06-20" "$LAB/specs/10-fr-core.md" \
    || { echo "FAIL FR-SPEC-020 — the second requirement got the wrong date"
         cat "$LAB/specs/10-fr-core.md"; exit 1; }
absent "created: $(date +%Y-%m-%d)" "$LAB/specs/10-fr-core.md"

# And the specification still parses.
( cd "$LAB" && srs-dd/spec check --no-write ) > $WORK/dates-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-020 — the dated specification does not parse"
         cat $WORK/dates-check.log; exit 1; }

# A second run costs nothing, so nobody has to remember whether it was done.
after=$(cksum < "$LAB/specs/10-fr-core.md")
( cd "$LAB" && srs-dd/spec dates ) > $WORK/dates-again.log 2>&1
[ "$(cksum < "$LAB/specs/10-fr-core.md")" = "$after" ] \
    || { echo "FAIL FR-SPEC-020 — a second run rewrote what was already dated"
         exit 1; }
grep -qF "0 requirement(s) dated" $WORK/dates-again.log \
    || { echo "FAIL FR-SPEC-020 — a second run claims to have dated something"
         cat $WORK/dates-again.log; exit 1; }

# A file may document the format with an example requirement inside a
# fence, and that example is not a requirement. A tool that edits the same
# files the checker reads has to treat fences the way the checker does, or
# it edits documentation.
cat >> "$LAB/specs/10-fr-core.md" <<'MD'

**Rationale.** The format, by example:

````markdown
### FR-CORE-999 — Not a requirement at all

```yaml
status: deferred
verification: T
```

The system **shall** never be counted.
````
MD
( cd "$LAB" && git add -A \
  && GIT_COMMITTER_DATE=2026-07-01T10:00:00 \
     git commit -q -m documented --date=2026-07-01T10:00:00 )
( cd "$LAB" && srs-dd/spec dates ) > $WORK/dates-fence.log 2>&1
python3 - "$LAB/specs/10-fr-core.md" <<'PY'
import sys
text = open(sys.argv[1], encoding="utf-8").read()
start = text.index("````markdown")
fenced = text[start:text.index("````", start + 12)]
assert "created:" not in fenced, \
    "the dating tool wrote into a fenced example, which is documentation"
PY

# Where the history cannot be read it refuses, rather than inventing a date
# from today — which would be wrong in the direction that makes every
# requirement look new.
NOGIT=$WORK/srs-dates-nogit
rm -rf "$NOGIT"; mkdir -p "$NOGIT/srs-dd/tools" "$NOGIT/specs"
engine_into "$NOGIT/srs-dd/tools"
command_into "$NOGIT/srs-dd"
cp "$LAB/specs/srs-config.json" "$NOGIT/specs/"
{ printf '# core\n'; block FR-CORE-010 "First"; } > "$NOGIT/specs/10-fr-core.md"
rc=0
( cd "$NOGIT" && srs-dd/spec dates ) > $WORK/dates-nogit.log 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "FAIL FR-SPEC-020 — no history, exit $rc, expected 2"
                   cat $WORK/dates-nogit.log; exit 1; }
absent "created:" "$NOGIT/specs/10-fr-core.md"

# And where there is no git on the path at all: the same refusal and not a
# traceback. A PATH holding one empty directory, so the only thing missing
# is git — the dating used to guard this itself and the gate did not, and
# both read one call now.
NOPATH=$WORK/srs-dates-nopath
rm -rf "$NOPATH"; mkdir -p "$NOPATH"
rc=0
( cd "$NOGIT" && PATH="$NOPATH" "$(command -v python3)" srs-dd/spec dates ) \
    > $WORK/dates-nopath.log 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "FAIL FR-SPEC-020 — no git, exit $rc, expected 2"
                   cat $WORK/dates-nopath.log; exit 1; }
absent "Traceback" $WORK/dates-nopath.log
grep -q "the history could not be read" $WORK/dates-nopath.log
absent "created:" "$NOGIT/specs/10-fr-core.md"
rm -rf "$NOPATH"

# srs-end: FR-CI-090
# --- verifies: INV-SPEC-090 — what has never been committed is named in the
# --- order of its numbers, FR-CORE-1000 after FR-CORE-200 and not before it.
{ block FR-CORE-1000 "Wide"; block FR-CORE-200 "Narrow"; } >> "$LAB/specs/10-fr-core.md"
( cd "$LAB" && srs-dd/spec dates --dry-run ) > $WORK/dates-order.log 2>&1
grep -qF "not dated: FR-CORE-200, FR-CORE-1000." $WORK/dates-order.log \
    || { echo "FAIL INV-SPEC-090 — undated identifiers are not ordered by number"
         cat $WORK/dates-order.log; exit 1; }

echo "dates-smoke: a specification is dated from its own history, once"
# srs-end: INV-SPEC-090
# --- verifies: IF-SPEC-040 — a requirement whose area joins two words with an
# --- underscore is found in the history and dated like any other, in a file
# --- that lies in a folder grouping areas.
printf '{"areas": {"CORE": {}, "MAP_ILAND": {}}, "code_roots": ["src"], "test_roots": ["t"]}\n' \
    > "$LAB/specs/srs-config.json"
mkdir -p "$LAB/specs/MAPS"
{ printf '# map iland\n'; block FR-MAP_ILAND-010 "An island"; } > "$LAB/specs/MAPS/10-fr-map_iland.md"
( cd "$LAB" && git add -A && GIT_COMMITTER_DATE=2026-08-01T10:00:00 \
  git commit -q -m maps --date=2026-08-01T10:00:00 )
( cd "$LAB" && srs-dd/spec dates ) > $WORK/dates-area.log 2>&1
grep -qF "created: 2026-08-01" "$LAB/specs/MAPS/10-fr-map_iland.md" \
    || { echo "FAIL IF-SPEC-040 — a requirement in an area of two words was not dated"
         cat $WORK/dates-area.log; exit 1; }
echo "dates-smoke: an area of two words is dated from the history too"
# srs-end: IF-SPEC-040
