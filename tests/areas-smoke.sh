#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Declaring an area: the operation writes the declaration into the project's
# configuration under the area's name, answers with that name, and refuses a
# name no area may carry without touching the file.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-areas
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9

# verifies: FR-SPEC-150
SAID="The screens a person works the system through"
./srs-dd/spec areas --add UI --description "$SAID" > $WORK/areas.log
grep -qF "UI declared" $WORK/areas.log \
    || { echo "FAIL FR-SPEC-150 — the answer does not name the area declared"; cat $WORK/areas.log; exit 1; }
# The answer names the record and not the file it was written into, as every
# other write of this specification answers.
if grep -q "srs-config" $WORK/areas.log; then
    echo "FAIL FR-SPEC-150 — the answer hands out the file the declaration was written into"
    cat $WORK/areas.log; exit 1
fi
python3 - <<'PY'
import json
import sys

cfg = json.load(open("specs/srs-config.json", encoding="utf-8"))
areas = cfg["areas"]
if list(areas) != ["CORE", "UI"]:
    sys.exit("FAIL FR-SPEC-150 - the declarations are %s" % list(areas))
if areas["UI"].get("description") != "The screens a person works the system through":
    sys.exit("FAIL FR-SPEC-150 - the sentence was not written under the name: %r" % areas["UI"])
if areas["CORE"] != {}:
    sys.exit("FAIL FR-SPEC-150 - the area already declared was rewritten: %r" % areas["CORE"])
# Every other key of a file the project also keeps its lexicon and its roots in.
for key in ("code_roots", "test_roots", "code_extensions", "modal_verbs",
            "negation_words", "rationale_markers", "framework_url"):
    if key not in cfg:
        sys.exit("FAIL FR-SPEC-150 - the write dropped %s" % key)
PY
# Declared is declared: the checker reads the new area, and the reading that
# prints what the specification is divided into names it with nothing in it.
./srs-dd/spec check > $WORK/areas-check.log 2>&1 \
    || { echo "FAIL FR-SPEC-150 — the specification does not pass after the declaration"; cat $WORK/areas-check.log; exit 1; }
./srs-dd/spec areas > $WORK/areas-read.log
grep -qF "UI 0" $WORK/areas-read.log \
    || { echo "FAIL FR-SPEC-150 — the reading does not name the area just declared"; cat $WORK/areas-read.log; exit 1; }
# srs-end: FR-SPEC-150
# verifies: FR-SPEC-160
# Three names no area may carry, each refused with what was wrong and the file
# left exactly as it was: a declaration that lands and is reported afterwards
# is worse than a requirement that does, because every identifier written
# under that area rests on it.
cp specs/srs-config.json $WORK/areas-before.json
refused() {
    local name=$1 says=$2 rc=0
    shift 2
    ./srs-dd/spec areas "$@" > $WORK/areas-refused.log 2>&1 || rc=$?
    if [ "$rc" = 0 ]; then
        echo "FAIL FR-SPEC-160 — $name was declared"; cat $WORK/areas-refused.log; exit 1
    fi
    grep -qF "$says" $WORK/areas-refused.log \
        || { echo "FAIL FR-SPEC-160 — the refusal of $name does not say what was wrong"; cat $WORK/areas-refused.log; exit 1; }
    cmp -s $WORK/areas-before.json specs/srs-config.json \
        || { echo "FAIL FR-SPEC-160 — the refused declaration of $name changed the file"; diff $WORK/areas-before.json specs/srs-config.json; exit 1; }
}
refused "a name outside the grammar" "must be uppercase letters and digits" \
        --add core --description "whatever it holds"
refused "a name ending in an underscore" "must be uppercase letters and digits" \
        --add UI_ --description "whatever it holds"
refused "a name the reading would lose" "named like a directory the checker skips" \
        --add ADR --description "whatever it holds"
refused "an area the project already declares" "already declares" \
        --add UI --description "something else entirely"
refused "a declaration carrying no sentence" "needs --description" --add OPS
refused "a sentence that is only spaces" "must be a non-empty string" \
        --add OPS --description "   "
refused "a sentence with no area to put it under" "goes with --add" \
        --description "an area nobody named"
# srs-end: FR-SPEC-160

# verifies: FR-SPEC-150
# A project the installer never ran in: the first declaration opens the file
# the project keeps its settings in, so a hand-copied install is configured
# through the operations rather than by writing that file.
mkdir -p bare/specs
cp -R srs-dd bare/
( cd bare || exit 9
  ./srs-dd/spec areas --add CORE --description "The core of this project" > $WORK/areas.bare 2>&1 \
    || { echo "FAIL FR-SPEC-150 - nothing was declared where the project had no configuration"; exit 1; }
  python3 - <<'ONE'
import json
import sys
held = json.load(open("specs/srs-config.json", encoding="utf-8"))
if held != {"areas": {"CORE": {"description": "The core of this project"}}}:
    print("FAIL FR-SPEC-150 - the configuration a first declaration opened holds %r" % held)
    sys.exit(1)
ONE
) || exit 1
rm -rf bare
# srs-end: FR-SPEC-150

cd "$FRAMEWORK" 2>/dev/null || cd - >/dev/null
rm -rf "$LAB"
echo "areas-smoke: an area is declared by the operation, and a name no area may carry is refused"
