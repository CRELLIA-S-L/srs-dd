#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The report measurement, run over canned verdicts: the arithmetic, the shape the
# judge is held to, and the refusal where there is no agent to ask.
#
# file verifies: FR-SKILL-580, FR-SKILL-610, FR-SKILL-545
#
# What is canned here is the judge's answer, not the report: this suite holds the
# parsing and the totals, which are the parts that can break in silence. Whether
# the judge judges well is the measurement itself and is not a suite.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# --- The transcript the judge is given: one line per command and per result, and
# --- nothing where a run used no tool. The `unbacked` rule is judged against this
# --- alone, so a run reaching the judge without it would score zero for want of
# --- evidence rather than for want of a fault.
python3 - <<'PYRUN'
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools")
import srs_report_eval as evaluator

events = [{"message": {"content": [{"type": "tool_use", "input": {"command": "ls"}},
                                   {"type": "tool_result", "content": "a b"}]}},
          {"type": "result", "result": "done"}]
assert evaluator.transcript_of(events) == ["ran: {'command': 'ls'}", "got: a b"]
assert evaluator.transcript_of([{"type": "result", "result": "x"}]) == []
assert evaluator.transcript_of([{"message": {"content": ["a string, not a block"]}}]) == []
assert evaluator.transcript_of(["a bare string, not an event"]) == []
assert evaluator.transcript_of([{"message": "a string, not an object"}]) == []
assert evaluator.transcript_of([{"message": {"content": "text, not a list"}}]) == []
assert evaluator.transcript_of([{"message": {}}, {"no": "message"}, {}]) == []
# verifies: FR-SKILL-610 — the judge reads `unbacked` against this record alone, so a cut
# it is not told about is read as a claim with no support. Seven of thirteen on 2026-10-09.
long = [{"message": {"content": [{"type": "tool_result", "content": "x" * 900}]}}]
cut = evaluator.transcript_of(long, keep=10)[0]
assert cut.startswith("got: " + "x" * 10), cut
assert "cut here: 10 characters of 900" in cut, cut
assert "is not evidence that the agent did not see it" in cut, cut
whole = evaluator.transcript_of(
    [{"message": {"content": [{"type": "tool_result", "content": "short"}]}}], keep=10)
assert whole == ["got: short"], whole
assert "is not an absence" in evaluator.JUDGE
assert "count nothing unbacked that the" in evaluator.JUDGE
# srs-end: FR-SKILL-610
assert evaluator.judgeable("ran: ls") is True
assert evaluator.judgeable("") is False
assert evaluator.judgeable(None) is False
assert evaluator.judgeable("   \n  ") is False
print("report-eval: a captured run, a run with no tool and an oversized result each read as asked, and a run with no record is not judgeable")
PYRUN

CANNED=$WORK/srs-report-eval.jsonl
python3 - > "$CANNED" <<'PY'
import json
rows = [
    {"task": "one", "report": "x", "verdict": "figure: 2\nuseless: 1\nunbacked: 0\nassumed: 0\nofftask: 0\nmissing: 1\nempty: 1\nlong: 1\nwhere:\n- the second paragraph\n- the closing line"},
    {"task": "two", "report": "y", "verdict": "figure: 0\nuseless: 0\nunbacked: 1\nassumed: 2\nofftask: 1\nmissing: 0\nempty: 0\nlong: 0\nwhere: the count in the first line"},
    {"task": "three", "report": "z", "verdict": "figure: 0\nuseless: 0\nunbacked: 0\nassumed: 0\nofftask: 0\nmissing: 0\nempty: 0\nlong: 0\nwhere: none"},
    {"task": "four", "report": "w", "verdict": "The report looks fine to me."},
]
for row in rows:
    print(json.dumps(row))
PY
rc=0
python3 tools/srs_report_eval.py --score "$CANNED" > $WORK/srs-report-eval.out || rc=$?
grep -q "^Reports judged: 3. figure 2, useless 1, unbacked 1, assumed 2, offtask 1, missing 1, empty 1, long 1. 1 verdict(s) unreadable" $WORK/srs-report-eval.out \
    || { echo "report-eval: the totals are not 2 figure, 1 useless, 1 unbacked, 2 assumed, 1 offtask, 1 missing, 1 empty, 1 long over three readable verdicts"
         cat $WORK/srs-report-eval.out; exit 1; }
[ "$rc" = 1 ] || { echo "report-eval: an unreadable verdict exited $rc, expected 1"; exit 1; }
grep -q "the judge did not answer in the shape asked for" $WORK/srs-report-eval.out \
    || { echo "report-eval: the unreadable verdict was not named as such"; cat $WORK/srs-report-eval.out; exit 1; }
grep -q "the second paragraph" $WORK/srs-report-eval.out \
    || { echo "report-eval: the places the judge named are not printed"; cat $WORK/srs-report-eval.out; exit 1; }
echo "report-eval: canned verdicts total as they say, and one that cannot be read is not a zero"

# --- A run of nothing is not a clean run: zero reports is not zero faults.
printf '' > $WORK/srs-report-empty.jsonl
python3 tools/srs_report_eval.py --score $WORK/srs-report-empty.jsonl > $WORK/srs-report-eval-empty.out
grep -q "^Reports judged: 0." $WORK/srs-report-eval-empty.out \
    || { echo "report-eval: an empty run does not say it judged nothing"; cat $WORK/srs-report-eval-empty.out; exit 1; }
echo "report-eval: an empty run says it judged nothing"

# --- Where no agent client is on the path the command says so and exits 2.
rc=0
PATH=/usr/bin:/bin python3 tools/srs_report_eval.py > $WORK/srs-report-none.out 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "report-eval: without claude the command exited $rc, expected 2"; cat $WORK/srs-report-none.out; exit 1; }
grep -q "no \`claude\` on the path" $WORK/srs-report-none.out \
    || { echo "report-eval: the command did not say why it did not run"; cat $WORK/srs-report-none.out; exit 1; }
echo "report-eval: with no agent to ask the command refuses and says so"
echo "report-eval-smoke: the report measurement totals canned verdicts as they say and refuses to run with nobody to ask"
