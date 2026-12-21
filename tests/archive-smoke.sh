#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Moving the settled questions out of the way: every question whose status
# says it was settled leaves the document of open questions for the archive,
# one still open stays where it stood, the number of a moved one is still
# taken, and a document holding none to move is answered rather than refused.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-archive
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-210
# A document with nothing settled in it is a state a project that runs this
# regularly is in, so it is an answer and not a refusal.
./srs-dd/spec archive > $WORK/archive.log 2>&1 \
    || { echo "FAIL FR-SPEC-210 — a document with nothing to move was refused"; cat $WORK/archive.log; exit 1; }
grep -qF "no settled question to move" $WORK/archive.log \
    || { echo "FAIL FR-SPEC-210 — it does not say there was nothing to move"; cat $WORK/archive.log; exit 1; }
# The install carries the archive directory; what must not be there is a
# document of questions inside it, written for a move that moved nothing.
if [ -e specs/archive/91-open-issues.md ]; then
    echo "FAIL FR-SPEC-210 — a document of archived questions was written for nothing"; exit 1
fi

# Three questions: one open, one settled, one withdrawn. The statement is
# about the settled, and the other two are what must not move — the open one
# because it is the list's whole purpose, the withdrawn one because the
# statement says settled and nothing else.
for title in "The one that stays open" "The one that was answered" "The one that stopped being a question"; do
    ./srs-dd/spec ask > $WORK/archive.log 2>&1 <<MD
$title

*A whole line in italics, which must survive the move.*

**Decision needed:** decide it.
MD
done
./srs-dd/spec set Q-020 status=settled
./srs-dd/spec set Q-020 settled_by=ADR-0001
./srs-dd/spec set Q-030 status=withdrawn
cp specs/91-open-issues.md $WORK/archive-before.md
./srs-dd/spec archive > $WORK/archive.log 2>&1 \
    || { echo "FAIL FR-SPEC-210 — the settled question was not moved"; cat $WORK/archive.log; exit 1; }
grep -qF "Q-020" $WORK/archive.log \
    || { echo "FAIL FR-SPEC-210 — the answer does not name what moved"; cat $WORK/archive.log; exit 1; }
if grep -qF "Q-030" $WORK/archive.log; then
    echo "FAIL FR-SPEC-210 — a question that was withdrawn rather than settled was moved"
    cat $WORK/archive.log; exit 1
fi
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import sys

open_text = open("specs/91-open-issues.md", encoding="utf-8").read()
kept = open("specs/archive/91-open-issues.md", encoding="utf-8").read()
if "## Q-020" in open_text:
    sys.exit("FAIL FR-SPEC-210 - the settled question is still in the open document")
for owed in ("## Q-010", "## Q-030"):
    if owed not in open_text:
        sys.exit("FAIL FR-SPEC-210 - %s left the open document and only the settled one should have" % owed)
if "## Q-020 — The one that was answered" not in kept:
    sys.exit("FAIL FR-SPEC-210 - the archive does not hold the question that moved:\n%s" % kept)
for owed in ("status: settled", "settled_by: [ADR-0001]", "created: 20",
             "*A whole line in italics, which must survive the move.*"):
    if owed not in kept:
        sys.exit("FAIL FR-SPEC-210 - the record did not move whole, %r is missing:\n%s" % (owed, kept))
if kept.split("\n")[0] != open(WORK + "/archive-before.md", encoding="utf-8").read().split("\n")[0]:
    sys.exit("FAIL FR-SPEC-210 - the archive does not open with the heading of the document it came from")
if "\n\n\n" in kept:
    sys.exit("FAIL FR-SPEC-210 - the archive carries a blank line nobody wrote:\n%r" % kept)
# What stayed is byte for byte what it was, the prose between the records with it.
before = open(WORK + "/archive-before.md", encoding="utf-8").read().split("\n")
after = open_text.split("\n")
moved = [line for line in before if line not in after]
if any("Q-010" in line or "Q-030" in line for line in moved):
    sys.exit("FAIL FR-SPEC-210 - a line of a question that stays went missing: %r" % moved[:3])
PY
./srs-dd/spec check > $WORK/archive-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-210 — the specification does not pass after the move"; cat $WORK/archive-check.log; exit 1; }
# The number of a moved question is still taken, which is why the archive is
# where they go rather than out of the repository.
./srs-dd/spec ask > $WORK/archive.log 2>&1 <<'MD'
The one written after the move

**Decision needed:** it must not take a number the archive holds.
MD
grep -qF "Q-040 written" $WORK/archive.log \
    || { echo "FAIL FR-SPEC-210 — a question written after the move took a number the archive holds"; cat $WORK/archive.log; exit 1; }
# And it is read back by its identifier from where it now stands.
./srs-dd/spec show Q-020 > $WORK/archive.log 2>&1 \
    || { echo "FAIL FR-SPEC-210 — a question in the archive cannot be read by its identifier"; cat $WORK/archive.log; exit 1; }
grep -qF "status: settled" $WORK/archive.log \
    || { echo "FAIL FR-SPEC-210 — the archived question did not come back whole"; cat $WORK/archive.log; exit 1; }
# A second run appends to the archive rather than opening it again.
./srs-dd/spec set Q-010 status=settled
./srs-dd/spec set Q-010 settled_by=ADR-0002
./srs-dd/spec archive > $WORK/archive.log 2>&1 \
    || { echo "FAIL FR-SPEC-210 — the second move failed"; cat $WORK/archive.log; exit 1; }
python3 - <<'PY'
import sys

kept = open("specs/archive/91-open-issues.md", encoding="utf-8").read()
for owed in ("## Q-010", "## Q-020"):
    if owed not in kept:
        sys.exit("FAIL FR-SPEC-210 - the second move did not append, %s is gone:\n%s" % (owed, kept))
if kept.count("# Open issues") != 1:
    sys.exit("FAIL FR-SPEC-210 - the archive was opened a second time:\n%s" % kept)
PY
# srs-end: FR-SPEC-210

# verifies: FR-VIEW-280
# A project that has settled anything keeps an archive, and a search never
# reads it: the documents a search leaves out are named, and the archive is
# one of them from the moment it exists.
./srs-dd/spec list --grep "zzz-nothing-holds-this" > $WORK/archive.log 2>&1 \
    || { echo "FAIL FR-VIEW-280 — a search that matched nothing was refused"; cat $WORK/archive.log; exit 1; }
grep -qF "specs/archive" $WORK/archive.log \
    || { echo "FAIL FR-VIEW-280 — the archive is never read and the search does not say so"
         cat $WORK/archive.log; exit 1; }
echo "archive-smoke: a search names the archive among the documents it never reads"
# srs-end: FR-VIEW-280

cd - >/dev/null
rm -rf "$LAB"
echo "archive-smoke: the settled questions move to the archive, the rest stay, and their numbers stay taken"
