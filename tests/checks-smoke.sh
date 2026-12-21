#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Running the checks a project registers: every check the verification
# document's table names is run, several at a time at the width the project
# declared, and a check that failed does not stop the ones after it — the
# answer names every one that failed, and the run ends on the code a failure
# is worth.
# Three refusals leave nothing run: a project whose verification document
# names no check at all, a row naming a file that is not there, and a width
# the configuration will not hold.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
ROOT=$(pwd)
. tools/test_lib.sh
LAB=${SRS_DD_WORK:-/tmp}/srs-checks
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
MARKS=$LAB/marks

# Each check records when it started and when it stopped, so that whether two
# of them were running at the same moment is read off the clock rather than
# guessed from how long the whole run took.
writes_check() {
    cat > "tests/$1.sh" <<CHECK
#!/bin/sh
mkdir -p "$MARKS"
python3 -c 'import time; print(time.time())' > "$MARKS/$1.start"
echo "\${SRS_DD_WORK-unset}" > "$MARKS/$1.work"
if [ -d "\${SRS_DD_WORK-/nowhere}" ]; then echo yes; else echo no; fi > "$MARKS/$1.dir"
ls -A "\${SRS_DD_WORK-/nowhere}" 2>/dev/null | wc -l | tr -d ' ' > "$MARKS/$1.entries"
echo left > "\${SRS_DD_WORK-/tmp}/$1.left" 2>/dev/null || true
sleep 1
python3 -c 'import time; print(time.time())' > "$MARKS/$1.end"
echo "$1 ran"
exit $2
CHECK
    chmod +x "tests/$1.sh"
}
mkdir -p tests
writes_check first 1
writes_check second 0
writes_check third 0

# The table of checks is the project's own: the words of its heading are not
# this engine's, so the engine finds the table by the shape of its rows, and
# the fixture writes the heading in words of its own to prove it.
cat >> specs/50-verification.md <<'TABLE'

## What each file of checks covers

| Check | Covers |
|---|---|
| `tests/first.sh` | the one that fails |
TABLE
./srs-dd/spec suite tests/second.sh --covers "the second" >/dev/null
./srs-dd/spec suite tests/third.sh --covers "the third" >/dev/null

overlapped() {
    python3 - "$MARKS" <<'PY'
import itertools, pathlib, sys
marks = pathlib.Path(sys.argv[1])
spans = {}
for start in sorted(marks.glob("*.start")):
    end = start.with_suffix(".end")
    if end.exists():
        spans[start.stem] = (float(start.read_text()), float(end.read_text()))
pairs = [(a, b) for a, b in itertools.combinations(sorted(spans), 2)
         if spans[a][0] < spans[b][1] and spans[b][0] < spans[a][1]]
print(len(pairs))
PY
}

# verifies: FR-CI-240
# As many as the machine can run at once is what a project that declared
# nothing gets: a count is true of the machine it was written on and wrong
# on the next, so the default is read off the machine and this suite reads
# the same machine itself to have something to compare the answer against.
WIDE=$(python3 - <<'PY'
import os
counted = getattr(os, "process_cpu_count", None)
affinity = getattr(os, "sched_getaffinity", None)
if counted is not None:
    print(counted() or 1)
elif affinity is not None:
    print(len(affinity(0)) or 1)
else:
    print(os.cpu_count() or 1)
PY
)
[ "$WIDE" -ge 1 ] || { echo "FAIL FR-CI-240 — this machine reported $WIDE processors"; exit 1; }
rm -rf "$MARKS"
rc=0
./srs-dd/spec checks > "$LAB/run.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FAIL FR-CI-240 — a set holding a failing check ended on $rc, not 1"; cat "$LAB/run.log"; exit 1; }
# Past the first that failed: the two after it ran, and the answer says which failed.
for name in first second third; do
    [ -f "$MARKS/$name.end" ] \
        || { echo "FAIL FR-CI-240 — $name did not run to the end after an earlier check failed"; cat "$LAB/run.log"; exit 1; }
done
grep -qF "tests/first.sh" "$LAB/run.log" \
    || { echo "FAIL FR-CI-240 — the check that failed was not named"; cat "$LAB/run.log"; exit 1; }
absent "tests/second.sh" "$LAB/run.log"
grep -qF "at $WIDE at a time" "$LAB/run.log" \
    || { echo "FAIL FR-CI-240 — a project declaring nothing was not run at the $WIDE this machine can run at once"; cat "$LAB/run.log"; exit 1; }
# Three checks of a second each, on a machine that can run three at once:
# every one of the three pairs overlaps. A machine narrower than that is
# answered for by the declared widths below and nothing is asserted here.
if [ "$WIDE" -ge 3 ]; then
    [ "$(overlapped)" = 3 ] \
        || { echo "FAIL FR-CI-240 — at the machine's width only $(overlapped) of the three pairs of checks overlapped"; exit 1; }
fi

# One at a time is what a project writes where its checks cannot run beside
# each other, which is the one reading that was the default before a count
# written on one machine was found to be wrong on the next.
rm -rf "$MARKS"
./srs-dd/spec setting checks_at_once=1 >/dev/null
rc=0
./srs-dd/spec checks > "$LAB/run.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FAIL FR-CI-240 — at width 1 the set ended on $rc, not 1"; cat "$LAB/run.log"; exit 1; }
grep -qF "at 1 at a time" "$LAB/run.log" \
    || { echo "FAIL FR-CI-240 — the answer did not say it had run the checks one at a time"; cat "$LAB/run.log"; exit 1; }
[ "$(overlapped)" = 0 ] \
    || { echo "FAIL FR-CI-240 — checks overlapped where the project declared one at a time"; exit 1; }

# The width the project declares, written by the operation that writes a
# setting rather than into the file: three checks of a second each, all three
# running at once.
rm -rf "$MARKS"
./srs-dd/spec setting checks_at_once=3 >/dev/null
rc=0
./srs-dd/spec checks > "$LAB/run.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FAIL FR-CI-240 — at width 3 the set ended on $rc, not 1"; cat "$LAB/run.log"; exit 1; }
[ "$(overlapped)" = 3 ] \
    || { echo "FAIL FR-CI-240 — at width 3 only $(overlapped) of the three pairs of checks overlapped"; exit 1; }

# verifies: IF-CI-030
# The marks are the ones the run at width three left, which is the run two
# checks of it were inside at the same moment: a place of one check's own is
# what keeps that from being a collision.
for name in first second third; do
    [ -s "$MARKS/$name.work" ] \
        || { echo "FAIL IF-CI-030 — $name recorded no place to work in"; exit 1; }
    [ "$(cat "$MARKS/$name.work")" != "unset" ] \
        || { echo "FAIL IF-CI-030 — $name was run with SRS_DD_WORK unset"; exit 1; }
    [ "$(cat "$MARKS/$name.dir")" = "yes" ] \
        || { echo "FAIL IF-CI-030 — the place named to $name was not a directory that exists"; exit 1; }
    [ "$(cat "$MARKS/$name.entries")" = "0" ] \
        || { echo "FAIL IF-CI-030 — the place named to $name held $(cat "$MARKS/$name.entries") entries, not none"; exit 1; }
done
PLACES=$(cat "$MARKS/first.work" "$MARKS/second.work" "$MARKS/third.work")
[ "$(echo "$PLACES" | sort -u | wc -l | tr -d ' ')" = 3 ] \
    || { echo "FAIL IF-CI-030 — the three checks were not given three places of their own:"; echo "$PLACES"; exit 1; }
# srs-end: IF-CI-030

# The word written where the project means to say out loud what it would
# have been read as declaring anyway: the operation that writes a setting
# takes it, and the reading resolves it to the same number.
rm -rf "$MARKS"
./srs-dd/spec setting checks_at_once=auto >/dev/null \
    || { echo "FAIL FR-CI-240 — the word was refused where a number is accepted"; exit 1; }
rc=0
./srs-dd/spec checks > "$LAB/run.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FAIL FR-CI-240 — at the machine's width the set ended on $rc, not 1"; cat "$LAB/run.log"; exit 1; }
grep -qF "at $WIDE at a time" "$LAB/run.log" \
    || { echo "FAIL FR-CI-240 — the word did not run the checks at the $WIDE this machine can run at once"; cat "$LAB/run.log"; exit 1; }
for name in first second third; do
    [ -f "$MARKS/$name.end" ] \
        || { echo "FAIL FR-CI-240 — $name did not run at the machine's width"; cat "$LAB/run.log"; exit 1; }
done

# Every refusal, with nothing run.
rm -rf "$MARKS"
refuses() {
    rc=0
    ./srs-dd/spec checks > "$LAB/run.log" 2>&1 || rc=$?
    [ "$rc" = 2 ] || { echo "FAIL FR-CI-240 — $1 gave exit $rc, not 2"; cat "$LAB/run.log"; exit 1; }
    grep -q "^spec checks: " "$LAB/run.log" \
        || { echo "FAIL FR-CI-240 — $1 was refused without the operation naming itself"; cat "$LAB/run.log"; exit 1; }
    grep -qF "$2" "$LAB/run.log" \
        || { echo "FAIL FR-CI-240 — $1 was refused in other words than its own"; cat "$LAB/run.log"; exit 1; }
    [ ! -d "$MARKS" ] || { echo "FAIL FR-CI-240 — $1 ran a check before refusing"; exit 1; }
}
./srs-dd/spec setting checks_at_once=nonsense > "$LAB/setting.log" 2>&1 && {
    echo "FAIL FR-CI-240 — a width that is no number was written rather than refused"; cat "$LAB/setting.log"; exit 1
}
grep -qF "checks_at_once is a count of checks, or 'auto', and 'nonsense' is neither" "$LAB/setting.log" \
    || { echo "FAIL FR-CI-240 — the refusal did not say which word it takes beside a number"; cat "$LAB/setting.log"; exit 1; }
python3 - <<'PY'
import json, pathlib
path = pathlib.Path("specs/srs-config.json")
config = json.loads(path.read_text(encoding="utf-8"))
config["checks_at_once"] = 0
path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
PY
refuses "a width below one" "checks_at_once must be a whole number of one or more, or 'auto'"
# Written by hand rather than by the operation that writes a setting: a
# configuration holding a value no reading accepts is refused by that
# operation too, since it validates the file whole before writing into it.
python3 - <<'PY'
import json, pathlib
path = pathlib.Path("specs/srs-config.json")
config = json.loads(path.read_text(encoding="utf-8"))
config["checks_at_once"] = 2
path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
PY
mv tests/third.sh tests/third.hidden
refuses "a row naming a file that is not there" "tests/third.sh is not a file of this project"
mv tests/third.hidden tests/third.sh
python3 - <<'PY'
import pathlib, re
path = pathlib.Path("specs/50-verification.md")
text = path.read_text(encoding="utf-8")
path.write_text(re.sub(r"(?m)^\| `tests/.*\n", "", text), encoding="utf-8")
PY
refuses "a project whose verification document names no check" "names no file of checks"
# srs-end: FR-CI-240

# A second lab with a registry of its own, for the two cases a registry of
# three files in one directory cannot hold.
cd "$ROOT"
TWO=${SRS_DD_WORK:-/tmp}/srs-checks-two
rm -rf "$TWO"
python3 tools/srs_init.py "$TWO" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$TWO" || exit 9
mkdir -p tests/a
printf '#!/bin/sh\necho "nested ran"\n' > tests/a/b.sh
printf '#!/bin/sh\necho "flat ran"\n' > tests/a-b.sh
printf '#!/bin/sh\necho "plain ran"\n' > tests/plain.sh
printf '#!/bin/sh\necho "quiet ran"\n' > tests/quiet.sh
chmod +x tests/a/b.sh tests/a-b.sh tests/plain.sh tests/quiet.sh
cat >> specs/50-verification.md <<'TABLE'

## What each file of checks covers

| Check | Covers |
|---|---|
| `tests/a/b.sh` | the one standing inside a directory of its own |
| `tests/a-b.sh` | the one whose name holds what a path separates with |
| `tests/plain.sh` | the one beside them |
| `tests/quiet.sh` | the one that fails without a word |
TABLE

# verifies: IF-CI-030
# Two registered paths a flattened name would hand the same place: each
# belongs to one check alone, so both run.
rc=0
./srs-dd/spec checks > "$TWO/run.log" 2>&1 || rc=$?
[ "$rc" = 0 ] || { echo "FAIL IF-CI-030 — a path inside a directory beside one that is not ended on $rc, not 0"; cat "$TWO/run.log"; exit 1; }
grep -qF "4 checks at" "$TWO/run.log" \
    || { echo "FAIL IF-CI-030 — four registered checks were not all run"; cat "$TWO/run.log"; exit 1; }
# srs-end: IF-CI-030

# verifies: FR-CI-240
# A registered file the system will not run at all is a check that failed:
# the run goes past it whatever the failure was, and the answer says both
# which file and why.
chmod 644 tests/a-b.sh
printf '#!/bin/sh\nexit 5\n' > tests/quiet.sh
rc=0
./srs-dd/spec checks > "$TWO/run.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || { echo "FAIL FR-CI-240 — a check the system would not run ended the call on $rc, not 1"; cat "$TWO/run.log"; exit 1; }
grep -qF "tests/a-b.sh failed, ending on 126" "$TWO/run.log" \
    || { echo "FAIL FR-CI-240 — a check that could not be run was not answered for as one that failed"; cat "$TWO/run.log"; exit 1; }
grep -qF "could not be run" "$TWO/run.log" \
    || { echo "FAIL FR-CI-240 — the answer did not say why the check could not be run"; cat "$TWO/run.log"; exit 1; }
grep -qF "4 checks at" "$TWO/run.log" \
    || { echo "FAIL FR-CI-240 — the checks beside the one that would not run were not run"; cat "$TWO/run.log"; exit 1; }
absent "tests/plain.sh" "$TWO/run.log"
# A check that failed and printed nothing says so, rather than standing under
# a colon with nothing beneath it: a reader cannot otherwise tell it from
# output the answer lost.
grep -qF "tests/quiet.sh failed, ending on 5, saying nothing" "$TWO/run.log" \
    || { echo "FAIL FR-CI-240 — a check that failed without a word was not answered for as one"; cat "$TWO/run.log"; exit 1; }
# srs-end: FR-CI-240

# verifies: FR-CI-260
# A check that failed is answered for as one that failed and not also as one
# that said nothing of itself; and the name looked for is the file's, so the
# one standing inside a directory of its own is read by its file and not by
# the path that reaches it.
./srs-dd/spec checks --json > "$TWO/run.json" 2>/dev/null || true
python3 - <<'QUIET' || exit 1
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json, sys
aside = json.load(open(WORK + "/srs-checks-two/run.json")).get("aside", [])
if any("tests/quiet.sh" in line for line in aside):
    sys.exit("FAIL FR-CI-260 - a check that failed was named as one that said nothing: %s" % aside)
if not any("tests/a/b.sh" in line for line in aside):
    sys.exit("FAIL FR-CI-260 - the check inside a directory of its own was not read by its own file: %s" % aside)
QUIET
echo "checks-smoke: a check that failed is not also named as one that said nothing"
# srs-end: FR-CI-260

# verifies: FR-CI-250
# A run leaves the project as it found it. The change belongs to the run and
# not to a check: above a width of one the readings of fourteen checks overlap,
# so naming one of them would name the one whose turn came second.
cd "$ROOT"
THREE=${SRS_DD_WORK:-/tmp}/srs-checks-three
rm -rf "$THREE"
python3 tools/srs_init.py "$THREE" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$THREE" || exit 9
mkdir -p tests
printf 'first\n' > kept.md
writes_nothing() { printf '#!/bin/sh\n%s\necho "tidy ran"\n' "$1" > tests/tidy.sh; chmod +x tests/tidy.sh; }
writes_nothing ':'
cat >> specs/50-verification.md <<'TABLE'

## What each file of checks covers

| Check | Covers |
|---|---|
| `tests/tidy.sh` | the one whose writing is the subject |
TABLE
runs() {
    rc=0
    ./srs-dd/spec checks > "$THREE/run.log" 2>&1 || rc=$?
    [ "$rc" = "$1" ] || { echo "FAIL FR-CI-250 — $2 ended on $rc, not $1"; cat "$THREE/run.log"; exit 1; }
}
runs 0 "a run that left the project alone"
absent "left the project" "$THREE/run.log"

writes_nothing 'echo scratch > notes-of-its-own.md'
runs 1 "a run whose check added a file to the project"
grep -qF "added notes-of-its-own.md" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — the file the run added was not named"; cat "$THREE/run.log"; exit 1; }

rm -f notes-of-its-own.md
writes_nothing 'echo second > kept.md'
runs 1 "a run whose check altered a file of the project"
grep -qF "changed kept.md" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — the file the run changed was not named"; cat "$THREE/run.log"; exit 1; }

printf 'first\n' > kept.md
writes_nothing 'rm -f kept.md'
runs 1 "a run whose check took a file out of the project"
grep -qF "removed kept.md" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — the file the run removed was not named"; cat "$THREE/run.log"; exit 1; }

# What the project counts as its own, and the project outside git that counts
# everything: the declaration is read where there is one, and a tree git cannot
# be asked about is read whole, as it was before anybody asked.
printf 'first\n' > kept.md
printf '/scratch/\n*.noise\n' > .gitignore
writes_nothing 'mkdir -p scratch && echo built > scratch/one.o'
runs 1 "a run whose check wrote where a project outside git excludes nothing"
grep -qF "added scratch/one.o" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — a project outside git had a path left out of the reading"; cat "$THREE/run.log"; exit 1; }
rm -rf scratch

# The one exclusion, and the limit the requirement records: the repository's own
# directory is not read, so a check that stages is out of this reading's reach.
printf 'first\n' > kept.md
git init -q . && git add -A
writes_nothing 'git add -A'
runs 0 "a run whose check moved the git index alone"

# The same check and the same path, in a project that now declares that path is
# not its content: the run passes and the answer names nothing.
writes_nothing 'mkdir -p scratch && echo built > scratch/one.o'
runs 0 "a run whose check wrote under a path the project excludes"
absent "left the project" "$THREE/run.log"
rm -rf scratch

# A file the declaration excludes by pattern and the project holds all the same
# is the project's content: what git answers for a path it holds is that the
# path is not excluded, and a file merely staged is one it holds.
printf 'first\n' > held.noise
git add -f held.noise
writes_nothing 'echo second > held.noise'
runs 1 "a run whose check altered a file held under an excluded pattern"
grep -qF "changed held.noise" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — a file the project holds was left out of the reading"; cat "$THREE/run.log"; exit 1; }
printf 'first\n' > held.noise

# A rule from a file outside the work tree — the one file every repository on
# one machine is read against — is nobody's declaration and leaves nothing out,
# so the answer does not turn on who ran it. Here and not beside the project
# standing inside another repository: there the prefix rejects such a source
# already, and the case would pass with the rule taken out.
printf 'machine.junk\n' > "$THREE/.git/excludes-of-this-machine"
git config core.excludesFile "$THREE/.git/excludes-of-this-machine"
writes_nothing 'echo built > machine.junk'
runs 1 "a run whose check wrote where a file outside the work tree excludes"
grep -qF "added machine.junk" "$THREE/run.log" \
    || { echo "FAIL FR-CI-250 — a rule from outside the work tree was read as the project's declaration"; cat "$THREE/run.log"; exit 1; }
rm -f machine.junk
git config --unset core.excludesFile

# A path whose name no encoding carries is handed over altered, so it comes
# back unnamed and is read as the project's own, and the paths beside it are
# answered for as they would have been: the question does not end the call
# that was reading the project.
python3 - <<'GUARD' || { echo "FAIL FR-CI-250 — a name no encoding carries was not read as the project's, or took the answer with it"; exit 1; }
import sys

sys.path.insert(0, "srs-dd/tools")
from pathlib import Path

from srs_cli.ops.base.repository import Repository

left = Repository(Path(".")).ignores(["scratch/one.o", "a-name-\udcff"])
sys.exit(0 if left == {"scratch/one.o"} else f"the reading answered {left}")
GUARD
echo "checks-smoke: a path whose name no encoding carries is read as the project's own"
# srs-end: FR-CI-250

# verifies: FR-CI-260
# A check that ends on nothing to report without saying what it established is
# named beside the answer and fails nothing: what the rule is for holds for any
# project, and what it compares is a way of writing a check.
writes_nothing ':'
runs 0 "a run whose check closed with a line of its own"
absent "without saying what they established" "$THREE/run.log"
printf '#!/bin/sh\necho "all good"\n' > tests/tidy.sh
chmod +x tests/tidy.sh
runs 0 "a run whose check said nothing of what it established"
grep -qF "without saying what they established" "$THREE/run.log" \
    || { echo "FAIL FR-CI-260 — the run did not say a check had passed without saying so"; cat "$THREE/run.log"; exit 1; }
grep -qF "tests/tidy.sh" "$THREE/run.log" \
    || { echo "FAIL FR-CI-260 — the check that said nothing of itself was not named"; cat "$THREE/run.log"; exit 1; }
# A check that drives a tool writing to the error stream and then closes with
# its own line on the output stream has said what it established: the streams
# are read as they were written, and reading one after the other would put the
# tool's last word after the check's.
printf '#!/bin/sh\necho "a tool of its own spoke first" >&2\necho "tidy ran"\n' > tests/tidy.sh
chmod +x tests/tidy.sh
runs 0 "a run whose check closed after a tool had written to the error stream"
absent "without saying what they established" "$THREE/run.log"
# srs-end: FR-CI-260

# verifies: FR-CI-250
# A project standing inside a repository it does not own. The rules of that
# repository are not the project's declaration: a file of the project's own is
# read however the tree around it was told to ignore files of that name, and a
# rule the project wrote in its own directory is honoured all the same.
cd "$ROOT"
FOUR=${SRS_DD_WORK:-/tmp}/srs-checks-four
rm -rf "$FOUR"
mkdir -p "$FOUR"
( cd "$FOUR" && git init -q . && printf '*.md\n' > .gitignore \
  && git -c user.email=ci@example.com -c user.name=CI commit -q --allow-empty -m base )
python3 tools/srs_init.py "$FOUR/inner" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$FOUR/inner" || exit 9
mkdir -p tests
printf '/own-build/\n' > .gitignore
printf 'first\n' > notes.md
cat >> specs/50-verification.md <<'TABLE'

## What each file of checks covers

| Check | Covers |
|---|---|
| `tests/tidy.sh` | the one whose writing is the subject |
TABLE
four() {
    printf '#!/bin/sh\n%s\necho "tidy ran"\n' "$1" > tests/tidy.sh
    chmod +x tests/tidy.sh
    rc=0
    ./srs-dd/spec checks > "$FOUR/run.log" 2>&1 || rc=$?
    [ "$rc" = "$2" ] || { echo "FAIL FR-CI-250 — $3 ended on $rc, not $2"; cat "$FOUR/run.log"; exit 1; }
}
four 'echo second > notes.md' 1 "a check that wrote into a file of the project the tree around it ignores"
grep -qF "changed notes.md" "$FOUR/run.log" \
    || { echo "FAIL FR-CI-250 — a rule of the repository around the project left the project's own file out"; cat "$FOUR/run.log"; exit 1; }
printf 'first\n' > notes.md

four 'mkdir -p own-build && echo built > own-build/x.o' 0 "a check that wrote where the project's own rule excludes"
absent "left the project" "$FOUR/run.log"
rm -rf own-build

echo "checks-smoke: only a rule the project itself declares leaves a path out of the reading"
# srs-end: FR-CI-250

# --- verifies: FR-CI-280
# A check handed a stream somebody still holds open is a check that waits,
# and a run with one in it stops without failing rather than failing: the
# fixture gives the run itself such a stream and asks what the check it
# started was handed. Made here rather than inherited, because under a runner
# that already closes it this would pass on the stream it was given.
cd "$ROOT"
FIVE=${SRS_DD_WORK:-/tmp}/srs-checks-five
rm -rf "$FIVE"
python3 tools/srs_init.py "$FIVE" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
mkdir -p "$FIVE/tests"
cat > "$FIVE/tests/reads.sh" <<'CHECK'
#!/bin/sh
# What this check was handed is the subject: `cat` over a stream nobody has
# brought to its end never comes back.
cat > "$SRS_DD_WORK/seen"
echo "reads ran"
CHECK
chmod +x "$FIVE/tests/reads.sh"
( cd "$FIVE" && ./srs-dd/spec suite tests/reads.sh --covers "the one that reads its own standard input" >/dev/null )

python3 - "$FIVE" <<'HELD'
import os
import subprocess
import sys

lab = sys.argv[1]
read, write = os.pipe()
try:
    done = subprocess.run(
        [os.path.join(lab, "srs-dd", "spec"), "checks"],
        cwd=lab,
        stdin=read,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
except subprocess.TimeoutExpired:
    print("FAIL FR-CI-280 — the run still waited after 30s: its check was handed the run's own stream")
    raise SystemExit(1) from None
finally:
    os.close(read)
    os.close(write)
if done.returncode != 0:
    print("FAIL FR-CI-280 — a check handed a stream at its end did not come back clean")
    print(done.stdout + done.stderr)
    raise SystemExit(1)
HELD

# The other runner is a script rather than an operation, and what it hands a
# suite is read off the line that starts one: a run of this project's whole
# set from inside one of its own checks is not something a check can do.
grep -q '"$suite" </dev/null' tools/ci_selftest.sh \
    || { echo "FAIL FR-CI-280 — the local runner starts a suite on the stream it was handed itself"; exit 1; }
# srs-end: FR-CI-280

cd "$ROOT"
rm -rf "$LAB" "$TWO" "$THREE" "$FOUR" "$FIVE"
echo "checks-smoke: every registered check runs at the declared width, past the first failure, three calls are refused, and a run that changed the project says so"
