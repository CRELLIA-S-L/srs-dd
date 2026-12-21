#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# A file of the specification that cannot be opened: every operation that
# writes one answers a refusal naming that file and the reason, in its own
# name, with the file left exactly as it was and nothing new opened. Five
# writes, one per kind of file an operation opens: a field of a record, the
# configuration, the verification document, the constitution and a
# requirements file, that last one also in a directory not open to it.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-unwritable
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# The area and the table the later cases need, declared while the files they
# live in can still be written.
./srs-dd/spec areas --add UI --description "The screens a person works the system through" >/dev/null
mkdir -p tests
printf '#!/usr/bin/env bash\necho one\n' > tests/one.sh
cat >> specs/50-verification.md <<'MD'

## The suites

| Suite | Covers |
|---|---|
| `tests/one.sh` | What the first file asserted when the table was written |
MD

# verifies: INV-SPEC-220
# Each case takes away the right to write one file, runs the operation that
# writes it, and reads three things: the exit code, the refusal, and the file.
refused() {
    local name=$1 file=$2 says=$3 rc=0
    shift 3
    chmod 444 "$file"
    # Removed first: `cp` gives the copy the source's own mode, and a copy
    # made at 444 is one the next case cannot overwrite.
    rm -f $WORK/unwritable-before
    cp "$file" $WORK/unwritable-before
    ./srs-dd/spec "$@" > $WORK/unwritable.log 2>&1 || rc=$?
    chmod 644 "$file"
    if [ "$rc" = 0 ]; then
        echo "FAIL INV-SPEC-220 — $name wrote a file it cannot write"; cat $WORK/unwritable.log; exit 1
    fi
    grep -qF "cannot be opened" $WORK/unwritable.log \
        || { echo "FAIL INV-SPEC-220 — the refusal of $name does not say the file cannot be opened"; cat $WORK/unwritable.log; exit 1; }
    grep -qF "$(basename "$file")" $WORK/unwritable.log \
        || { echo "FAIL INV-SPEC-220 — the refusal of $name does not name the file"; cat $WORK/unwritable.log; exit 1; }
    # In the operation's own name, so the two places that compose this prefix
    # cannot drift: the refusals an operation makes itself, and this one.
    grep -qF "$says" $WORK/unwritable.log \
        || { echo "FAIL INV-SPEC-220 — the refusal of $name does not name itself $says"; cat $WORK/unwritable.log; exit 1; }
    if grep -qiE "Traceback|^  File \"" $WORK/unwritable.log; then
        echo "FAIL INV-SPEC-220 — $name failed with the file system's own error"; cat $WORK/unwritable.log; exit 1
    fi
    cmp -s $WORK/unwritable-before "$file" \
        || { echo "FAIL INV-SPEC-220 — the refused $name changed the file"; exit 1; }
}
refused "writing a field" specs/10-fr-core.md "spec set:" \
        set FR-CORE-010 status=implemented
refused "declaring an area" specs/srs-config.json "spec areas:" \
        areas --add OPS --description "whatever it holds"
refused "recording what a check covers" specs/50-verification.md "spec suite:" \
        suite tests/one.sh --covers "a sentence with nowhere to go"
# The constitution a project keeps: the one file an operation both raises a
# version in and appends to, so a refusal here is what keeps a file that was
# read from being half written.
cat > specs/constitution.md <<'MD'
# Constitution

- **Version:** 1.0.0
- **Ratified:** 2026-01-01 — adopted (v1.0.0)

## ART-010 — The only one

What it obliges.
MD
printf 'An article\n\nWhat it obliges.\n' > $WORK/unwritable-article.md
refused "writing an article" specs/constitution.md "spec article:" \
        article --reason "why it was added" < $WORK/unwritable-article.md
printf 'A requirement\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-11-16\n```\n\nThe system **shall** do it.\n' > $WORK/unwritable-block.md
refused "writing a requirement" specs/10-fr-core.md "spec new:" \
        new --area CORE --type FR < $WORK/unwritable-block.md

# A file the project does not keep yet, in a directory that is not open to it:
# the refusal arrives before anything is created, which is what keeps the
# promise for the one operation that writes in more than one step.
chmod 555 specs
rc=0
./srs-dd/spec new --area UI --type FR < $WORK/unwritable-block.md > $WORK/unwritable.log 2>&1 || rc=$?
chmod 755 specs
if [ "$rc" = 0 ]; then
    echo "FAIL INV-SPEC-220 — a file was opened in a directory that is not open to it"; cat $WORK/unwritable.log; exit 1
fi
grep -qF "cannot be opened" $WORK/unwritable.log \
    || { echo "FAIL INV-SPEC-220 — the refusal does not say the file cannot be opened"; cat $WORK/unwritable.log; exit 1; }
if [ -f specs/10-fr-ui.md ]; then
    echo "FAIL INV-SPEC-220 — the refused write left a file behind"; exit 1
fi
# srs-end: INV-SPEC-220

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "unwritable: a file of the specification that cannot be opened is a refusal naming it, with nothing written"
