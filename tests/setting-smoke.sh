#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Writing a setting: a list, a count, a line of text and the price of one rule
# each land in the configuration and come back out of the reading that prints
# the settings, every other key stays as the file held it, a word of the
# lexicon is written in the project's own language, and a value of no words
# takes out only the keys whose absence the format reads as a state — saying
# so, rather than leaving a default standing in silence.
# Nine refusals leave the file byte for byte: a call that is no pair, the
# areas, which an operation of their own declares, a key the format does not
# define, the rules without a rule named, a name after the dot on a key that
# takes none, a rule nobody has, a price that is no price, a count that is no
# count, and a lexicon list emptied.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-setting
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null
cd "$LAB" || exit 9
CONFIG=specs/srs-config.json

writes() {
    if ! ./srs-dd/spec setting "$1" > $WORK/setting.log 2>&1; then
        echo "FAIL FR-SPEC-270 — $1 was refused"; cat $WORK/setting.log; exit 1
    fi
}
# Each refusal says which of them it is: a run that refused eight calls for
# one reason passes every assertion that only counts them.
refuses() {
    if ./srs-dd/spec setting "$1" > $WORK/setting.log 2>&1; then
        echo "FAIL FR-SPEC-280 — $1 was written rather than refused"; cat $WORK/setting.log; exit 1
    fi
    grep -qF "spec setting: $2" $WORK/setting.log \
        || { echo "FAIL FR-SPEC-280 — $1 was refused in other words than its own"; cat $WORK/setting.log; exit 1; }
}

# verifies: FR-SPEC-270
# A list, a price, a count and a line of text, each read back out of the one
# reading that prints what a project declares.
writes "code_roots=src,lib"
grep -qF "code_roots set" $WORK/setting.log \
    || { echo "FAIL FR-SPEC-270 — the answer does not name the setting"; cat $WORK/setting.log; exit 1; }
# The setting the caller named, not the file a project keeps its settings in.
absent "srs-config" $WORK/setting.log
writes "rules.annotation-unended=off"
writes "line_width=90"
writes "repo_url=https://example.invalid/acme/app/-/blob/main"
# A word of the lexicon, in the project's own language: the configuration is
# where a project in any language says what opens a paragraph of its records.
writes "decision_markers=Нужно решение,Требуется решение"
./srs-dd/spec vocabulary > $WORK/setting.read 2>&1
for said in "src lib" "annotation-unended=off" "90" "https://example.invalid/acme/app/-/blob/main" "Нужно решение"; do
    grep -qF "$said" $WORK/setting.read \
        || { echo "FAIL FR-SPEC-270 — the reading does not carry what was written: $said"; cat $WORK/setting.read; exit 1; }
done
# Every other key as the file held it: the roots of the tests, the extensions
# and the address the upgrade goes back to were never named by a call.
python3 - <<'PY'
import json
import sys
held = json.load(open("specs/srs-config.json", encoding="utf-8"))
wanted = {"test_roots": ["tests"], "negation_words": ["not"], "rationale_markers": ["Rationale"]}
for key, value in wanted.items():
    if held.get(key) != value:
        print("FAIL FR-SPEC-270 — %s came out of the write as %r" % (key, held.get(key)))
        sys.exit(1)
if not held.get("framework_url") or "CORE" not in held.get("areas", {}):
    print("FAIL FR-SPEC-270 — a key no call named is gone: %s" % sorted(held))
    sys.exit(1)
PY

# A value of no words, where the format reads the key's absence as a state of
# its own: the key goes and the answer says so.
writes "line_width="
grep -qF "line_width taken out" $WORK/setting.log \
    || { echo "FAIL FR-SPEC-270 — taking a count out did not say so"; cat $WORK/setting.log; exit 1; }
absent '"line_width"' "$CONFIG"
writes "rules.annotation-unended="
grep -qF "rules.annotation-unended taken out" $WORK/setting.log \
    || { echo "FAIL FR-SPEC-270 — taking a price out did not say so"; cat $WORK/setting.log; exit 1; }
absent "annotation-unended" "$CONFIG"
# And where it does not: an empty list is written as an empty list, so no
# default stands in the name of what the caller asked for.
writes "negation_words="
python3 - <<'PY'
import json
import sys
held = json.load(open("specs/srs-config.json", encoding="utf-8"))
if held.get("negation_words") != []:
    print("FAIL FR-SPEC-270 — an emptied list came out as %r" % held.get("negation_words"))
    sys.exit(1)
PY

# srs-end: FR-SPEC-270

# verifies: FR-SPEC-280
BEFORE=$(cksum < "$CONFIG")
refuses "code_roots" "'code_roots' is no setting and value"
refuses "areas=X" "the areas are declared by srs-dd/spec areas --add"
refuses "lexicon=ru" "'lexicon' is no setting of this format"
refuses "rules=off" "what a rule costs is written under the rule's name"
refuses "code_roots.src=yes" "only rules takes a name after the dot"
refuses "rules.nosuchrule=off" "rules names an unknown rule 'nosuchrule'"
refuses "rules.annotation-unended=maybe" "rules['annotation-unended'] must be one of"
refuses "line_width=wide" "line_width is a count of columns, and 'wide' is not one"
refuses "modal_verbs=" "modal_verbs must not be empty"
AFTER=$(cksum < "$CONFIG")
[ "$BEFORE" = "$AFTER" ] \
    || { echo "FAIL FR-SPEC-280 — a refused call wrote into the configuration"; exit 1; }
# srs-end: FR-SPEC-280

# A project the installer never ran in: the file is opened by the first write,
# which is what lets the manual install be instructed as an operation rather
# than as a file to write by hand.
mkdir -p bare/specs
cp -R srs-dd bare/
( cd bare || exit 9
  ./srs-dd/spec setting code_roots=src,lib > $WORK/setting.bare 2>&1 \
    || { echo "FAIL FR-SPEC-270 - nothing was written where the project had no configuration"; exit 1; }
  python3 - <<'ONE'
import json
import sys
held = json.load(open("specs/srs-config.json", encoding="utf-8"))
if held != {"code_roots": ["src", "lib"]}:
    print("FAIL FR-SPEC-270 - the configuration a first write opened holds %r" % held)
    sys.exit(1)
ONE
) || exit 1
rm -rf bare

# The configuration the writes left is one every reading works with, in the
# mode the gate of a target runs.
./srs-dd/spec check --strict > $WORK/setting.check 2>&1 \
    || { echo "FAIL FR-SPEC-270 — the checker refuses the configuration the writes left"; cat $WORK/setting.check; exit 1; }

cd - >/dev/null
rm -rf "$LAB"
echo "setting-smoke: a setting is written by name, the rest of the file stands, and nine calls are refused"
