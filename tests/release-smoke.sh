#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# tools/srs_release.py, exercised in a throwaway clone of this repository:
# it edits files that are committed here, and a test that did that to the
# working copy would be a test nobody dares run twice.
#
# verifies: FR-CI-070, INV-SPEC-030, CON-SPEC-030
set -eo pipefail

# srs-end: FR-CI-070, INV-SPEC-030, CON-SPEC-030
# implements: FR-CI-090
# A hook runs with GIT_INDEX_FILE and GIT_DIR pointing at the commit being
# prepared, and everything this suite starts inherits them — so a `git add`
# meant for the throwaway target below would write that target's paths into
# the commit in progress (FR-CI-090). Cleared here, once, before anything.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

FRAMEWORK=$(pwd)

# The shared assertions (FR-CI-080). Sourced from tools/ because a
# file under tests/ would be run as a suite by the self-test.
. tools/test_lib.sh
rm -rf $WORK/srs-rel
git clone --quiet . $WORK/srs-rel
cd $WORK/srs-rel
git config user.email ci@example.com
git config user.name CI

# A clone carries what is committed; what is under test is the working
# tree. Bring it in and commit it, so the command under test is the current
# one and the tree it starts from is a known state.
# The whole working tree, not a chosen few files. A working-tree checker
# judging a committed specification is a pair that never existed, and the
# specification names more than tools and specs: a requirement whose `code`
# field points at a skill fails here the moment that skill is newer than
# HEAD. Copying everything is the only rule that does not need revisiting
# each time the specification learns to reference something else.
( cd "$FRAMEWORK" && tar --exclude ./.git --exclude ./.srs-site \
                       --exclude ./public -cf - . ) | tar -xf -

# The overlay adds and overwrites; it cannot remove. A file the working tree
# has deleted or renamed survives from the clone and is then judged beside
# its replacement — two files claiming the same identifiers, and a failure
# that says nothing about what is under test. So take out whatever this
# clone carries that the working tree no longer has.
git ls-files -z | while IFS= read -r -d "" f; do
    [ -e "$FRAMEWORK/$f" ] || rm -f "$f"
done
# Regenerate the matrix: the copies are new to this clone, and the command
# refuses on a matrix that is not fresh. The output is kept — a suite that
# discards it reports a dead hook and no reason, which is exactly what the
# commands were taught not to do.
srs-dd/spec check > $WORK/rel-precheck.log 2>&1 || {
    echo "the clone does not pass its own checker:"; cat $WORK/rel-precheck.log
    exit 1
}
git add -A
# Only when there is something to commit: in CI the working tree is the
# committed state, so the copies above change nothing and `git commit`
# would fail on an empty one.
git diff --cached --quiet || git commit -qm "the working tree's tooling"

before=$(git rev-parse HEAD)

# No section in the changelog: refused, and nothing touched.
rc=0; python3 tools/srs_release.py 9.9.9 > $WORK/rel-nosec.log 2>&1 || rc=$?
test "$rc" -eq 2
grep -q "no \`## \[9.9.9\]\` section" $WORK/rel-nosec.log
test "$(git rev-parse HEAD)" = "$before"
test -z "$(git status --porcelain)"


# Write the notes a person owes, the way a release actually starts.
python3 - <<'PY'
text = open('CHANGELOG.md', encoding='utf-8').read()
section = """## [9.9.9]

### Added

- A section written by hand, as the release command requires.

### Upgrade notes

- Nothing to do.

"""
# The first `## [` in the file sits inside the format-contract comment;
# only a heading at the start of a line is one.
import re
anchor = re.search(r'^## \[', text, re.M).start()
open('CHANGELOG.md', 'w', encoding='utf-8').write(
    text[:anchor] + section + text[anchor:])
PY

git add -A
git commit -qm "release notes for 9.9.9"
clean=$(git rev-parse HEAD)

# --dry-run says what it would do and writes nothing at all — the matrix
# included, which a fresh one would hide, so it is made stale first.
# srs-end: FR-CI-090
# verifies: FR-CI-140
printf 'stale\n' >> specs/90-traceability.md
cp specs/90-traceability.md $WORK/rel-matrix.before
python3 tools/srs_release.py 9.9.9 --dry-run --date 2026-01-02 > $WORK/rel-dry.log
grep -q "Dry run: nothing was written" $WORK/rel-dry.log
cmp -s specs/90-traceability.md $WORK/rel-matrix.before \
    || { echo "FAIL FR-CI-140 — a release dry run rewrote the matrix"; exit 1; }
git checkout -- specs/90-traceability.md
test "$(git rev-parse HEAD)" = "$clean"
test -z "$(git status --porcelain)"

# The real run edits files and leaves the history alone: no commit, no tag,
# and it says what to commit (CON-SPEC-030).
python3 tools/srs_release.py 9.9.9 --date 2026-01-02 > $WORK/rel-run.log
test "$(git rev-parse HEAD)" = "$clean"
test -z "$(git tag -l 'v9.9.9')"
grep -q '__version__ = "9.9.9"' srs-dd/tools/srs_cli/read/parse.py
grep -q '## \[9.9.9\] — 2026-01-02' CHANGELOG.md
grep -q "Commit CHANGELOG.md, srs-dd/tools/srs_cli/read/parse.py" $WORK/rel-run.log

# One home and two re-exports: a bump that reaches the file but not
# the tools reading it announces the old version to everybody who
# runs them, which is the bug this arrangement replaced (ADR-0021).
srs-dd/spec check --no-write > $WORK/rel-ver-spec.log 2>&1
grep -q "(srs_check 9.9.9)" $WORK/rel-ver-spec.log
./srs-dd/spec grounds --no-write > $WORK/rel-ver-gnd.log 2>&1
grep -q "(srs_grounds 9.9.9)" $WORK/rel-ver-gnd.log

# A release is not a baseline: it freezes nothing and leaves the log and
# the `spec/v*` namespace alone (INV-SPEC-030).
test -z "$(git tag -l 'spec/v9.9.9')"
git diff --quiet -- specs/92-baselines.md

# Committed with an ordinary client, it is a release like any other.
git add -A
git commit -qm "SRS-DD 9.9.9"
srs-dd/spec check --strict --no-write >/dev/null

# Preparing the same release twice is refused, and the dated section is
# what says so — no git client had to be asked.
rc=0; python3 tools/srs_release.py 9.9.9 > $WORK/rel-twice.log 2>&1 || rc=$?
test "$rc" -eq 2
grep -q "already dated" $WORK/rel-twice.log
test -z "$(git status --porcelain)"

# A failing checker stops it before anything is written.
printf '### FR-BOGUS-999 — no metadata block\n' >> specs/10-fr-chk.md
python3 - <<'PY2'
text = open('CHANGELOG.md', encoding='utf-8').read()
import re
anchor = re.search(r'^## \[', text, re.M).start()
open('CHANGELOG.md', 'w', encoding='utf-8').write(
    text[:anchor] + '## [9.9.10]\n\n### Added\n\n- Another one.\n\n'
    + text[anchor:])
PY2
rc=0; python3 tools/srs_release.py 9.9.10 > $WORK/rel-bad.log 2>&1 || rc=$?
test "$rc" -eq 2
grep -q "checker does not pass" $WORK/rel-bad.log
absent '## \[9.9.10\] —' CHANGELOG.md
grep -q '__version__ = "9.9.9"' srs-dd/tools/srs_cli/read/parse.py

# And a warning stops it too, which is where this parts company with the
# baseline command: that one refuses on an error and freezes a specification
# carrying warnings (FR-SPEC-010). Both statements read the same for months
# while the two commands did not, so this is the fixture that holds them
# apart — the checker passes, the release does not.
git checkout -- specs/10-fr-chk.md
cat >> specs/10-fr-chk.md <<'REQ'

### FR-CHK-991 — A draft that already has code

```yaml
status: draft
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: []
created: 2026-01-05
```

The checker **shall** be pointed at by a requirement nobody has approved.
REQ
srs-dd/spec check --no-write > $WORK/rel-warn-check.log 2>&1
grep -q "is draft but the code field is not empty" $WORK/rel-warn-check.log
grep -q "No errors" $WORK/rel-warn-check.log
rc=0; python3 tools/srs_release.py 9.9.10 > $WORK/rel-warn.log 2>&1 || rc=$?
test "$rc" -eq 2
grep -q "checker does not pass" $WORK/rel-warn.log
absent '## \[9.9.10\] —' CHANGELOG.md
grep -q '__version__ = "9.9.9"' srs-dd/tools/srs_cli/read/parse.py
git checkout -- specs/10-fr-chk.md specs/90-traceability.md

# srs-end: FR-CI-140
# verifies: CON-SPEC-030
# The statement binds every command this repository ships, not only the two
# that prepare a release and a baseline, and until now only those two were
# proved: a `git commit` added to srs_view.py passed the whole gate. The
# engine's package is read too, for the reason stated where it is globbed.
#
# Scanned against $FRAMEWORK rather than this clone, so the answer is about
# the working tree under test whatever the suite has done to the clone by
# now. Parsed rather than grepped: srs_release.py carries the words
# "git checkout -- " inside a message, and a regular expression would call
# that a commit.
#
# Exactly the three verbs the statement names — commit, tag, push — and no
# more. `git add` and `git reset` write no history, and a test refusing them
# would be asserting something CON-SPEC-030 does not say.
#
# What it cannot see: a subcommand assembled a piece at a time
# (`cmd.append("commit")`). The upgrade builds its argv that way but
# names `clone` in the literal, so it stays visible; chasing the general
# case is dataflow analysis, and it does not pay for itself against the
# threat the statement describes — somebody adding a commit to a command
# that has just written something.
python3 - "$FRAMEWORK" <<'PY2'
import ast
import glob
import os
import sys

DENY = {"commit", "tag", "push"}


def argv(node):
    """One git argv as a list, holes and all.

    A non-literal element becomes None rather than vanishing: the token
    after -C is a directory and has to be skipped by position, and where
    that directory is a variable a list of only the literals would hand
    back the verb in its place.
    """
    def one(element):
        if isinstance(element, ast.Constant) and isinstance(element.value, str):
            return element.value
        return None

    if isinstance(node, (ast.List, ast.Tuple)):
        return [one(e) for e in node.elts]
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "git"):
        out = []
        for arg in node.args:
            inner = argv(arg)
            out.extend(inner if inner else [one(arg)])
        return out
    return []


found = []
ENGINE = os.path.join(sys.argv[1], "srs-dd", "tools", "srs_cli")
# The engine's package and its operations as well as the tools: a command's
# code moves into a plugin as the migration reaches it, and `NFR-SPEC-010`
# and this constraint name the tools rather than the modules of the engine,
# so a scan reading only the fields would stop covering a command the day it
# moved. Wider than the field is the safe direction.
for path in sorted(glob.glob(os.path.join(sys.argv[1], "tools", "*.py"))
                   + glob.glob(os.path.join(sys.argv[1], "srs-dd", "tools", "*.py"))
                   + glob.glob(os.path.join(ENGINE, "*.py"))
                   + glob.glob(os.path.join(ENGINE, "ops", "*.py"))):
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read(), path)
    for node in ast.walk(tree):
        toks = argv(node)
        if not any(toks):
            continue
        skip = toks.index("-C") + 1 if "-C" in toks else -1
        rest = [t for i, t in enumerate(toks)
                if t and i != skip and t != "git" and not t.startswith("-")]
        if not rest or rest[0] not in DENY:
            continue
        # `tag -l` lists; the checker and the viewer both read that way.
        if rest[0] == "tag" and "-l" in toks:
            continue
        found.append("%s:%d — git %s" % (os.path.basename(path),
                                         node.lineno, rest[0]))

assert not found, ("a command writes git history, which CON-SPEC-030 "
                   "forbids: %s" % found)
PY2
echo "release-smoke: the release command runs in a throwaway clone, and no command of this repository writes git history"
# srs-end: CON-SPEC-030
