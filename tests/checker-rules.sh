#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Every rule the checker enforces, one fixture each.
#
# The other suites prove that the checker accepts a valid specification and
# that the tools behave. None of them proved that a broken specification is
# *rejected*: a duplicate identifier, a dangling link, a cycle, a second
# modal verb could each have been deleted from the checker and the pipeline
# would have stayed green. SRS-DD-ART-050 does not allow a `verification: T`
# requirement to sit with an empty `tests` field, and ten FR-CHK-* did.
#
# Each fixture writes one broken specification into a throwaway project and
# asserts the exit code and the message. The message matters as much as the
# code: a rule that fires with the wrong explanation sends the reader
# looking in the wrong place.
set -eo pipefail

# implements: FR-CI-090
# A hook runs with GIT_INDEX_FILE and GIT_DIR pointing at the commit being
# prepared, and everything this suite starts inherits them — the fixture
# below makes a git target of its own, so without this the `git init` in it
# would land in this repository instead.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-rules
rm -rf "$LAB"
mkdir -p "$LAB/srs-dd/tools" "$LAB/specs" "$LAB/src" "$LAB/t"
engine_into "$LAB/srs-dd/tools"
command_into "$LAB/srs-dd"

cat > "$LAB/specs/srs-config.json" <<'JSON'
{
  "areas": {"CORE": {"description": "what the system does for its user"}},
  "code_roots": ["src"],
  "test_roots": ["t"],
  "code_extensions": [".py"]
}
JSON

# The specification under test. Everything after the heading is whatever the
# fixture pipes in, so a fixture reads as the one thing it breaks.
spec() {
    { printf '# Functional requirements — core\n\n'; cat; } \
        > "$LAB/specs/10-fr-core.md"
}

# A requirement block: id, title, metadata lines, statement.
block() {
    local id=$1 title=$2 meta=$3 statement=$4
    printf '### %s — %s\n\n```yaml\n%s\n```\n\n%s\n\n' \
        "$id" "$title" "$meta" "$statement"
}

META='status: deferred
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []'

passes=0

# rule <name> <expected exit> <message fragment> [flags…]
rule() {
    local name=$1 want=$2 msg=$3; shift 3
    local rc=0
    ( cd "$LAB" && srs-dd/spec check --no-write "$@" ) \
        > $WORK/srs-rules.log 2>&1 || rc=$?
    if [ "$rc" != "$want" ]; then
        echo "FAIL $name — exit $rc, expected $want"; cat $WORK/srs-rules.log
        exit 1
    fi
    if ! grep -qF "$msg" $WORK/srs-rules.log; then
        echo "FAIL $name — no message matching: $msg"; cat $WORK/srs-rules.log
        exit 1
    fi
    passes=$((passes + 1))
}

# silent <name> <expected exit> <fragment that must NOT appear>
# as_warning <name> <fragment>
# The finding of the last run was printed as a warning, not lowered to a
# note: a strict fixture that also carries some other warning fails --strict
# whatever this rule does, so "treated as errors" alone proves nothing
# about it.
as_warning() {
    grep -q "^warning: .*$2" $WORK/srs-rules.log \
        || { echo "FAIL $1 — the finding was not a warning: $2"; cat $WORK/srs-rules.log; exit 1; }
    passes=$((passes + 1))
}

silent() {
    local name=$1 want=$2 msg=$3 rc=0
    ( cd "$LAB" && srs-dd/spec check --no-write ) \
        > $WORK/srs-rules.log 2>&1 || rc=$?
    if [ "$rc" != "$want" ]; then
        echo "FAIL $name — exit $rc, expected $want"; cat $WORK/srs-rules.log
        exit 1
    fi
    if grep -qF "$msg" $WORK/srs-rules.log; then
        echo "FAIL $name — said something it should not: $msg"
        cat $WORK/srs-rules.log; exit 1
    fi
    passes=$((passes + 1))
}

# srs-end: FR-CI-090
# --- verifies: FR-CHK-010 — identifiers are well-formed and unique.
spec < <(block FR-CORE-010 "First" "$META" 'The system **shall** act.'
         block FR-CORE-010 "Same number again" "$META" \
               'The system **shall** act twice.')
rule "FR-CHK-010 duplicate" 1 "is already used at"

spec < <(block FR-CORE-1 "Two digits short" "$META" 'The system **shall** act.')
rule "FR-CHK-010 malformed" 1 "identifier does not match"

# srs-end: FR-CHK-010
# --- verifies: FR-CHK-020 — exactly one bolded modal verb.
spec < <(block FR-CORE-010 "No verb" "$META" 'The system acts, eventually.')
rule "FR-CHK-020 none" 1 "no bolded modal verb"

spec < <(block FR-CORE-010 "Two verbs" "$META" \
               'The system **shall** act and **should** also report.')
rule "FR-CHK-020 two" 1 "modal verbs, expected one"

# srs-end: FR-CHK-020
# --- verifies: FR-CHK-030 — every link resolves.
spec < <(block FR-CORE-010 "Points at nothing" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-990]}" \
               'The system **shall** act.')
rule "FR-CHK-030 dangling" 1 "link to nonexistent requirement"

# The other half of the same statement: a link that names its own
# requirement. It resolves, so the dangling fixture above says nothing about
# it — the branch could have been deleted with this suite still green.
spec < <(block FR-CORE-010 "Depends on itself" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** act.')
rule "FR-CHK-030 self-link" 1 "requirement links to itself"

# And through `superseded_by`, which is checked apart from the link fields
# and so has a branch of its own to lose.
spec < <(block FR-CORE-010 "Superseded by itself" \
               "${META/status: deferred/status: superseded}
superseded_by: FR-CORE-010" 'The system **shall** act.')
rule "FR-CHK-030 self-supersession" 1 "requirement links to itself"

# srs-end: FR-CHK-030
# --- verifies: FR-CHK-040 — no cycles in the derivation graph.
spec < <(block FR-CORE-010 "Derives from the other" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Derives from the first" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-010]}" \
               'The system **shall** respond.')
rule "FR-CHK-040 cycle" 1 "cycle in derives_from links"

# srs-end: FR-CHK-040
# --- verifies: FR-CHK-040 — the other kind of link the statement names. The
# --- rule walked both and only one was ever exercised, so narrowing it to
# --- `derives_from` would have kept this file green.
spec < <(block FR-CORE-010 "Refines the other" \
               "${META/refines: \[\]/refines: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Refines the first" \
               "${META/refines: \[\]/refines: [FR-CORE-010]}" \
               'The system **shall** respond.')
rule "FR-CHK-040 cycle in refines" 1 "cycle in refines links"

# srs-end: FR-CHK-040
# --- verifies: FR-CHK-040 — and a cycle drawn in both at once, which is the
# --- one two separate walks could not see: A exists because B does, and B is
# --- a special case of A. The message names both kinds it was drawn in.
spec < <(block FR-CORE-010 "Derives from the other" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Refines the first" \
               "${META/refines: \[\]/refines: [FR-CORE-010]}" \
               'The system **shall** respond.')
rule "FR-CHK-040 cycle across both kinds" 1 \
     "cycle in derives_from/refines links"

# srs-end: FR-CHK-040
# --- verifies: FR-CHK-240 — the other graph, walked on its own.
spec < <(block FR-CORE-010 "Meaningless without the other" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Meaningless without the first" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** respond.')
rule "FR-CHK-240 cycle in depends_on" 1 "cycle in depends_on links"

# srs-end: FR-CHK-240
# --- verifies: FR-CHK-240 — and the case the separate walks exist for: a
# --- path alternating between the two graphs is a circle in neither sense,
# --- so neither rule reports it. This is the whole content of the decision
# --- to keep the walks apart, and it reddens the day somebody folds
# --- `depends_on` into the derivation fields.
spec < <(block FR-CORE-010 "Derives from the other" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Meaningless without the first" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** respond.')
silent "FR-CHK-240 mixed path is no cycle" 0 "cycle in"

# srs-end: FR-CHK-240
# --- verifies: FR-CHK-055 — a path a requirement names exists.
spec < <(block FR-CORE-010 "Names a file that is not there" \
               "$(printf '%s' "${META/status: deferred/status: implemented}" \
                  | sed 's|^code: \[\]$|code: [src/absent.py]|')" \
               'The system **shall** act.')
rule "FR-CHK-055 missing path in code" 1 "points to a nonexistent path"

# Both fields, because a test that moved is as invisible as a source file
# that did, and one fixture would have let the other clause be deleted.
spec < <(block FR-CORE-010 "Names a test that is not there" \
               "$(printf '%s' "${META/status: deferred/status: implemented}" \
                  | sed 's|^code: \[\]$|code: [src/app.py]|' \
                  | sed 's|^tests: \[\]$|tests: [t/absent.sh]|')" \
               'The system **shall** act.')
printf 'x\n' > "$LAB/src/app.py"
rule "FR-CHK-055 missing path in tests" 1 "points to a nonexistent path"
rm -f "$LAB/src/app.py"

# srs-end: FR-CHK-055
# --- verifies: FR-CHK-050 — a requirement being realized names where.
spec < <(block FR-CORE-010 "Realized without code" \
               "${META/status: deferred/status: implemented}" \
               'The system **shall** act.')
rule "FR-CHK-050 empty code" 1 "status implemented but the code field is empty"

# `partial` as well as `implemented`: the standard defines both as being
# realized, and with only one exercised the other could be dropped from the
# condition without this suite noticing.
spec < <(block FR-CORE-010 "Half-realized without code" \
               "${META/status: deferred/status: partial}" \
               'The system **shall** act.')
rule "FR-CHK-050 empty code at partial" 1 \
     "status partial but the code field is empty"

# And `deferred` is left alone — that is the state for approved and not yet
# begun, where an empty code field is the whole point.
spec < <(block FR-CORE-010 "Approved, not begun" "$META" \
               'The system **shall** act.')
silent "FR-CHK-050 spares a deferred requirement" 0 "the code field is empty"

# srs-end: FR-CHK-050
# --- verifies: FR-CHK-060 — both halves: a `superseded` without its
# --- replacement, and a replacement named under any other status.
spec < <(block FR-CORE-010 "Superseded by nobody" \
               "${META/status: deferred/status: superseded}" \
               'The system **shall** act.')
rule "FR-CHK-060 superseded without replacement" 1 \
     "status superseded without superseded_by"

spec < <(block FR-CORE-010 "Replaced while still deferred" \
               "$META
superseded_by: FR-CORE-020" \
               'The system **shall** act.'
         block FR-CORE-020 "The replacement" "$META" \
               'The system **shall** replace.')
rule "FR-CHK-060 replacement under another status" 1 \
     "superseded_by present but status is"

# srs-end: FR-CHK-060
# --- verifies: FR-CHK-070, FR-CHK-120 — implementation ahead of approval is
# --- a warning, and only --strict turns it into a failure. The strict half
# --- is exercised by every `rule … --strict` below as well; this is where a
# --- warning and its promotion are asserted on one and the same run.
printf '# implements: FR-CORE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture, not our claim
spec < <(block FR-CORE-010 "Draft with code" \
               "$(printf '%s' "$META" \
                  | sed 's|^code: \[\]$|code: [src/app.py]|' \
                  | sed 's|^status: deferred$|status: draft|')" \
               'The system **shall** act.')
rule "FR-CHK-070 warns" 0 "implementation ahead of approval"
rule "FR-CHK-070 strict fails" 1 "treated as errors" --strict
as_warning "FR-CHK-070" "implementation ahead of approval"
# Each warning names what it is about. File and line locate a requirement
# and identify nothing: the number moves with the next edit above it, and a
# plan that references numbers cannot cite it.
rule "FR-CHK-070 names the requirement built early" 0 \
     "FR-CORE-010 is draft but the code field is not empty"

# srs-end: FR-CHK-070, FR-CHK-120
# --- verifies: FR-CHK-075 — a realized requirement resting on a draft. It had no
# --- fixture while it was the second half of FR-CHK-070's statement — the
# --- requirement read as verified because the other half was.
spec < <(block FR-CORE-010 "The unapproved parent" \
               "${META/status: deferred/status: draft}" \
               'The system **shall** be a draft.'
         block FR-CORE-020 "Built on it anyway" \
               "$(printf '%s' "$META" \
                  | sed 's|^status: deferred$|status: implemented|' \
                  | sed 's|^code: \[\]$|code: [src/app.py]|' \
                  | sed 's|^depends_on: \[\]$|depends_on: [FR-CORE-010]|')" \
               'The system **shall** act.'
         block FR-CORE-030 "Derives from it, and partly built" \
               "$(printf '%s' "$META" \
                  | sed 's|^status: deferred$|status: partial|' \
                  | sed 's|^code: \[\]$|code: [src/app.py]|' \
                  | sed 's|^derives_from: \[\]$|derives_from: [FR-CORE-010]|')" \
               'The system **shall** derive.'
         block FR-CORE-040 "Refines it" \
               "$(printf '%s' "$META" \
                  | sed 's|^status: deferred$|status: implemented|' \
                  | sed 's|^code: \[\]$|code: [src/app.py]|' \
                  | sed 's|^refines: \[\]$|refines: [FR-CORE-010]|')" \
               'The system **shall** narrow.')
printf 'x\n' > "$LAB/src/app.py"
# All three fields the statement names, and `partial` as well as
# `implemented`: with only one of them exercised, dropping the others from
# the condition would leave this suite green.
rule "FR-CHK-075 names both the dependant and the draft" 0 \
     "FR-CORE-020 is implemented and rests on draft FR-CORE-010 (depends_on)"
rule "FR-CHK-075 covers derives_from, at partial" 0 \
     "FR-CORE-030 is partial and rests on draft FR-CORE-010 (derives_from)"
rule "FR-CHK-075 covers refines" 0 \
     "FR-CORE-040 is implemented and rests on draft FR-CORE-010 (refines)"
rule "FR-CHK-075 strict fails" 1 "treated as errors" --strict
as_warning "FR-CHK-075" "rests on draft FR-CORE-010"

# srs-end: FR-CHK-075
# --- verifies: FR-CHK-080 — annotations are cross-checked against the specification.
printf '# implements: FR-CORE-990\n' > "$LAB/src/app.py"  # srs-ignore: a fixture, not our claim
spec < <(block FR-CORE-010 "Nothing claims that number" "$META" \
               'The system **shall** act.')
rule "FR-CHK-080 unknown annotation" 1 "annotation references unknown"

# The other half of the same rule: a mismatch that is not an unknown
# requirement is a warning, not an error.
printf '# implements: FR-CORE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
spec < <(block FR-CORE-010 "Does not list the file back" "$META" \
               'The system **shall** act.')
rule "FR-CHK-080 unlisted file warns" 0 "but is not listed in that"

# An identifier of the right shape whose type or area nobody declared: also
# a warning, and a different one — this is far more often an example in a
# comment than a claim about a requirement, so the message says how to
# silence it.
printf '# implements: ZZ-NOPE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
spec < <(block FR-CORE-010 "Nothing declares that area" "$META" \
               'The system **shall** act.')
rule "FR-CHK-080 unknown type or area warns" 0 "unknown type or area"

# An annotation left pointing at a requirement that has been replaced. The
# reader is told that, and not that the file is missing from a field the
# requirement is past caring about.
printf '# implements: FR-CORE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
spec < <(block FR-CORE-010 "Replaced, and still pointed at" \
               "${META/status: deferred/status: superseded}
superseded_by: FR-CORE-020" 'The system **shall** act.'
         block FR-CORE-020 "The replacement" "$META" \
               'The system **shall** replace.')
rule "FR-CHK-080 annotation on a superseded requirement" 0 \
     "annotation points at superseded"
silent "FR-CHK-080 and says nothing about the listing" 0 "is not listed in that"

# Both ways of being cancelled, not `superseded` alone: INV-SPEC-050 added a
# second, and an annotation pointing at a `withdrawn` requirement read as
# live traceability to a decision to do nothing.
printf '# implements: FR-CORE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
spec < <(block FR-CORE-010 "Withdrawn, and still pointed at" \
               "$(printf '%s' "${META/status: deferred/status: withdrawn}" \
                  | sed 's|^code: \[\]$|code: [src/app.py]|')" \
               'The system **shall** have done something dropped.')
rule "FR-CHK-080 annotation on a withdrawn requirement" 0 \
     "annotation points at withdrawn requirement FR-CORE-010"

# A line saying `srs-ignore` is exempt from all of it — the standard says so
# under Annotations, and every file that documents the annotation grammar
# needs it, this checker included. Nothing exercised it: the exemption could
# be deleted outright and every suite stayed green.
printf '# implements: FR-CORE-990  srs-ignore\n' > "$LAB/src/app.py"
spec < <(block FR-CORE-010 "Nothing claims that number either" "$META" \
               'The system **shall** act.')
silent "FR-CHK-080 srs-ignore exempts the line" 0 "FR-CORE-990"

# And without it the same line is an error, or the exemption above would be
# passing for a checker that reads no annotations at all.
printf '# implements: FR-CORE-990\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
rule "FR-CHK-080 and the same line without it is not" 1 \
     "annotation references unknown requirement FR-CORE-990"

# A file carrying no annotation is not this rule's business. It used to be
# unmentionable altogether; since ADR-0014 an unclaimed file is FR-CHK-210's
# to report, so what is asserted here is that FR-CHK-080 stays silent about
# it — by its message, not by the file name, which the other rule now says.
rm -f "$LAB/src/app.py"
printf 'print("no annotation here")\n' > "$LAB/src/quiet.py"
spec < <(block FR-CORE-010 "Names no file at all" "$META" \
               'The system **shall** act.')
silent "FR-CHK-080 silence on an unannotated file" 0 "is not listed in that"
rm -f "$LAB/src/quiet.py"

# srs-end: FR-CHK-080
# --- verifies: FR-CHK-110 — a fenced code block is opaque. The standard itself
# --- documents the format with example requirements inside fences; without
# --- this rule each of them would become a requirement of its own.
spec < <(block FR-CORE-010 "Documents the format" "$META" \
               'The system **shall** act.

````markdown
### FR-CORE-020 — An example inside a fence

The system **shall** never be counted.
````')
rule "FR-CHK-110 opaque fence" 0 "Requirements: 1"

# --- The same rule at the two edges CommonMark draws, neither of which the
# --- fixture above reaches: a backtick run shorter than the opener does not
# --- close the block, and a run carrying an info string never closes one at
# --- all. Both were unguarded — a mutation of the fence walk passed all 96
# --- fixtures. What catches them is the ghost requirement that surfaces the
# --- moment a block ends a line too early: it has no metadata block, so the
# --- count moves and the run turns red together.
spec < <(block FR-CORE-010 "Opened with four, three inside" "$META" \
               'The system **shall** act.

````markdown
The next line is a bare run of three, and closes nothing:
```
### FR-CORE-020 — Exposed if a shorter run closed the block
````')
rule "FR-CHK-110 short closer" 0 "Requirements: 1"

spec < <(block FR-CORE-010 "An info string opens and never closes" "$META" \
               'The system **shall** act.

```text
```python
### FR-CORE-030 — Exposed if an info string closed the block
```')
rule "FR-CHK-110 info-string closer" 0 "Requirements: 1"

# --- The `created` date the standard declares. Declaring a key in the
# --- standard is not enough on its own: the checker keeps its own set, and a
# --- key missing from it is reported as unknown on every requirement that
# --- carries one — which is every requirement, the key being required.
# --- A second fixture here asserted the opposite until 2026-10-27: that a
# --- block carrying no date passes. The key became required that day, and
# --- what holds the refusal is the INV-SPEC-170 region below.
spec < <(block FR-CORE-010 "Dated" "$META" 'The system **shall** act.')
silent "created is a known key" 0 "unknown field"

# srs-end: FR-CHK-110
# --- verifies: FR-CHK-100 — a broken configuration is refused by name, exit 2.
spec < <(block FR-CORE-010 "Valid" "$META" 'The system **shall** act.')
cp "$LAB/specs/srs-config.json" "$LAB/specs/srs-config.json.bak"
printf '{"areas": "CORE"}\n' > "$LAB/specs/srs-config.json"
rule "FR-CHK-100 bad type" 2 "areas must be an object of area name to its settings"
printf '{"areas": {"core": {}}}\n' > "$LAB/specs/srs-config.json"
rule "FR-CHK-100 bad area" 2 "area 'core' must be uppercase letters and digits"
# A list of non-empty strings that holds none is still a list of non-empty
# strings, so the check above passes it. The rule fires on three keys and
# had a fixture for one, which is the shape this whole file exists to
# refuse: a list exercised at a single entry is a list that can lose the
# others without anybody hearing. Each of the three is something the
# checker cannot work without — the identifier grammar is built from the
# areas, and a statement is recognized by its modal verb and its rationale
# marker — so an empty one matches nothing anybody could write.
for key in areas modal_verbs rationale_markers; do
    python3 - "$LAB/specs/srs-config.json" "$key" <<'PY2'
import json
import sys
cfg = {"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"],
       "code_extensions": [".py"]}
cfg[sys.argv[2]] = {} if sys.argv[2] == "areas" else []
with open(sys.argv[1], "w", encoding="utf-8") as handle:
    handle.write(json.dumps(cfg) + "\n")
PY2
    rule "FR-CHK-100 empty $key" 2 "$key must not be empty"
done
printf 'not json at all\n' > "$LAB/specs/srs-config.json"
rule "FR-CHK-100 unparsable" 2 "invalid JSON"
# Valid JSON of the wrong shape: every key lookup below would fail on it, so
# the file is refused as a whole rather than one key at a time.
printf '["areas", "code_roots"]\n' > "$LAB/specs/srs-config.json"
rule "FR-CHK-100 not an object" 2 "the top level must be a JSON object"
mv "$LAB/specs/srs-config.json.bak" "$LAB/specs/srs-config.json"

# srs-end: FR-CHK-100
# --- verifies: FR-CHK-170 — a key that is absent is named as absent, not reported
# --- through the value it does not have.
spec < <(block FR-CORE-010 "No verification method" \
               "${META/verification: I/}" 'The system **shall** act.')
rule "FR-CHK-170 names the missing key" 1 \
     "required key 'verification' is missing"
silent "FR-CHK-170 does not blame the value" 1 "method '' is not one of"

# Both required keys, not whichever one the fixture happened to drop: the
# rule reads a list, and a list exercised at one entry is a list that can
# lose the others quietly.
spec < <(block FR-CORE-010 "No status either" \
               "${META/status: deferred/}" 'The system **shall** act.')
rule "FR-CHK-170 names the other required key" 1 \
     "required key 'status' is missing"

# srs-end: FR-CHK-170
# --- verifies: FR-CHK-340 — a value outside the set the format declares for a
# --- key, for each of the two keys the format declares a set for: a loop
# --- exercised at one entry is a loop that can lose the other quietly.
spec < <(block FR-CORE-010 "A status of its own invention" \
               "${META/status: deferred/status: banana}" 'The system **shall** act.')
rule "FR-CHK-340 names the key and the value" 1 \
     "status 'banana' is not one of"
# And names the record rather than the file it is written in: the identifier is
# what a reading is asked for, and the file is the tools' business. Asserted on
# the finding's own line, since other findings of the same run do name a file.
if grep -F "status 'banana'" $WORK/srs-rules.log | grep -q "\.md"; then
    echo "FAIL FR-CHK-340 — the finding hands out the file the record is written in"
    cat $WORK/srs-rules.log; exit 1
fi
spec < <(block FR-CORE-010 "A method of its own invention" \
               "${META/verification: I/verification: Q}" 'The system **shall** act.')
rule "FR-CHK-340 names the other key it declares a set for" 1 \
     "verification method 'Q' is not one of"

# srs-end: FR-CHK-340
# --- verifies: FR-CHK-350 — the date is the one key whose form the format
# --- states rather than a set of values, and a value without that form is an
# --- error of the value and not of an absent key.
spec < <(block FR-CORE-010 "A date that is no date" \
               "${META/created: 2026-01-05/created: not-a-date}" 'The system **shall** act.')
rule "FR-CHK-350 names the form the format states" 1 \
     "created 'not-a-date' is not of the form YYYY-MM-DD"
silent "FR-CHK-350 does not report the key as missing" 1 \
     "required key 'created' is missing"

# srs-end: FR-CHK-350
# --- verifies: INV-SPEC-170 — the date is the third key the format requires,
# --- so a block written without one is refused where it is written rather
# --- than dated from the history a release later.
spec < <(block FR-CORE-010 "No date at all" \
               "${META/created: 2026-01-05/}" 'The system **shall** act.')
rule "INV-SPEC-170 names the date as a required key" 1 \
     "required key 'created' is missing"

# srs-end: INV-SPEC-170
# --- verifies: FR-CHK-180 — a key a later version of the format retired is an error
# --- naming what replaced it and when. The table is empty until the format
# --- first moves, so the fixture supplies an entry and runs the real path.
spec < <(block FR-CORE-010 "Uses a key that was renamed" \
               "$META
depends: [FR-CORE-020]" 'The system **shall** act.'
         block FR-CORE-020 "The other one" "$META" \
               'The system **shall** respond.')
rc=0
( cd "$LAB" && python3 -c "
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
from srs_cli import Command
from srs_cli.read import check
check.RETIRED_FIELDS['depends'] = ('depends_on', '9.9.9')
sys.exit(Command().run(['check', '--no-write']))
" ) > $WORK/srs-rules.log 2>&1 || rc=$?
test "$rc" -eq 1 || { echo "FAIL FR-CHK-180 — exit $rc, expected 1"
                      cat $WORK/srs-rules.log; exit 1; }
grep -qF "key 'depends' was renamed to 'depends_on' in 9.9.9" \
     $WORK/srs-rules.log || { echo "FAIL FR-CHK-180 — wrong message"
                             cat $WORK/srs-rules.log; exit 1; }
# A retired key is an error, so it must not also be reported as merely
# unknown — the reader would be told two different things about one key.
grep -qF "unknown field 'depends'" $WORK/srs-rules.log \
    && { echo "FAIL FR-CHK-180 — also called it unknown"; exit 1; }
passes=$((passes + 2))

# A key that was withdrawn without a replacement says so instead of naming
# one that does not exist.
rc=0
( cd "$LAB" && python3 -c "
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
from srs_cli import Command
from srs_cli.read import check
check.RETIRED_FIELDS['depends'] = (None, '9.9.9')
sys.exit(Command().run(['check', '--no-write']))
" ) > $WORK/srs-rules.log 2>&1 || rc=$?
grep -qF "key 'depends' was withdrawn in 9.9.9" $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-180 withdrawn — wrong message"
         cat $WORK/srs-rules.log; exit 1; }
# An error, as the statement says: a report the gate lets through is the
# silent failure a retired key exists to prevent.
[ "$rc" = 1 ] || { echo "FAIL FR-CHK-180 withdrawn — exit $rc, expected 1 (an error)"
                   cat $WORK/srs-rules.log; exit 1; }
passes=$((passes + 1))

# srs-end: FR-CHK-180
# --- verifies: FR-CHK-140 — only a requirement that says it is verified by test and
# --- lists none. Two requirements in one specification, because judging
# --- them all by one method is exactly how this went wrong once: the check
# --- sat in a loop that rebinds the requirement but not the method, so a
# --- single stale value was applied to all eighty-five.
# `code` is filled because a requirement being realized must name where
# (FR-CHK-050); what these fixtures are about is the `tests` field.
printf 'x\n' > "$LAB/src/app.py"
PARTIAL='status: partial
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [src/app.py]
tests: []'

spec < <(block FR-CORE-010 "Inspected, and lists no test" "$PARTIAL" \
               'The system **shall** act.'
         block FR-CORE-020 "Tested, and lists none" \
               "${PARTIAL/verification: I/verification: T}" \
               'The system **shall** respond.')
rule "FR-CHK-140 names the tested one" 0 \
     "FR-CORE-020 says verification T and lists no test"
silent "FR-CHK-140 leaves the inspected one alone" 0 \
     "FR-CORE-010 says verification T"

# A test listed is a rule satisfied.
spec < <(block FR-CORE-010 "Tested and says so" \
               "$(printf '%s' "${PARTIAL/verification: I/verification: T}" \
                  | sed 's|^tests: \[\]$|tests: [t/probe.sh]|')" \
               'The system **shall** act.')
printf 'true\n' > "$LAB/t/probe.sh"
silent "FR-CHK-140 silent when a test is listed" 0 "lists no test"
# Both files go: the fixtures below run on a lab with nothing under the
# roots, and a file left behind is one FR-CHK-210 would report.
rm -f "$LAB/t/probe.sh" "$LAB/src/app.py"

# srs-end: FR-CHK-140
# --- verifies: FR-CHK-150 — only total isolation. A requirement at either end of a
# --- link is not isolated, which is what keeps the rule from firing on
# --- most of a healthy specification.
spec < <(block FR-CORE-010 "Points at the other" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Pointed at" "$META" \
               'The system **shall** respond.'
         block FR-CORE-030 "Touched by nothing" "$META" \
               'The system **shall** stand alone.')
rule "FR-CHK-150 names the isolated one" 0 \
     "FR-CORE-030 is linked to nothing"
silent "FR-CHK-150 spares the source of a link" 0 "FR-CORE-010 is linked to"
silent "FR-CHK-150 spares the target of a link" 0 "FR-CORE-020 is linked to"

# srs-end: FR-CHK-150
# --- verifies: FR-CHK-150 — a cancelled requirement is outside the rule, both ways of
# --- being cancelled. `superseded` used to escape only because its
# --- `superseded_by` counts as a link; `withdrawn` names no successor and
# --- so tripped a warning for having done what was intended.
spec < <(block FR-CORE-010 "Withdrawn and isolated" \
               "${META/status: deferred/status: withdrawn}" \
               'The system **shall** have done something dropped.')
silent "FR-CHK-150 spares a withdrawn requirement" 0 \
       "FR-CORE-010 is linked to nothing"

# srs-end: FR-CHK-150
# --- verifies: FR-CHK-190 — a live requirement resting on a withdrawn one, at every
# --- live status rather than the built ones alone, and not through
# --- `conflicts_with`.
spec < <(block FR-CORE-010 "Withdrawn ground" \
               "${META/status: deferred/status: withdrawn}" \
               'The system **shall** have done something dropped.'
         block FR-CORE-020 "Deferred, and standing on it" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** act.'
         block FR-CORE-030 "Diverging from it on purpose" \
               "${META/conflicts_with: \[\]/conflicts_with: [FR-CORE-010]}" \
               'The system **shall** differ.'
         block FR-CORE-040 "Derives from it" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-010]}" \
               'The system **shall** derive.'
         block FR-CORE-050 "Refines it" \
               "${META/refines: \[\]/refines: [FR-CORE-010]}" \
               'The system **shall** narrow.')
# All three fields the statement names. One of them alone would let the
# other two be dropped from the condition without this suite noticing.
rule "FR-CHK-190 names the dependant and the withdrawn one" 0 \
     "FR-CORE-020 is deferred and rests on withdrawn FR-CORE-010 (depends_on)"
rule "FR-CHK-190 covers derives_from" 0 \
     "FR-CORE-040 is deferred and rests on withdrawn FR-CORE-010 (derives_from)"
rule "FR-CHK-190 covers refines" 0 \
     "FR-CORE-050 is deferred and rests on withdrawn FR-CORE-010 (refines)"
rule "FR-CHK-190 strict fails" 1 "treated as errors" --strict
silent "FR-CHK-190 ignores conflicts_with" 0 "FR-CORE-030 is deferred"

# srs-end: FR-CHK-190
# --- verifies: FR-CHK-320 — a live requirement resting on a superseded one, at every
# --- live status, through each of the three ground fields, with the successor
# --- named, and not through `conflicts_with`.
REPLACED='status: superseded
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
superseded_by: FR-CORE-060
code: []
tests: []'
CANCELLED="${META/status: deferred/status: withdrawn}"
spec < <(block FR-CORE-010 "Superseded ground" "$REPLACED" \
               'The system **shall** have done it the old way.'
         block FR-CORE-060 "The way it is done now" "$META" \
               'The system **shall** do it the new way.'
         block FR-CORE-020 "Deferred, and standing on it" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** act.'
         block FR-CORE-030 "Diverging from it on purpose" \
               "${META/conflicts_with: \[\]/conflicts_with: [FR-CORE-010]}" \
               'The system **shall** differ.'
         block FR-CORE-040 "Derives from it" \
               "${META/derives_from: \[\]/derives_from: [FR-CORE-010]}" \
               'The system **shall** derive.'
         block FR-CORE-050 "Refines it" \
               "${META/refines: \[\]/refines: [FR-CORE-010]}" \
               'The system **shall** narrow.'
         block FR-CORE-070 "Cancelled, and still naming it" \
               "${CANCELLED/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** have stood on what went.')
# The successor is in the message because the fix is mechanical, which is the
# whole difference from FR-CHK-190, where the resolution is a decision.
rule "FR-CHK-320 names the dependant, the superseded one and the successor" 0 \
     "FR-CORE-020 is deferred and rests on superseded FR-CORE-010 (depends_on): re-point it at FR-CORE-060"
rule "FR-CHK-320 covers derives_from" 0 \
     "FR-CORE-040 is deferred and rests on superseded FR-CORE-010 (derives_from)"
rule "FR-CHK-320 covers refines" 0 \
     "FR-CORE-050 is deferred and rests on superseded FR-CORE-010 (refines)"
rule "FR-CHK-320 strict fails" 1 "treated as errors" --strict
silent "FR-CHK-320 ignores conflicts_with" 0 "FR-CORE-030 is deferred"
# A cancelled requirement is outside the rule: its links are history, and there
# is nothing left to re-point.
silent "FR-CHK-320 leaves a cancelled dependant alone" 0 "FR-CORE-070 is withdrawn"

# srs-end: FR-CHK-320
# --- verifies: FR-CHK-330 — an identifier the statement names that no link field of
# --- that requirement carries, and the three readings that stay quiet: the
# --- same identifier carried by any of the fields, and one named in the
# --- rationale, which is prose and under no such rule.
LEANS='The system **shall** report each kind FR-CORE-010 names.'
spec < <(block FR-CORE-010 "The set a statement leans on" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-070]}" \
               'The system **shall** hold the three kinds.'
         block FR-CORE-070 "Something for it to stand on" "$META" \
               'The system **shall** be there.'
         block FR-CORE-020 "Leaning with nothing written down" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-070]}" \
               "$LEANS"
         block FR-CORE-040 "Leaning, and the dependency written" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               "$LEANS"
         block FR-CORE-050 "Leaning, and written as what it narrows" \
               "${META/refines: \[\]/refines: [FR-CORE-010]}" \
               "$LEANS"
         block FR-CORE-060 "Naming it in the rationale alone" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-070]}" \
               'The system **shall** stand on its own.

**Rationale.** It replaced what FR-CORE-010 used to ask for.')
rule "FR-CHK-330 names the requirement and what its statement leans on" 0 \
     "FR-CORE-020 names FR-CORE-010 in its statement and no link field carries it"
rule "FR-CHK-330 strict fails" 1 "treated as errors" --strict
silent "FR-CHK-330 spares a dependency that is written down" 0 \
       "FR-CORE-040 names FR-CORE-010"
silent "FR-CHK-330 counts every link field, not depends_on alone" 0 \
       "FR-CORE-050 names FR-CORE-010"
silent "FR-CHK-330 leaves the rationale alone" 0 \
       "FR-CORE-060 names FR-CORE-010"
# A number the specification does not carry is not another requirement, and the
# advice this rule gives would turn the warning into an error if it were taken.
spec < <(block FR-CORE-010 "Naming a number nobody wrote" "$META" \
               'The system **shall** report what FR-CORE-999 names.')
silent "FR-CHK-330 leaves a number the specification does not carry alone" 0 \
       "FR-CORE-010 names FR-CORE-999"
# Its own number is not another requirement either, and a link field carrying it
# would be the error against a requirement linking to itself.
spec < <(block FR-CORE-010 "Naming its own number" "$META" \
               'FR-CORE-010 **shall** be read as itself.')
silent "FR-CHK-330 leaves a statement naming its own number alone" 0 \
       "FR-CORE-010 names FR-CORE-010"

# srs-end: FR-CHK-330
# --- verifies: FR-CHK-160 — what a rule costs is the project's to set. The rule used
# --- throughout is `unknown-key`, because it needs nothing but a key.
UNKNOWN='status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-020]
bogus: [x]'

# The partner exists only so that neither requirement is isolated: the
# `unlinked` rule would otherwise add a warning of its own and the strict
# runs below would be judging the wrong thing.
PARTNER='status: deferred
verification: I
created: 2026-01-05'

config() { printf '%s\n' "$1" > "$LAB/specs/srs-config.json"; }
BASE='"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"]'

# --- verifies: FR-CHK-300 — an area named like a directory the checker skips
# --- is refused at the configuration, before any file is read: grouped into
# --- its folder it would vanish whole.
for reserved in ADR ARCHIVE; do
    config "{\"areas\": {\"$reserved\": {}}, \"code_roots\": [\"src\"], \"test_roots\": [\"t\"]}"
    rule "FR-CHK-300 area $reserved" 2 "is named like a directory the checker skips"
done
config "{$BASE}"
# srs-end: FR-CHK-300

# --- verifies: IF-SPEC-060 — an area is declared under its name as an object
# --- of that area's own settings, the sentence saying what it holds among
# --- them. The shape is what makes a second declaration of one area
# --- unwritable, and what lets an area carry another setting later without a
# --- second list to keep in step with the names.
config '{"areas": {"CORE": {"description": "what the system does for its user"}}, "code_roots": ["src"], "test_roots": ["t"]}'
rule "IF-SPEC-060 a declaration carrying a description" 0 "Requirements: 1"
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"]}'
rule "IF-SPEC-060 a declaration carrying nothing" 0 "Requirements: 1"
# The sentence written straight under the name is the shape a hand writes
# first, and it is refused: the value is the area's settings, of which the
# sentence is one.
config '{"areas": {"CORE": "what the system does"}, "code_roots": ["src"], "test_roots": ["t"]}'
rule "IF-SPEC-060 a sentence in place of the settings" 2 \
     "area 'CORE' must be declared as an object of its settings"
config '{"areas": {"CORE": {"description": 7}}, "code_roots": ["src"], "test_roots": ["t"]}'
rule "IF-SPEC-060 a description that is no sentence" 2 \
     "areas['CORE'].description must be a non-empty string"
config "{$BASE}"
# srs-end: IF-SPEC-060

# --- verifies: FR-SPEC-170 — a list of names is what every project installed
# --- before this shape wrote, and it is refused rather than read. The refusal
# --- is the one text an agent in such a project is certain to see, so it says
# --- that the list is the earlier form and sends the reader to the upgrade
# --- notes, which is where the conversion is written.
config '{"areas": ["CORE"], "code_roots": ["src"], "test_roots": ["t"]}'
rule "FR-SPEC-170 a list of names is sent to the upgrade notes" 2 \
     "the framework's upgrade notes say how to convert it"
# A value of neither form keeps the plain refusal: there is nothing to convert
# from, and a message about upgrading would be the wrong advice.
config '{"areas": 7, "code_roots": ["src"], "test_roots": ["t"]}'
rule "FR-SPEC-170 a value of neither form" 2 "areas must be an object of area name to its settings"
config "{$BASE}"
# srs-end: FR-SPEC-170

spec < <(block FR-CORE-010 "Carries a key nobody knows" "$UNKNOWN" \
               'The system **shall** act.'
         block FR-CORE-020 "The partner" "$PARTNER" \
               'The system **shall** respond.')
config "{$BASE}"
rule "FR-CHK-160 warns by default" 0 "warning: "
rule "FR-CHK-160 and fails a strict gate" 1 "treated as errors" --strict

config "{$BASE, \"rules\": {\"unknown-key\": \"report\"}}"
rule "FR-CHK-160 lowered to a report" 0 "note: "
# "note: " alone proves nothing — a lab outside git always carries the note
# that the history could not be read — so the finding itself must be the note.
grep -q "^note: .*unknown field" $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-160 — the lowered finding was not printed as a note"; cat $WORK/srs-rules.log; exit 1; }
# The point of lowering: the gate survives it.
rule "FR-CHK-160 a report does not fail --strict" 0 "note: " --strict
grep -q "^note: .*unknown field" $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-160 — under --strict the lowered finding was not a note"; cat $WORK/srs-rules.log; exit 1; }

config "{$BASE, \"rules\": {\"unknown-key\": \"off\"}}"
silent "FR-CHK-160 silenced says nothing" 0 "unknown field"

# One requirement may excuse itself while the rule stays on for the rest.
config "{$BASE}"
spec < <(block FR-CORE-010 "Excuses itself by name" \
               "$UNKNOWN
exempt: [unknown-key]" 'The system **shall** act.'
         block FR-CORE-020 "The partner" "$PARTNER" \
               'The system **shall** respond.')
silent "FR-CHK-160 exempt in the block" 0 "unknown field"

# The shape is a list, and the advice names a rule rather than a
# requirement — the field holds rule names, and a suggestion pointing at the
# wrong vocabulary sends the reader to the wrong page of the standard.
spec < <(block FR-CORE-010 "Exempt is not a list" \
               "$UNKNOWN
exempt: unknown-key" 'The system **shall** act.'
         block FR-CORE-020 "The partner" "$PARTNER" \
               'The system **shall** respond.')
rule "FR-CHK-160 exempt must be a list" 1 \
     "exempt must be a bracketed list, e.g. [unknown-key]"

# A name nobody knows is refused rather than ignored — in the block…
spec < <(block FR-CORE-010 "Excuses itself from nothing" \
               "$UNKNOWN
exempt: [no-such-rule]" 'The system **shall** act.'
         block FR-CORE-020 "The partner" "$PARTNER" \
               'The system **shall** respond.')
rule "FR-CHK-160 unknown name in exempt" 1 "exempt names an unknown rule"

# …and in the configuration, where it is a refusal to start at all.
spec < <(block FR-CORE-010 "Valid" "$META" 'The system **shall** act.')
config "{$BASE, \"rules\": {\"no-such-rule\": \"off\"}}"
rule "FR-CHK-160 unknown name in config" 2 "names an unknown rule"
config "{$BASE, \"rules\": {\"unknown-key\": \"loud\"}}"
rule "FR-CHK-160 unknown severity" 2 "must be one of"
config "{$BASE, \"rules\": []}"
rule "FR-CHK-160 rules is not an object" 2 "rules must be an object"
config "{$BASE}"

# --- The refusal carries the reasons. The verdict goes to stderr and the
# --- checker's findings to stdout, so a caller redirecting one of the two
# --- used to be told that something was wrong and never what.
LAB2=$WORK/srs-refusal
rm -rf "$LAB2"; mkdir -p "$LAB2/srs-dd/tools" "$LAB2/specs"
engine_into "$LAB2/srs-dd/tools"
command_into "$LAB2/srs-dd"
cp "$LAB/specs/srs-config.json" "$LAB2/specs/"
printf '# Baselines\n\n| Version | Date | Tag | What changed |\n|---|---|---|---|\n' \
    > "$LAB2/specs/92-baselines.md"
printf '### FR-CORE-010 — No metadata at all\n' > "$LAB2/specs/10-fr-core.md"
rc=0
( cd "$LAB2" && srs-dd/spec baseline 1.0.0 ) \
    > /dev/null 2> $WORK/srs-refusal.log || rc=$?
test "$rc" -eq 2 || { echo "FAIL refusal — exit $rc, expected 2"
                      cat $WORK/srs-refusal.log; exit 1; }
grep -qF "the checker does not pass" $WORK/srs-refusal.log \
    || { echo "FAIL refusal — no verdict"; cat $WORK/srs-refusal.log; exit 1; }
grep -qF "no metadata block" $WORK/srs-refusal.log \
    || { echo "FAIL refusal — verdict without the reason"
         cat $WORK/srs-refusal.log; exit 1; }
rm -rf "$LAB2"
passes=$((passes + 3))

# srs-end: FR-CHK-160
# --- verifies: FR-CHK-200 — a file a requirement names says so. The forward half of
# --- this link has been checked from the start; nothing checked that the
# --- file agrees, which is the half that decays.
REALIZED='status: implemented
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [src/app.py]
tests: []'

printf 'print("no claim here")\n' > "$LAB/src/app.py"
spec < <(block FR-CORE-010 "Names a file that stays silent about it" \
               "$REALIZED" 'The system **shall** act.')
rule "FR-CHK-200 names both ends" 0 \
     "FR-CORE-010 names src/app.py in code and the file does not carry"
rule "FR-CHK-200 strict fails" 1 "treated as errors" --strict
as_warning "FR-CHK-200" "names src/app.py in code and the file does not carry"

# Annotated, and the rule goes quiet. Both keywords, because `implements`
# pairs with `code` and `verifies` with `tests`, and a rule that checked one
# of the two would leave the other half of every project unguarded.
printf '# implements: FR-CORE-010\n' > "$LAB/src/app.py"  # srs-ignore: a fixture
silent "FR-CHK-200 silent once the file claims it" 0 "does not carry"

printf 'print("no claim here")\n' > "$LAB/t/probe.py"
spec < <(block FR-CORE-010 "Names a test that stays silent about it" \
               "$(printf '%s' "$REALIZED" \
                  | sed 's|^tests: \[\]$|tests: [t/probe.py]|')" \
               'The system **shall** act.')
rule "FR-CHK-200 covers the tests field too" 0 \
     "names t/probe.py in tests and the file does not carry \`verifies:"

# A draft carrying code is a harvested proposal, and a harvest that must be
# annotated before anybody has approved it is a harvest nobody finishes.
spec < <(block FR-CORE-010 "Harvested, not yet approved" \
               "${REALIZED/status: implemented/status: draft}" \
               'The system **shall** act.')
printf 'print("no claim here")\n' > "$LAB/src/app.py"
silent "FR-CHK-200 spares a draft" 0 "does not carry"

# srs-end: FR-CHK-200
# --- verifies: FR-CHK-210 — a file neither end claims.
spec < <(block FR-CORE-010 "Names nothing at all" "$META" \
               'The system **shall** act.')
printf 'print("nobody wants me")\n' > "$LAB/src/orphan.py"
rule "FR-CHK-210 names the unclaimed file" 0 \
     "src/orphan.py — no requirement names this file and it claims none"
rule "FR-CHK-210 strict fails" 1 "treated as errors" --strict
as_warning "FR-CHK-210" "src/orphan.py — no requirement names this file"

# Claimed from either end and it goes quiet — the field alone is enough,
# because pairing is FR-CHK-200's business and not this rule's.
printf '# implements: FR-CORE-010\n' > "$LAB/src/orphan.py"  # srs-ignore: a fixture
silent "FR-CHK-210 silent when the file claims a requirement" 0 \
       "orphan.py — no requirement names"

# A cancelled requirement counts for neither end. Its `code` field records
# what it once pointed at; treated as a claim, a withdrawal would be the
# quietest way to take code out of sight.
rm -f "$LAB/src/orphan.py"
printf 'print("left behind")\n' > "$LAB/src/dropped.py"
spec < <(block FR-CORE-010 "Withdrawn, and its file stayed" \
               "$(printf '%s' "${META/status: deferred/status: withdrawn}" \
                  | sed 's|^code: \[\]$|code: [src/dropped.py]|')" \
               'The system **shall** have done something dropped.')
rule "FR-CHK-210 a file only a withdrawn requirement names" 0 \
     "src/dropped.py — no requirement names this file"

# srs-end: FR-CHK-210
# --- verifies: FR-CHK-230 — and the matrix says the same about that file.
# --- The generated section had no fixture at all: every run in this suite
# --- passes --no-write, so the one place three tools could disagree was the
# --- one place nothing looked. Counted from every requirement, the withdrawn
# --- one above covered src/dropped.py and the matrix called it referenced
# --- while the rule above called it unclaimed, in the same run.
( cd "$LAB" && srs-dd/spec check ) > $WORK/srs-rules.log 2>&1 \
    || { echo "FAIL FR-CHK-230 — the checker refused the fixture, so no"
         echo "matrix was written and the assertions below have nothing to"
         echo "read"; cat $WORK/srs-rules.log; exit 1; }
grep -qF -- "- \`src/dropped.py\`" "$LAB/specs/90-traceability.md" \
    || { echo "FAIL FR-CHK-230 — a file only a cancelled requirement names is"
         echo "missing from the matrix's list of unreferenced files"
         sed -n '/Code files outside/,$p' "$LAB/specs/90-traceability.md"
         exit 1; }
# Two, because src/app.py from the FR-CHK-200 block above is still here and
# nothing live names it either. Before the change the withdrawn requirement
# covered src/dropped.py and this line read "1 of 2".
grep -qF "No requirement references them: 2 of 2." \
     "$LAB/specs/90-traceability.md" \
    || { echo "FAIL FR-CHK-230 — the count is not over the live requirements"
         sed -n '/Code files outside/,$p' "$LAB/specs/90-traceability.md"
         exit 1; }
passes=$((passes + 2))
rm -f "$LAB/specs/90-traceability.md"

# Superseded is the other way of being over, and the same answer.
spec < <(block FR-CORE-010 "Replaced, and its file stayed" \
               "$(printf '%s' "${META/status: deferred/status: superseded}" \
                  | sed 's|^code: \[\]$|code: [src/dropped.py]|')
superseded_by: FR-CORE-020" 'The system **shall** have done something.'
         block FR-CORE-020 "The replacement" "$META" \
               'The system **shall** replace.')
rule "FR-CHK-210 a file only a superseded requirement names" 0 \
     "src/dropped.py — no requirement names this file"

# But an annotation the file carries is something it said about itself, and
# FR-CHK-080 has answered it with the line and the identifier. Saying it
# again here would put two findings on one file, the second claiming it
# says nothing while the first quotes what it says. Both ways an annotation
# fails to resolve, because the rule turns on there being one at all.
printf '# implements: FR-CORE-010\n' > "$LAB/src/dropped.py"  # srs-ignore: a fixture
rule "FR-CHK-210 leaves a dead annotation to FR-CHK-080" 0 \
     "annotation points at superseded"
silent "FR-CHK-210 and does not name the file twice" 0 \
       "dropped.py — no requirement names"

printf '# implements: FR-CORE-990\n' > "$LAB/src/dropped.py"  # srs-ignore: a fixture
rule "FR-CHK-210 leaves an unknown annotation to FR-CHK-080" 1 \
     "annotation references unknown requirement FR-CORE-990"
silent "FR-CHK-210 does not call a claiming file unclaimed" 1 \
       "dropped.py — no requirement names"
rm -f "$LAB/src/dropped.py" "$LAB/src/app.py" "$LAB/t/probe.py"

# The other end of the same line, and the one the rule was written around:
# a file a live requirement names is FR-CHK-200's business however bare it
# is. Saying "no requirement names this file" of a file a requirement names
# would be the doubled finding again, and this half of it false. Worth a
# fixture of its own because the state is not exotic — it is every project's
# before its annotations are written, and was this repository's for 174
# pairs until ADR-0014. It runs after the clean-up above: the fixture before
# it leaves an unresolvable annotation behind, which makes the checker exit
# 1 over something this one is not about.
printf 'x = 1\n' > "$LAB/src/named.py"
spec < <(block FR-CORE-010 "Names a file that stays bare" \
               "$(printf '%s' "${META/status: deferred/status: implemented}" \
                  | sed 's|^code: \[\]$|code: [src/named.py]|')" \
               'The system **shall** act.')
rule "FR-CHK-210 leaves a named file to FR-CHK-200" 0 \
     "FR-CORE-010 names src/named.py in code and the file does not carry"
silent "FR-CHK-210 does not call a named file unclaimed" 0 \
       "src/named.py — no requirement names this file"
rm -f "$LAB/src/named.py"

# srs-end: FR-CHK-230
# --- verifies: FR-CHK-270, FR-CHK-280 — an end marker that ends nothing is a
# --- warning; a block no end marker ends is said without failing, unless the
# --- project raises it. The fixture's annotations and markers are assembled
# --- from parts in the lab, so this suite carries none of them itself.
spec < <(block FR-CORE-010 "Realized in two places" \
               "$(printf '%s' "$REALIZED" | sed 's|^code: \[src/app.py\]$|code: [src/app.py, src/nest.py]|')" \
               'The system **shall** act.')
# The lab's src/app.py is put back as it was at the end: the fixtures after
# this one read it.
KEEP_APP=$(mktemp); [ -f "$LAB/src/app.py" ] && cp "$LAB/src/app.py" "$KEEP_APP" || rm -f "$KEEP_APP"
A='# impl''ements: '; V='# veri''fies: '; E='# srs''-end: '
{ printf '%sFR-CORE-010\n' "$A"; printf 'def act():\n    return 1\n'; printf '%sFR-CORE-010\n' "$E"; } > "$LAB/src/app.py"
{ printf '%sFR-CORE-010\n' "$A"; printf 'class Outer:\n'
  printf '    %sFR-CORE-010\n' "$A"; printf '    def inner(self):\n        return 2\n'; printf '    %sFR-CORE-010\n' "$E"
  printf '    limit = 3  %sFR-CORE-010\n' "$A"
  printf '%sFR-CORE-010\n' "$E"; } > "$LAB/src/nest.py"
silent "FR-CHK-270 quiet when every marker ends a block, one inside another" 0 "ends nothing"
silent "FR-CHK-280 quiet when every block is ended" 0 "no \`srs-end:\` ends"

# A marker naming a requirement nothing above opened: a typo in the number.
printf '%sFR-CORE-011\n' "$E" >> "$LAB/src/app.py"
rule "FR-CHK-270 names the marker that ends nothing" 0 \
     "src/app.py:5 — \`srs""-end: FR-CORE-011\` ends nothing"
as_warning "FR-CHK-270" "srs""-end: FR-CORE-011\` ends nothing"
rule "FR-CHK-270 strict fails" 1 "treated as errors" --strict
# A second marker for a block already ended ends nothing either.
{ printf '%sFR-CORE-010\n' "$A"; printf 'def act():\n    return 1\n'; printf '%sFR-CORE-010\n' "$E"; printf '%sFR-CORE-010\n' "$E"; } > "$LAB/src/app.py"
rule "FR-CHK-270 a block is ended once" 0 "src/app.py:5 — \`srs""-end: FR-CORE-010\` ends nothing"
# One marker naming both requirements of one block ends it, and nothing is left over.
{ printf '%sFR-CORE-010\n%sFR-CORE-010\n' "$A" "$V"; printf 'def act():\n    return 1\n'; printf '%sFR-CORE-010, FR-CORE-010\n' "$E"; } > "$LAB/src/app.py"
silent "FR-CHK-270 one marker for a whole block" 0 "ends nothing"
# A marker sharing its line with an annotation ends nothing, and the
# annotation on that line still opens its block.
{ printf 'def act():  %sFR-CORE-010  %sFR-CORE-010\n    return 1\n' "$A" "$E"; } > "$LAB/src/app.py"
rule "FR-CHK-270 refuses a marker on an annotation's line" 0 \
     "src/app.py:1 — \`srs""-end: FR-CORE-010\` ends nothing: shares its line with an annotation"
as_warning "FR-CHK-270" "ends nothing: shares its line with an annotation"

# srs-end: FR-CHK-270, FR-CHK-280
# --- verifies: FR-CHK-290 — a block whose region holds nothing but blank
# --- lines, annotations and end markers marks nothing. A comment is content;
# --- a requirement a blank line carries out excuses itself with `exempt`.
{ printf '%sFR-CORE-010\n%sFR-CORE-010\ndef act():\n    return 1\n' "$A" "$E"; } > "$LAB/src/app.py"
rule "FR-CHK-290 a marker on the line after its block" 0 \
     "src/app.py:1 — the block naming FR-CORE-010 marks nothing: its region, lines 1–2"
as_warning "FR-CHK-290" "the block naming FR-CORE-010 marks nothing"
{ printf '%sFR-CORE-010\n\n   \n%sFR-CORE-010\ndef act():\n    return 1\n' "$A" "$E"; } > "$LAB/src/app.py"
rule "FR-CHK-290 only blank lines between" 0 "src/app.py:1 — the block naming FR-CORE-010 marks nothing: its region, lines 1–4"
# Two blocks a blank line apart: the first, with no marker, runs to the second and holds nothing.
{ printf '%sFR-CORE-010\n\n%sFR-CORE-010\ndef act():\n    return 1\n%sFR-CORE-010\n' "$A" "$A" "$E"; } > "$LAB/src/app.py"
rule "FR-CHK-290 a block with no marker and nothing before the next" 0 "src/app.py:1 — the block naming FR-CORE-010 marks nothing: its region, lines 1–2"
# A comment is content, whatever the language writes it with.
{ printf '%sFR-CORE-010\n# Licensed under MIT.\n%sFR-CORE-010\n' "$A" "$E"; } > "$LAB/src/app.py"
silent "FR-CHK-290 a comment is content" 0 "marks nothing"
# An example the grammar is told to skip is a comment too, not an annotation.
{ printf '%sFR-CORE-010\n#   %sFR-CORE-020  -> the code field  srs''-ignore\n%sFR-CORE-010\n' "$A" "$A" "$E"; } > "$LAB/src/app.py"
silent "FR-CHK-290 an example line is content" 0 "marks nothing"
# Where a blank line is what carries a requirement out, the requirement says so.
{ printf '%sFR-CORE-010\n\n%sFR-CORE-010\n' "$A" "$E"; } > "$LAB/src/app.py"
spec < <(block FR-CORE-010 "Carried out by a blank line" \
               "$(printf '%s\nexempt: [annotation-empty]' "$REALIZED")" 'The system **shall** act.')
silent "FR-CHK-290 excused by exempt" 0 "marks nothing"
spec < <(block FR-CORE-010 "Realized in two places" \
               "$(printf '%s' "$REALIZED" | sed 's|^code: \[src/app.py\]$|code: [src/app.py, src/nest.py]|')" \
               'The system **shall** act.')

# A block with no marker: said, at `report`, and --strict does not fail on it.
{ printf '%sFR-CORE-010\n' "$A"; printf 'def act():\n    return 1\n'; } > "$LAB/src/app.py"
rule "FR-CHK-280 names the block no marker ends" 0 \
     "src/app.py:1 — no \`srs-end:\` ends the block naming FR-CORE-010"
grep -q "^note: src/app.py:1 — no \`srs-end:\`" $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-280 — not reported at its default cost"; cat $WORK/srs-rules.log; exit 1; }
# `unlinked` is silenced in these three runs so that the exit is this rule's alone:
# the lab's one requirement links nowhere, and --strict would fail on that whatever
# this rule did.
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"unlinked": "off"}}'
rule "FR-CHK-280 does not fail --strict by default" 0 "no \`srs-end:\` ends" --strict
# A project that raises it gets a warning, and --strict fails; one that silences it hears nothing.
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"unlinked": "off", "annotation-unended": "warn"}}'
rule "FR-CHK-280 raised to warn" 1 "treated as errors" --strict
as_warning "FR-CHK-280" "src/app.py:1 — no \`srs-end:\` ends the block"
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"annotation-unended": "off"}}'
silent "FR-CHK-280 silenced" 0 "no \`srs-end:\` ends"
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"]}'
# An annotation after code marks its line, and a `file` annotation the file:
# neither is a block, and neither wants a marker.
{ printf 'def act():\n    return 1  %sFR-CORE-010\n' "$A"; } > "$LAB/src/app.py"
printf '# file impl''ements: FR-CORE-010\nx = 1\n' > "$LAB/src/nest.py"
silent "FR-CHK-280 spares an annotation after code and a file annotation" 0 "no \`srs-end:\` ends"
rm -f "$LAB/src/nest.py"
if [ -f "$KEEP_APP" ]; then mv "$KEEP_APP" "$LAB/src/app.py"; else rm -f "$LAB/src/app.py"; fi
spec < <(block FR-CORE-010 "Names nothing" "$META" 'The system **shall** act.')

# srs-end: FR-CHK-290
# --- verifies: IF-SPEC-020 — a published rule name keeps its meaning. The names are
# --- written into somebody else's `specs/srs-config.json` and into `exempt`
# --- fields in their requirements, and a renamed one has no retired table to
# --- be found through the way a metadata key does — the checker refuses to
# --- start and lists what it knows. A promise about the future cannot be
# --- tested; what can is the past, listed here so a rename has to walk past
# --- it. Written out rather than read from RULES, which would compare the
# --- tuple with itself and never fail.
( cd "$LAB" && python3 -c "
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
from srs_cli.read import check

published = (
    'unknown-key', 'draft-with-code', 'rests-on-draft', 'rests-on-withdrawn',
    'rests-on-superseded', 'statement-link-unlisted',
    'test-missing', 'unlinked', 'annotation-unknown-area',
    'annotation-superseded', 'annotation-unlisted', 'annotation-unpaired',
    'annotation-absent', 'baseline-without-row', 'file-range',
    'annotation-end-unmatched', 'annotation-unended', 'annotation-empty',
)
gone = [name for name in published if name not in check.RULES]
if gone:
    sys.stderr.write('rule names withdrawn or renamed: %s\n' % ', '.join(gone))
    sys.exit(1)
" ) > $WORK/srs-rules.log 2>&1 || { echo "FAIL IF-SPEC-020 — a published rule name is gone"
                                  cat $WORK/srs-rules.log; exit 1; }
passes=$((passes + 1))

# srs-end: IF-SPEC-020
# --- verifies: IF-CI-020 — the exit codes are what other people's pipelines bind to.
# --- Every fixture above proves 1 and 2 for a specification that was read;
# --- what nothing proved is the two refusals that happen before one ever is.
# The flag is judged before the configuration and before any file, so
# whatever the lab holds at this point is beside the point.
rule "IF-CI-020 unknown flag" 2 "error: unrecognized arguments: --bogus" --bogus

# And a checker started where there is no specification to read. Its own
# directory: the lab above has a specs/ by construction, and the helper
# always runs inside it.
LAB3=$WORK/srs-nospecs
rm -rf "$LAB3"; mkdir -p "$LAB3/srs-dd/tools"
engine_into "$LAB3/srs-dd/tools"
command_into "$LAB3/srs-dd"
rc=0
( cd "$LAB3" && srs-dd/spec check --no-write ) \
    > $WORK/srs-rules.log 2>&1 || rc=$?
test "$rc" -eq 2 || { echo "FAIL IF-CI-020 no specs — exit $rc, expected 2"
                      cat $WORK/srs-rules.log; exit 1; }
grep -qF "specs/ directory not found" $WORK/srs-rules.log \
    || { echo "FAIL IF-CI-020 no specs — wrong message"
         cat $WORK/srs-rules.log; exit 1; }
rm -rf "$LAB3"
passes=$((passes + 2))

# srs-end: IF-CI-020
# --- verifies: FR-CI-080 — the shared assertion reports. `absent` is the
# --- one thing in these suites whose whole job is to fail, so it is the one
# --- thing that has to be watched failing: run in a subshell, because a
# --- working `absent` exits, and this fixture is here to see it do that.
printf 'the needle is here\n' > "$LAB/haystack.txt"
rc=0
( absent "needle" "$LAB/haystack.txt" ) > $WORK/srs-rules.log 2>&1 || rc=$?
test "$rc" -eq 1 || { echo "FAIL FR-CI-080 — absent did not fail on a match"
                      cat $WORK/srs-rules.log; exit 1; }
grep -qF "still contains: needle" $WORK/srs-rules.log \
    || { echo "FAIL FR-CI-080 — absent failed without saying what it found"
         cat $WORK/srs-rules.log; exit 1; }
# And it is silent when the thing really is absent, or every suite using it
# would be red for the wrong reason.
absent "no such string" "$LAB/haystack.txt"
# A pattern beginning with a dash is a pattern, not a flag. The haystack
# holds the literal `-e`, so a working `absent` must fail on it. Without
# `--`, grep reads `-e` as its own flag and takes the path as the pattern,
# then waits on stdin — hence the redirect, which turns what would be a
# hung suite into a wrong answer this can see.
printf -- '-e is in here too\n' >> "$LAB/haystack.txt"
rc=0
( absent "-e" "$LAB/haystack.txt" < /dev/null ) > $WORK/srs-rules.log 2>&1 || rc=$?
test "$rc" -eq 1 || { echo "FAIL FR-CI-080 — a dash-leading pattern was read as a flag"
                      cat $WORK/srs-rules.log; exit 1; }
rm -f "$LAB/haystack.txt"
passes=$((passes + 3))

# srs-end: FR-CI-080
# --- verifies: FR-CI-090 — a suite working on a target leaves this
# --- repository alone. What the target-making suites do about it is a
# --- line clearing the git environment they inherited; this proves that
# --- line is what stands between a target's `git add` and the index the
# --- hook handed down. The suites themselves are compared against that
# --- index where they already run, in tools/ci_selftest.sh — running them
# --- again here would triple the gate to assert what it already asserts.
LAB4=$WORK/srs-gitenv
rm -rf "$LAB4"; mkdir -p "$LAB4/target"
( cd "$LAB4/target" && git init -q . && printf 'x\n' > only-here.txt )
git rev-parse --git-dir >/dev/null 2>&1 \
    || { echo "FAIL FR-CI-090 — not a git repository"; exit 1; }
# A repository is not enough: `git init` writes no index until something is
# staged, and this fixture needs a real one to hand down. Without the guard
# the `cp` below fails under `set -e` and the suite dies saying only
# "No such file or directory" — an assertion that cannot report, which is
# the shape FR-CI-080 exists to forbid.
stand_in="$(git rev-parse --git-dir)/index"
[ -f "$stand_in" ] \
    || { echo "FAIL FR-CI-090 — no index to hand down; stage something first"
         exit 1; }
cp "$stand_in" "$LAB4/index"
cksum < "$LAB4/index" > "$LAB4/before"

# Inherited, as a hook leaves it: the target's file lands in the index it
# was handed. This is the defect, reproduced.
( cd "$LAB4/target" && GIT_INDEX_FILE="$LAB4/index" git add -A ) >/dev/null 2>&1
cksum < "$LAB4/index" > "$LAB4/after"
cmp -s "$LAB4/before" "$LAB4/after" \
    && { echo "FAIL FR-CI-090 — the fixture no longer reproduces the leak"
         exit 1; }

# Cleared, as every target-making suite does before it starts: the same
# command, handed the same index the same way, cannot reach it. The
# variable is set first — this suite cleared it at the top, and an unset of
# something never set protects nothing and could not fail.
cp "$(git rev-parse --git-dir)/index" "$LAB4/index"
cksum < "$LAB4/index" > "$LAB4/before"
( export GIT_INDEX_FILE="$LAB4/index"
  cd "$LAB4/target" \
  && unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY \
  && git add -A ) >/dev/null 2>&1
cksum < "$LAB4/index" > "$LAB4/after"
cmp -s "$LAB4/before" "$LAB4/after" \
    || { echo "FAIL FR-CI-090 — clearing the environment did not protect the index"
         exit 1; }

# And every suite that makes a target carries that line, or the protection
# above is a property of this fixture rather than of the suites.
#
# The list comes out of the requirement's own `code` field. Written out
# here it was nine names while the field held ten, and the tenth —
# `grounds-check` — could have lost its `unset` with this suite green;
# before that `dates-smoke` and `grounds-rules` were the missing ones.
# Nothing else would catch it: tools/ci_selftest.sh compares the index
# around each suite, and without a hook there is no inherited
# GIT_INDEX_FILE for the leak to travel through, which is exactly the run
# CI makes. That file is named by the field too and carries no `unset`,
# and must not: it is the gate that runs the suites, not a suite working
# on a target of its own.
suites=$(python3 - <<'FIELD'
import re
text = open('specs/10-fr-ci.md', encoding='utf-8').read()
block = text[text.index('### FR-CI-090'):]
field = re.search(r'^code: \[(.*?)\]', block, re.M).group(1)
for name in (part.strip() for part in field.split(',')):
    if name.startswith('tests/') and name.endswith('.sh'):
        print(name)
FIELD
)
test -n "$suites" \
    || { echo "FAIL FR-CI-090 — the code field of FR-CI-090 names no suite"
         exit 1; }
for suite in $suites; do
    grep -q "^unset GIT_INDEX_FILE" "$suite" \
        || { echo "FAIL FR-CI-090 — $suite does not clear the environment"
             exit 1; }
done
rm -rf "$LAB4"
passes=$((passes + 3))

# The backdrop itself has to pass — and pass a strict gate, or "valid"
# would mean "valid apart from what we stopped looking at". Two
# requirements, linked, because one on its own is isolated by definition.
spec < <(block FR-CORE-010 "Valid, and points at the other" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-020]}" \
               'The system **shall** act.'
         block FR-CORE-020 "Valid, and pointed at" "$META" \
               'The system **shall** respond.')
rule "the valid specification passes" 0 "Requirements: 2"
rule "and passes a strict gate" 0 "Requirements: 2" --strict

# srs-end: FR-CI-090
# --- verifies: FR-CI-100 — the gate refuses a line nobody had to write
# long, and leaves alone the one that cannot be split.
#
# Run against a target of its own rather than this repository: a fixture
# asserting "the repository passes" proves only that today's repository
# passes, and would keep passing if the rule were deleted.
LAB5=$WORK/srs-width
rm -rf "$LAB5"; mkdir -p "$LAB5/tools" "$LAB5/tests"

# A compound command, wide because somebody wrote it that way.
printf 'x() { :; }\n( cd .. && echo %s && echo %s && echo %s && echo %s )\n' \
    "$(printf 'a%.0s' {1..40})" "$(printf 'b%.0s' {1..40})" \
    "$(printf 'c%.0s' {1..40})" "$(printf 'd%.0s' {1..40})" \
    > "$LAB5/tests/wide.sh"
bash tests/line-width.sh "$LAB5" >/dev/null 2>"$LAB5/err" \
    && { echo "FAIL FR-CI-100 — a splittable 120+ line was accepted"; exit 1; }
grep -q "columns wide" "$LAB5/err" \
    || { echo "FAIL FR-CI-100 — refused without saying the width"; exit 1; }

# The same width, all of it inside one literal: left alone, whatever it is.
rm "$LAB5/tests/wide.sh"
printf "printf '%s'\n" "$(printf 'z%.0s' {1..200})" > "$LAB5/tests/long.sh"
bash tests/line-width.sh "$LAB5" >/dev/null 2>&1 \
    || { echo "FAIL FR-CI-100 — an unsplittable literal was refused"; exit 1; }
rm -rf "$LAB5"
passes=$((passes + 2))

# srs-end: FR-CI-100
# --- verifies: FR-CI-270 — the gate refuses a file that points outside this
# --- repository, and leaves alone what this repository has declared as its
# --- own.
#
# Run against a target of its own, for the reason the case above gives: a
# fixture asserting that this repository passes would keep passing if the
# declaration were emptied.
LAB6=$WORK/srs-points
# The answer is written outside the target: a log left inside it is a file of
# that target on the next call, and the first refusal's own words then point
# outside it.
POINTS=$WORK/srs-points.err
rm -rf "$LAB6"; mkdir -p "$LAB6/docs"
# The target's file is composed, not written out: a fixture holding the
# address it is about would make this file one that points outside, and the
# check reads it like any other.
ELSEWHERE=$(printf 'https://%s/%s/%s' github.com somebody their-app)
printf 'Measured over %s last week.\n' "$ELSEWHERE" > "$LAB6/docs/notes.md"
bash tests/points-outside.sh "$LAB6" >/dev/null 2>"$POINTS" \
    && { echo "FAIL FR-CI-270 — somebody else's project was accepted"; exit 1; }
grep -q "has not declared as one of its own" "$POINTS" \
    || { echo "FAIL FR-CI-270 — refused without saying what the file points at"; exit 1; }
grep -qF "$ELSEWHERE" "$POINTS" \
    || { echo "FAIL FR-CI-270 — the refusal does not name the address it found"; exit 1; }

# The other half of the one obligation: a path into somebody's home
# directory, which is where the machine a file was written on shows through.
HOMEWARDS=$(printf '/%s/%s/work/their-app/specs' Users somebody)
printf 'read out of %s\n' "$HOMEWARDS" > "$LAB6/docs/notes.md"
bash tests/points-outside.sh "$LAB6" >/dev/null 2>"$POINTS" \
    && { echo "FAIL FR-CI-270 — a path into a home directory was accepted"; exit 1; }
grep -qF "$HOMEWARDS" "$POINTS" \
    || { echo "FAIL FR-CI-270 — the refusal does not name the path it found"; exit 1; }

# The same shape at an address this repository declares as its own, which is
# what keeps the check from being a ban on addresses.
printf 'see https://github.com/CRELLIA-S-L/srs-dd/blob/main/README.md\n' > "$LAB6/docs/notes.md"
bash tests/points-outside.sh "$LAB6" >/dev/null 2>&1 \
    || { echo "FAIL FR-CI-270 — an address this repository declares was refused"; exit 1; }
rm -rf "$LAB6"
passes=$((passes + 3))

# srs-end: FR-CI-270
# --- verifies: FR-CHK-220 — the one rule that reads history meets a
# --- checkout that is not a repository. The lab has no .git, so the only
# --- thing needed is the log the rule reads first; without it the rule
# --- returns before git is asked at all, which is why the other fixtures
# --- never see this note.
# Two linked requirements, so the run is clean and --strict below has
# nothing but the note to react to.
spec < <(block FR-CORE-010 "A requirement" "$META" 'The system **shall** act.'
         block FR-CORE-020 "What it rests on" \
               "${META/depends_on: \[\]/depends_on: [FR-CORE-010]}" \
               'The system **shall** rest.')
printf '# Baselines\n\n| Version | Date | Tag | What changed |\n|---|---|---|---|\n' \
    > "$LAB/specs/92-baselines.md"
rule "FR-CHK-220 unreadable history is said to be unread" 0 \
     "no readable history"

# A note and not a warning: --strict must not fail for want of git, which
# this framework does not require of a project.
( cd "$LAB" && srs-dd/spec check --no-write --strict ) \
    > $WORK/srs-rules-nogit.log 2>&1
grep -q "no readable history" $WORK/srs-rules-nogit.log \
    || { echo "FAIL FR-CHK-220 — --strict lost the note"; exit 1; }
absent "strict mode" $WORK/srs-rules-nogit.log

# The other half of the same rule, and the half nothing proved: git answers,
# there are no tags, so there is nothing to say. Told apart from the note
# above only by how git exits, which is why the note being made
# unconditional would leave every fixture in this file green.
#
# Runs before the log below is taken away: without specs/92-baselines.md the
# rule returns before git is asked at all, and the fixture would pass for a
# reason that has nothing to do with what it asserts.
( cd "$LAB" && git init -q . ) > /dev/null 2>&1
silent "FR-CHK-220 a repository with no tags stays silent" 0 \
       "no readable history"

# srs-end: FR-CHK-220
# --- verifies: FR-CHK-130 — a log that is not there has a row for nothing,
# --- which is the condition this rule reports, satisfied for every tag at
# --- once. It used to return before git was asked, so the most complete form
# --- of the defect was the one form answered with silence. Runs here because
# --- it is the one point where git still answers and the log can be taken
# --- away; the tag needs a commit under it, or HEAD does not resolve.
rm -f "$LAB/specs/92-baselines.md"
( cd "$LAB" && git add -A \
  && git -c user.email=ci@example.com -c user.name=CI commit -qm base \
  && git tag spec/v0.1.0 ) > /dev/null 2>&1 \
    || { echo "FAIL FR-CHK-130 — could not put a commit and a tag in the lab,"
         echo "so the rule below would be asserted against no tag"; exit 1; }
rule "FR-CHK-130 a tag with no log at all" 0 \
     "no row for baseline tag spec/v0.1.0"
rule "FR-CHK-130 and it fails a strict gate" 1 "treated as errors" --strict
rm -rf "$LAB/.git"

rm -f "$LAB/specs/92-baselines.md"
passes=$((passes + 2))

# srs-end: FR-CHK-130
# --- verifies: INV-SPEC-080 — a number widens, and nothing is renamed: three
# --- digits or more, no leading zero beyond the third. FR-CORE-1000 is an
# --- identifier and FR-CORE-0100 is not; the two link so that neither is
# --- isolated and the run judges the grammar alone.
config "{$BASE}"
WIDE='status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-020]'
spec < <(block FR-CORE-1000 "The thousandth" "$WIDE" 'The system **shall** go on.'
         block FR-CORE-020 "The partner" "$PARTNER" 'The system **shall** respond.')
silent "INV-SPEC-080 four digits accepted" 0 "identifier does not match"
spec < <(block FR-CORE-0100 "A leading zero" "$WIDE" 'The system **shall** not be.'
         block FR-CORE-020 "The partner" "$PARTNER" 'The system **shall** respond.')
rule "INV-SPEC-080 leading zero refused" 1 "identifier does not match"
# An annotation reaches a wide number too, and stops at the digit boundary:
# `FR-CORE-1000` annotated is not `FR-CORE-100` with a stray digit.
spec < <(block FR-CORE-1000 "The thousandth" "$WIDE" 'The system **shall** go on.'
         block FR-CORE-020 "The partner" "$PARTNER" 'The system **shall** respond.')
printf '# implements: FR-CORE-1000\n' > "$LAB/src/wide.py"    # srs-ignore
python3 - "$LAB" <<'PY' || { echo "FAIL INV-SPEC-080 — the annotation grammar did not read a wide number whole"; exit 1; }
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(sys.argv[1], "srs-dd", "tools"))
from srs_cli.read import check
found = check.Annotated(os.path.join(sys.argv[1], "src/wide.py")).annotations()
assert found == [(1, "implements", "FR-CORE-1000")], found
PY
rm -f "$LAB/src/wide.py"
passes=$((passes + 1))

# srs-end: INV-SPEC-080
# --- verifies: INV-SPEC-090 — identifiers are ordered by their number wherever
# --- a tool orders them: in the matrix FR-CORE-1000 follows FR-CORE-990 and
# --- not FR-CORE-100, in the table, in the incoming links and in the
# --- coverage list. The one-line-per-row grep is what a review tool reads.
printf 'x = 1\n' > "$LAB/src/a.py"
spec < <(block FR-CORE-100 "Hundred" "$PARTNER" 'The system **shall** a.'
         block FR-CORE-1000 "Thousand" 'status: implemented
verification: T
created: 2026-01-05
depends_on: [FR-CORE-100]
code: [src/a.py]' 'The system **shall** b.'
         block FR-CORE-990 "Nine ninety" 'status: implemented
verification: T
created: 2026-01-05
depends_on: [FR-CORE-100]
code: [src/a.py]' 'The system **shall** c.')
( cd "$LAB" && srs-dd/spec check ) > $WORK/srs-rules.log 2>&1 \
    || { echo "FAIL INV-SPEC-090 — the fixture does not pass the checker"; cat $WORK/srs-rules.log; exit 1; }
python3 - "$LAB/specs/90-traceability.md" <<'PY' || { echo "FAIL INV-SPEC-090 — the matrix orders identifiers as strings"; exit 1; }
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
rows = re.findall(r"^\| \*\*(FR-CORE-\d+)\*\* ", text, re.M)
assert rows[:3] == ["FR-CORE-100", "FR-CORE-990", "FR-CORE-1000"], rows
incoming = re.search(r"\| \*\*FR-CORE-100\*\* \| (.*?) \|", text).group(1)
assert incoming == "FR-CORE-990 (depends_on), FR-CORE-1000 (depends_on)", incoming
untested = re.findall(r"^- \*\*(FR-CORE-\d+)\*\*", text, re.M)
assert untested == ["FR-CORE-990", "FR-CORE-1000"], untested
PY
rm -f "$LAB/src/a.py"
passes=$((passes + 1))

# srs-end: INV-SPEC-090
# --- verifies: FR-CHK-250 — an area is read from a file or a directory alike:
# --- requirements under specs/10-fr-core/ at any depth are the area's, a
# --- README.md inside is not read, and the listing names each file.
rm -f "$LAB/specs/10-fr-core.md"
mkdir -p "$LAB/specs/10-fr-core/deeper"
{ printf '# Core — the first thousand\n\n'
  block FR-CORE-010 "In the first file" "$PARTNER" 'The system **shall** a.'; } > "$LAB/specs/10-fr-core/000-999.md"
{ printf '# Core — the second thousand\n\n'
  block FR-CORE-1000 "In the second file" 'status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]' 'The system **shall** b.'; } > "$LAB/specs/10-fr-core/1000-1999.md"
{ printf '# Core — deeper\n\n'
  block FR-CORE-020 "Deeper still" 'status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]' 'The system **shall** c.'; } > "$LAB/specs/10-fr-core/deeper/notes.md"
{ printf '# About this directory\n\n'
  block FR-CORE-030 "Must not be read" "$PARTNER" 'The system **shall** hide.'; } > "$LAB/specs/10-fr-core/README.md"
( cd "$LAB" && srs-dd/spec check ) > $WORK/srs-rules.log 2>&1 \
    || { echo "FAIL FR-CHK-250 — a directory area does not pass the checker"; cat $WORK/srs-rules.log; exit 1; }
grep -q "Requirements: 3\." $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-250 — a directory area was not read as three requirements"; cat $WORK/srs-rules.log; exit 1; }
grep -q "FR-CORE-030" "$LAB/specs/90-traceability.md" \
    && { echo "FAIL FR-CHK-250 — a README.md inside the area was read as requirements"; exit 1; }
# Each of the three files holds one requirement and the README.md holds a
# fourth: the count above and its absence are what say every file under the
# area was read and that one was not. Which file each was read from is no
# reading's to answer — a record is reached by its identifier (IF-VIEW-010).
passes=$((passes + 1))

# srs-end: FR-CHK-250
# --- verifies: FR-CHK-260 — a number outside its file's range is a warning
# --- named file-range, saying where the number belongs. Three fixtures: the
# --- plain file's first number past 999 (the move is in the message), a
# --- range-named file holding a number outside its range, and a file whose
# --- name is no range, which is bound by nothing. Then the rule turned off.
rm -rf "$LAB/specs/10-fr-core"
spec < <(block FR-CORE-1000 "Past the thousand" "$WIDE" 'The system **shall** go on.'
         block FR-CORE-020 "The partner" "$PARTNER" 'The system **shall** respond.')
rule "FR-CHK-260 plain file past 999" 0 "FR-CORE-1000 is past the thousand this file holds; move the file whole to specs/10-fr-core/000-999.md and open 1000-1999.md there"
rule "FR-CHK-260 fails a strict gate" 1 "treated as errors" --strict
rm -f "$LAB/specs/10-fr-core.md"
mkdir -p "$LAB/specs/10-fr-core"
{ printf '# Core\n\n'; block FR-CORE-020 "Filed in the wrong thousand" "$PARTNER" 'The system **shall** a.'
  block FR-CORE-1000 "Filed right" "$WIDE" 'The system **shall** b.'; } > "$LAB/specs/10-fr-core/1000-1999.md"
rule "FR-CHK-260 named file, wrong number" 0 "FR-CORE-020 is outside the range this file's name states (1000-1999); it belongs in 000-999.md beside it"
silent "FR-CHK-260 named file, right number, says nothing of it" 0 "FR-CORE-1000 is"
rm -rf "$LAB/specs/10-fr-core"; mkdir -p "$LAB/specs/10-fr-core"
{ printf '# Core — by subject\n\n'; block FR-CORE-020 "Any number" "$PARTNER" 'The system **shall** a.'
  block FR-CORE-1000 "Any number too" "$WIDE" 'The system **shall** b.'; } > "$LAB/specs/10-fr-core/storage.md"
silent "FR-CHK-260 a file named by subject is bound by nothing" 0 "FR-CORE-1000 is"
rm -rf "$LAB/specs/10-fr-core"
spec < <(block FR-CORE-1000 "Past the thousand" "$WIDE" 'The system **shall** go on.'
         block FR-CORE-020 "The partner" "$PARTNER" 'The system **shall** respond.')
config "{$BASE, \"rules\": {\"file-range\": \"off\"}}"
silent "FR-CHK-260 turned off says nothing" 0 "FR-CORE-1000 is"
config "{$BASE}"
# A folder of any name that groups areas for a reader: the area's single
# file in it holds the first thousand as it would directly under specs/,
# and a piece named by subject beside it is bound by nothing still.
AREAS2='"areas": {"CORE": {}, "MAP_ILAND": {}}, "code_roots": ["src"], "test_roots": ["t"]'
config "{$AREAS2}"
spec < <(block FR-CORE-010 "The partner" "$PARTNER" 'The system **shall** respond.')
MAPWIDE='status: deferred
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]'
mkdir -p "$LAB/specs/MAPS"
{ printf '# Map — iland\n\n'; block FR-MAP_ILAND-1000 "Past the thousand" "$MAPWIDE" 'The map **shall** go on.'; } \
    > "$LAB/specs/MAPS/10-fr-map_iland.md"
rule "FR-CHK-260 a file in a folder holds the first thousand" 0 "FR-MAP_ILAND-1000 is past the thousand this file holds; move the file whole to specs/MAPS/10-fr-map_iland/000-999.md and open 1000-1999.md there"
mv "$LAB/specs/MAPS/10-fr-map_iland.md" "$LAB/specs/MAPS/iland-by-subject.md"
silent "FR-CHK-260 a piece named by subject in a folder is bound by nothing" 0 "FR-MAP_ILAND-1000 is"
rm -rf "$LAB/specs/MAPS"
config "{$BASE}"

# srs-end: FR-CHK-260
# --- verifies: IF-SPEC-040 — an area's name joins its words with single
# --- underscores, read by one grammar everywhere the checker reads one: the
# --- configuration takes it, a heading carrying it is a requirement, and an
# --- annotation and an end marker naming it are read; a heading whose area
# --- nobody declared is refused by name, never read past as prose.
config "{$AREAS2}"
rm -f "$LAB/src/"*
spec < <(block FR-CORE-010 "The partner" "$PARTNER" 'The system **shall** respond.')
mkdir -p "$LAB/specs/MAPS"
{ printf '# Map — iland\n\n'; block FR-MAP_ILAND-010 "An area of two words" 'status: implemented
verification: I
created: 2026-01-05
depends_on: [FR-CORE-010]
code: [src/map.py]' 'The map **shall** hold an island.'; } > "$LAB/specs/MAPS/10-fr-map_iland.md"
printf '# implements: FR-MAP_ILAND-010\nISLAND = 1\n# srs-end: FR-MAP_ILAND-010\n' > "$LAB/src/map.py"  # srs-ignore: a fixture
silent "IF-SPEC-040 a two-word area is a requirement" 0 "identifier does not match"
silent "IF-SPEC-040 its annotation is read" 0 "does not carry"
silent "IF-SPEC-040 its end marker is read" 0 "ends nothing"
( cd "$LAB" && srs-dd/spec check --no-write ) > $WORK/srs-rules.log 2>&1 || true
grep -q "Requirements: 2\." $WORK/srs-rules.log \
    || { echo "FAIL IF-SPEC-040 — the requirement in the area of two words was not counted"; cat $WORK/srs-rules.log; exit 1; }
passes=$((passes + 1))
{ printf '# Map — other\n\n'; block FR-MAP_OTHER-010 "Nobody declared it" "$MAPWIDE" 'The map **shall** be other.'; } \
    > "$LAB/specs/MAPS/10-fr-map_other.md"
rule "IF-SPEC-040 an undeclared two-word area is refused by name" 1 "specs/MAPS/10-fr-map_other.md:3 — identifier does not match"
rm -rf "$LAB/specs/MAPS" "$LAB/src/map.py"
for bad in MAP_ _MAP MAP__ILAND map_iland MAP-ILAND; do
    config "{\"areas\": {\"CORE\": {}, \"$bad\": {}}}"
    rule "IF-SPEC-040 config refuses $bad" 2 "its words joined by single underscores"
done
config "{$BASE}"

# srs-end: IF-SPEC-040
# --- verifies: FR-CHK-310 — a requirement a decision names exists.
# The field is read where `IF-SPEC-030` says it stands, in either of the two
# places, and the prose of a record is not the field: both halves are asserted
# here, since a net over the whole record passes this suite's first fixture and
# would report every identifier a record quotes as an example.
mkdir -p "$LAB/specs/adr"
spec < <(block FR-CORE-010 "First" "$META" 'The system **shall** act.')

cat > "$LAB/specs/adr/0001-the-bullet.md" <<'ADR'
# ADR-0001 — A decision whose head is a bullet

- **Status:** accepted
- **Related requirements:** FR-CORE-010, FR-CORE-990

Weighed against the shape `FR-CORE-980` describes, which is prose and not the field.
ADR
rule "FR-CHK-310 bullet" 0 "ADR-0001 names FR-CORE-990, which the specification does not carry"
as_warning "FR-CHK-310 is a warning" "names FR-CORE-990"
silent "FR-CHK-310 prose is not the field" 0 "FR-CORE-980"

cat > "$LAB/specs/adr/0002-the-front-matter.md" <<'ADR'
---
status: accepted
related_requirements: FR-CORE-010, FR-CORE-970
---

# ADR-0002 — A decision whose head is a front matter
ADR
rule "FR-CHK-310 front matter" 0 "ADR-0002 names FR-CORE-970, which the specification does not carry"

# A file under adr/ with no such heading is no decision, so the template's own
# placeholder is read as nothing; and a decision naming none names none.
rm -f "$LAB/specs/adr/0001-the-bullet.md" "$LAB/specs/adr/0002-the-front-matter.md"
cat > "$LAB/specs/adr/template.md" <<'ADR'
# ADR-NNNN — <Title>

- **Related requirements:** FR-CORE-960, …
ADR
cat > "$LAB/specs/adr/0003-names-none.md" <<'ADR'
# ADR-0003 — A decision that names no requirement

- **Status:** accepted
ADR
silent "FR-CHK-310 a template is no decision" 0 "FR-CORE-960"
silent "FR-CHK-310 naming none is silent" 0 "ADR-0003"
rm -rf "$LAB/specs/adr"

# srs-end: FR-CHK-310
# verifies: FR-CHK-360, IF-SPEC-070
# The second kind of record this specification holds, one fixture per way a
# question can be wrong, and two for the silences that matter: a question with
# nothing wrong, and an entry that is not a question at all — which is what the
# document of every project installed before this shape held.
spec < <(block FR-CORE-010 "A thing" "$META" 'The system **shall** do the thing.')
question() {
    { printf '# Open issues\n\n'; cat; } > "$LAB/specs/91-open-issues.md"
}
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: pondering
about: [FR-CORE-010]
settled_by: []
created: 2026-11-16
```

**Decision needed.** Decide it.
MD
rule "question-key (a status the format does not allow)" 0 \
     "Q-010 status 'pondering' is not one of open/settled/withdrawn"
as_warning "question-key" "is not one of open/settled/withdrawn"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: open
about: []
settled_by: []
```

**Decision needed.** Decide it.
MD
rule "question-key (a required key absent)" 0 "Q-010 carries no created"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: settled
about: []
settled_by: []
created: 2026-11-16
```

**Decision needed.** Decided.
MD
rule "question-key (settled and naming nothing that settled it)" 0 \
     "Q-010 is settled and names nothing in settled_by"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: open
about: [FR-CORE-990, FR-NOPE-010]
settled_by: []
created: 2026-11-16
```

**Decision needed.** Decide it.
MD
rule "question-unknown-record (a requirement the specification does not carry)" 0 \
     "Q-010 names FR-CORE-990 in about, which the specification does not carry"
rule "question-unknown-record (an area this project never declared)" 0 \
     "Q-010 names FR-NOPE-010 in about, which the specification does not carry"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: settled
about: []
settled_by: [ADR-9999]
created: 2026-11-16
```

**Decision needed.** Decided.
MD
rule "question-unknown-record (a decision this project does not record)" 0 \
     "Q-010 names ADR-9999 in settled_by, which this project records no decision under"

# A decision whose file is named by its number alone is recorded all the same:
# the heading is the record's name, the file name is a convention, and a log
# written across releases holds both shapes side by side (ADR-0136).
mkdir -p "$LAB/specs/adr"
cat > "$LAB/specs/adr/ADR-0007.md" <<'ADR'
# ADR-0007 — The thing was decided

- **Status:** accepted
ADR
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: settled
about: []
settled_by: [ADR-0007]
created: 2026-11-16
```

**Decision needed.** Decided.
MD
silent "question-unknown-record (a decision whose file is named by its number alone)" 0 \
       "Q-010 names ADR-0007 in settled_by"
rm -rf "$LAB/specs/adr"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: open
about: []
settled_by: []
created: 2026-11-16
pondered_since: 2026-01-01
```

**Decision needed.** Decide it.
MD
rule "unknown-key (a key a question's format does not name)" 0 \
     "Q-010 carries an unknown key 'pondered_since'"
question <<'MD'
## Q-010 — Whether the thing is the right thing

```yaml
status: open
about: [FR-CORE-010]
settled_by: []
created: 2026-11-16
```

**Decision needed.** Decide it.
MD
silent "a question with nothing wrong" 0 "Q-010"
question <<'MD'
## The thing may be the wrong thing

**Found:** by somebody.

**Decision needed:** decide it.
MD
silent "an entry that is no question at all" 0 "question"
# srs-end: FR-CHK-360, IF-SPEC-070

# --- verifies: FR-CHK-370 — a measurement recorded against a requirement a
# --- suite asserts. Nothing read that document before this rule, so three
# --- such rows of this repository's own table stood through two releases.
HELD=$LAB/specs/50-verification.md
measured() { { printf '# Verification\n\n## Recorded measurements\n\n| Requirement | Measurement | Date |\n|---|---|---|\n'; cat; printf '\nNewest first.\n'; } > "$HELD"; }
TESTED='status: implemented
verification: T
created: 2026-01-05
code: [src/app.py]
tests: [t/app_test.py]'
printf '# file impl''ements: FR-CORE-010\nx = 1\n' > "$LAB/src/app.py"
printf '# file veri''fies: FR-CORE-010\nx = 1\n' > "$LAB/t/app_test.py"
spec < <(block FR-CORE-010 "Asserted by a suite" "$TESTED" 'The system **shall** act.')
measured <<'MD'
| FR-CORE-010 | 2 min 13 s at 8, so the width plateaus near 8 | 2026-11-27 |
| FR-CORE-010 | 2 min 11.66 s at the width the machine reads | 2026-11-27 |
MD
rule "FR-CHK-370 names the requirement and how many rows" 0 \
     "FR-CORE-010 is verified by test and the recorded measurements hold 2 rows of it"
grep -q "^note: .*FR-CORE-010 is verified by test and the recorded measurements" $WORK/srs-rules.log \
    || { echo "FAIL FR-CHK-370 — not reported at its default cost"; cat $WORK/srs-rules.log; exit 1; }
# `unlinked` is silenced in the three runs below so that the exit is this
# rule's alone: the lab's one requirement links nowhere, and --strict would
# fail on that whatever this rule did.
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"unlinked": "off"}}'
rule "FR-CHK-370 does not fail --strict by default" 0 "the recorded measurements hold 2 rows" --strict
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"unlinked": "off", "measurement-asserted": "warn"}}'
rule "FR-CHK-370 raised to warn" 1 "treated as errors" --strict
as_warning "FR-CHK-370" "the recorded measurements hold 2 rows of it"
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"], "rules": {"measurement-asserted": "off"}}'
silent "FR-CHK-370 silenced" 0 "the recorded measurements hold"
config '{"areas": {"CORE": {}}, "code_roots": ["src"], "test_roots": ["t"], "code_extensions": [".py"]}'
# A requirement verified otherwise: its rows are the evidence of that, and
# the table is where the article says they go.
spec < <(block FR-CORE-010 "Verified by inspection" "$META" 'The system **shall** act.')
silent "FR-CHK-370 spares a requirement verified otherwise" 0 "the recorded measurements hold"
# A row of a requirement the specification does not carry is another rule's,
# and this one says nothing about it.
measured <<'MD'
| FR-CORE-404 | something nobody can resolve | 2026-11-27 |
MD
silent "FR-CHK-370 says nothing of a row it cannot resolve" 0 "the recorded measurements hold"
# A document that keeps no such table: the words of its headings are the
# project's, and a table nobody wrote is not a finding.
spec < <(block FR-CORE-010 "Asserted by a suite" "$TESTED" 'The system **shall** act.')
{ printf '# Verification\n\n| Method | Meaning here |\n|---|---|\n| `T` | a suite |\n'; } > "$HELD"
silent "FR-CHK-370 is silent where the document holds no such table" 0 "the recorded measurements hold"
# A project with no such document hears nothing at all. The record goes back
# to the one naming no file first, because the two files go with the document.
spec < <(block FR-CORE-010 "Verified by inspection" "$META" 'The system **shall** act.')
rm -f "$HELD" "$LAB/src/app.py" "$LAB/t/app_test.py"
silent "FR-CHK-370 is silent where there is no verification document" 0 "the recorded measurements hold"
# srs-end: FR-CHK-370

# verifies: IF-CI-020
# The fourth way the checker cannot run: the record shape is not in the
# package beside it, as a copy by hand leaves it. Exit 2 and the file named,
# not a traceback.
NOPARSE=$WORK/srs-no-parser
rm -rf "$NOPARSE"; mkdir -p "$NOPARSE/srs-dd/tools" "$NOPARSE/specs"
engine_into "$NOPARSE/srs-dd/tools"
command_into "$NOPARSE/srs-dd"
rm -f "$NOPARSE/srs-dd/tools/srs_cli/read/parse.py"
rc=0; ( cd "$NOPARSE" && srs-dd/spec check --no-write ) > $WORK/srs-noparse.log 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "FAIL IF-CI-020 — without its parser the checker exited $rc, expected 2"; cat $WORK/srs-noparse.log; exit 1; }
grep -qF "srs-dd/tools/srs_cli/read/parse.py: missing" $WORK/srs-noparse.log \
    || { echo "FAIL IF-CI-020 — the refusal does not name the missing parser"; cat $WORK/srs-noparse.log; exit 1; }
grep -q "Traceback" $WORK/srs-noparse.log \
    && { echo "FAIL IF-CI-020 — a missing parser crashed the checker"; exit 1; }
rm -rf "$NOPARSE"
passes=$((passes + 1))

echo "checker-rules: $passes fixtures pass"
# srs-end: IF-CI-020
