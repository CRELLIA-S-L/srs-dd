#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing one field of one requirement, addressed by its identifier: the value
# lands, and nothing else in the file moves.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
. tools/test_lib.sh

LAB=/tmp/srs-set
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --area CORE --grounds no --arch no --ci none >/dev/null
cat >> "$LAB/specs/10-fr-core.md" <<'MD'

### FR-CORE-020 — The one being written

```yaml
status: deferred
verification: T
created: 2026-01-05
code: []
tests: []
```

The system **shall** be the one this suite writes into.

**Rationale.** Its neighbour below must not move.

### FR-CORE-030 — The neighbour that must not move

```yaml
status: deferred
verification: T
created: 2026-01-05
```

The system **shall** be left exactly as it was.

**Rationale.** A write addressed by identifier reaches one block.
MD
# A real file for the `code` field to point at: the checker refuses a path
# that is not there, and this suite is about the write and not about that.
mkdir -p "$LAB/src"
printf 'pass\n' > "$LAB/src/app.py"
cd "$LAB" || exit 9

# verifies: FR-SPEC-080
# The neighbour's block, byte for byte, before anything is written.
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > /tmp/set-neighbour-before.txt

./srs-dd/spec set FR-CORE-020 status=implemented > /tmp/set.log
grep -qE "^status: implemented" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the status was not written"; cat /tmp/set.log; exit 1; }

# Replaced where it stood, not appended beside itself: a writer that only
# appends leaves the key twice, which the checker catches a step later and
# this catches here.
[ "$(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md | grep -c '^status:')" = 1 ] \
    || { echo "FAIL FR-SPEC-080 — the field stands twice in the block"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# A field that was there with an empty value, and one scalar left alone.
./srs-dd/spec set FR-CORE-020 code=src/app.py >> /tmp/set.log
grep -qE "^code: \[?src/app\.py\]?" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — the list field was not written"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }
grep -qE "^verification: T" <(sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md) \
    || { echo "FAIL FR-SPEC-080 — another field of the same block was lost"; sed -n '/^### FR-CORE-020/,/^```$/p' specs/10-fr-core.md; exit 1; }

# The prose of the record it wrote into is untouched.
grep -q "be the one this suite writes into" specs/10-fr-core.md \
    || { echo "FAIL FR-SPEC-080 — the statement was lost"; exit 1; }

# And the neighbour, byte for byte.
sed -n '/^### FR-CORE-030/,$p' specs/10-fr-core.md > /tmp/set-neighbour-after.txt
cmp -s /tmp/set-neighbour-before.txt /tmp/set-neighbour-after.txt \
    || { echo "FAIL FR-SPEC-080 — the neighbouring requirement moved"; diff /tmp/set-neighbour-before.txt /tmp/set-neighbour-after.txt; exit 1; }

# The specification still parses: a write that leaves a file the checker
# refuses has written nothing worth having.
./srs-dd/spec check >/tmp/set-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-080 — the checker refuses the file after the write"; cat /tmp/set-check.log; exit 1; }
# srs-end: FR-SPEC-080

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "set-smoke: one field of one requirement is written by identifier, and nothing else moves"
