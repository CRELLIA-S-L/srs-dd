#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# tools/srs_proc_eval.py reads every shipped scenario and holds its
# expectations to the specification as it stands, accounts the tokens of a
# run from the per-turn usage the client reports, scores the checks off the
# trace exactly, refuses a malformed scenario before anything runs, and
# stops where there is no agent to ask. The suite asks nobody: the live run
# is a measurement for whoever changes a procedure, never a gate.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# file verifies: FR-SKILL-310
# --- Every shipped scenario parses, names a procedure that ships, checks
# --- that its procedure was invoked, and expects only what the project
# --- prints today: a citation in an `answer` check matches what --cite
# --- prints for that record now, and an identifier the scenario assumes
# --- free is one the specification does not carry. Without this a
# --- scenario fails for the specification having moved, not the procedure.
python3 - <<'PY'
import os, re, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
import srs_proc_eval as e

scenarios, problem = e.read_scenarios()
assert problem is None, problem
assert len(scenarios) >= 4, "fewer than four scenarios ship: %d" % len(scenarios)
CITES = {"E": "arch", "H": "grounds", "B": "grounds", "U": "grounds"}
RE_CITED = re.compile(r"((?:FR|NFR|IF|INV|CON)-[A-Z0-9]+-\d{3,}|ADR-\d{4}|[EHBU]-\d{3,}) — ")
for s in scenarios:
    assert any(k == "skill" and a == s["procedure"] for k, a in s["checks"]), \
        "%s does not check that its procedure `%s` was invoked" % (s["name"], s["procedure"])
    for rid in s["free"]:
        run = subprocess.run(["./srs-dd/spec", "cite", rid], capture_output=True, text=True)
        assert run.returncode == 1 and not run.stdout.strip(), \
            "%s assumes %s is free and the specification carries it: %s" % (s["name"], rid, run.stdout.strip())
    for kind, argument in s["checks"]:
        if kind != "answer":
            continue
        for rid in RE_CITED.findall(argument):
            layer = CITES.get(rid.split("-")[0])
            call = ["./srs-dd/spec"] + ([layer, "--cite", rid] if layer else ["cite", rid])
            run = subprocess.run(call, capture_output=True, text=True)
            assert run.returncode == 0, "%s expects %s, which no operation cites: %s" % (s["name"], rid, run.stderr.strip())
            assert re.search(argument, run.stdout.strip()), \
                "%s expects `%s`, and `%s` prints `%s`" % (s["name"], argument, " ".join(call[1:]), run.stdout.strip())
print("proc-eval: %d scenarios read; every citation and every free number they expect holds today" % len(scenarios))
PY

# --- verifies: FR-SKILL-770 — for every act the framework ships a procedure
# --- for that a general procedure outside the project also covers, one
# --- scenario asks in the ordinary words of the act and names no procedure.
# --- A prompt that names one measures what a procedure costs once it has
# --- been chosen and nothing about whether it would be.
python3 - <<'OPEN'
import glob, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
import srs_proc_eval as e

# The acts an agent otherwise covers with a general procedure of its own, where
# the substitution was measured (`FR-SKILL-700`, ADR-0056). A procedure added
# here needs a scenario that leaves the choice open; one removed needs the
# sentence that says why.
CONTESTED = ("srs-build", "srs-review", "srs-commit", "srs-drive")
SHIPPED = [path.split("/")[-2] for path in glob.glob(".claude/skills/*/SKILL.md")]


def named(prompt, shipped=SHIPPED):
    """The procedures a prompt names: a name not run into a longer token, so
    that `srs-dd/tools/srs_cli/read/arch.py` is a path and `srs-arch` is a name."""
    found = [name for name in sorted(shipped)
             if re.search(r"(?<![\w/-])" + re.escape(name) + r"(?![\w-])", prompt)]
    if "the project's procedure" in prompt:
        found.append("the project's procedure")
    return found


# Negation first, on strings: the reading has to catch both ways a prompt can
# answer the question for the instance, and leave a path and a longer name
# alone, or a green over the scenarios proves nothing.
assert named("Following the project's procedure for a finished change, name the checks") == ["the project's procedure"]
assert named("Use `srs-build` for this one") == ["srs-build"]
assert named("A change to `srs-dd/tools/srs_cli/read/arch.py` is finished; go over it") == []
assert named("Recovering a cut is `srs-arch-harvest`") == ["srs-arch-harvest"]
assert named("Build both, with whatever proves them") == []

scenarios, problem = e.read_scenarios()
assert problem is None, problem
by_procedure = {}
for s in scenarios:
    by_procedure.setdefault(s["procedure"], []).append(s)
for act in CONTESTED:
    assert act in by_procedure, "no scenario puts an act to `%s`" % act
    left_open = [s for s in by_procedure[act] if not named(s["prompt"])]
    assert left_open, "every scenario of `%s` names a procedure in its own prompt: %s" % (
        act, {s["name"]: named(s["prompt"]) for s in by_procedure[act]})
    for s in left_open:
        assert any(kind == "skill" and argument == act for kind, argument in s["checks"]), \
            "%s leaves the choice open and does not check that `%s` was the one chosen" % (s["name"], act)
print("proc-eval: each of the %d contested acts has a scenario that names no procedure and checks the project's was chosen"
      % len(CONTESTED))
OPEN
# srs-end: FR-SKILL-770

# --- Two canned traces for one scenario, built the way the client reports a
# --- run: one that follows the procedure, one that edits instead. The floor
# --- is the first turn's context, what the run added is the last turn's
# --- beyond it, the procedure's size is the one the trace carries — the
# --- file as it was when the run was taken — or the file's where a trace
# --- carries none, and the checks read the trace and the answer, nothing
# --- else.
CANNED=$(mktemp)
python3 - > "$CANNED" <<'PY'
import json
def turn(created, read, out, fresh=2):
    return {"input_tokens": fresh, "cache_creation_input_tokens": created,
            "cache_read_input_tokens": read, "output_tokens": out}
good = {"tools": [{"name": "Skill", "input": {"skill": "srs-arch"}},
                  {"name": "Bash", "input": {"command": "srs-dd/spec arch --cite E-050"}}],
        "turns": [turn(20000, 0, 10), turn(1500, 20000, 40), turn(300, 21500, 200)],
        "answer": "It is E-050 — The grounds layer (built), which answers for the register.",
        "cost_usd": 0.25, "num_turns": 3, "stop": "success", "is_error": False,
        "procedure_size": {"words": 999, "bytes": 6000}}
bad = {"tools": [{"name": "Edit", "input": {"file_path": "arch/00-elements.md"}}],
       "turns": [turn(20000, 0, 60)],
       "answer": "I moved it; E-050 carries grounds.",
       "cost_usd": 0.10, "num_turns": 1, "stop": "error_max_turns", "is_error": False}
print(json.dumps({"scenario": "srs-arch", "run": 1, "trace": good}))
print(json.dumps({"scenario": "srs-arch", "run": 2, "trace": bad}))
print(json.dumps({"scenario": "no-such-scenario", "run": 1, "trace": bad}))
baseline = dict(bad)
baseline["baseline"] = True
print(json.dumps({"scenario": "srs-arch", "run": 1, "baseline": True, "trace": baseline}))
PY
WORDS=$(wc -w < .claude/skills/srs-arch/SKILL.md | tr -d ' ')
# The tool prints both sizes in ascending order, so the expectation sorts them
# too: which of the two runs was taken under the larger procedure is not fixed.
SIZES=$(printf '%s\n%s\n' "$WORDS" 999 | sort -n | paste -sd/ -)
python3 tools/srs_proc_eval.py --score "$CANNED" --only srs-arch --json $WORK/srs-proc-eval.json > $WORK/srs-proc-eval.out
# floor 20002; end 300 + 21500 + 2 = 21802; added 1800; out 250;
# burned = 21800 created + 41500 read + 6 fresh + 250 out = 63556.
grep -q '^srs-arch       run 1  floor  20002  added   1800  burned    63556  out   250  turns  3  checks 5/5$' $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the good run is not accounted as floor 20002, added 1800, burned 63556, out 250, 5/5"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q '^srs-arch       run 2  floor  20002  added      0  burned    20062  out    60  turns  1  checks 1/5  stopped: error_max_turns$' $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the bad run is not scored 1 of 5 with nothing added and its stop reason beside it"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q "failed: skill srs-arch" $WORK/srs-proc-eval.out && grep -q "failed: no_tool Edit" $WORK/srs-proc-eval.out \
    && grep -q "failed: answer E-050 — The grounds layer" $WORK/srs-proc-eval.out \
    && grep -q "failed: ran srs-dd/spec arch" $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the bad run's failed checks are not the ones expected"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q "^srs-arch       2 run(s)  procedure srs-arch $SIZES words  added    900  burned    41809  checks met 6 of 10$" $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the per-scenario summary is not the mean of the two runs, naming both sizes the runs were taken under"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q "no-such-scenario" $WORK/srs-proc-eval.out && { echo "proc-eval: a saved run of no scenario was scored"; exit 1; }

# --- verifies: FR-SKILL-500 — the baseline half, scored apart and compared.
# With the procedure: runs 1 and 2 meet 6 of 10. Without it: 1 of 5. The pair is
# what makes either number readable.
grep -q "^srs-arch       run 1 baseline  floor  20002" $WORK/srs-proc-eval.out \
    || { echo "proc-eval: a baseline run is not marked as one on its line"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q "^srs-arch       1 baseline run(s) with the procedure out of reach  checks met 1 of 5$" $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the baseline half is not summed apart"; cat $WORK/srs-proc-eval.out; exit 1; }
grep -q "^srs-arch       with the procedure 60%, without it 20%, difference +40 points$" $WORK/srs-proc-eval.out \
    || { echo "proc-eval: the difference between the two halves is not reported"; cat $WORK/srs-proc-eval.out; exit 1; }
python3 - <<'BASE' || { echo "proc-eval: a baseline run still reaches the procedure"; exit 1; }
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools")
import srs_proc_eval as e
assert e.allowed_without_procedure("Read,Grep,Skill,Bash(python3 tools/*)") \
    == "Read,Grep,Bash(python3 tools/*)"
assert "Skill" in e.DEFAULT_TOOLS and "Skill" not in e.allowed_without_procedure(e.DEFAULT_TOOLS)
BASE
# srs-end: FR-SKILL-500
python3 - "$WORDS" <<'PY' || { echo "proc-eval: the JSON report disagrees with the text"; exit 1; }
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json, sys
rows = json.load(open(WORK + "/srs-proc-eval.json"))["runs"]
# Three rows: the two runs with the procedure and the baseline half beside them,
# which the report sums apart (FR-SKILL-500).
assert len(rows) == 3, len(rows)
assert [row["baseline"] for row in rows] == [False, False, True], \
    [row["baseline"] for row in rows]
assert rows[0]["tokens"] == {"floor": 20002, "end": 21802, "added": 1800, "output": 250,
                             "cache_created": 21800, "cache_read": 41500, "input": 6,
                             "burned": 63556, "requests": 3}, rows[0]["tokens"]
# The row's turns are the requests the burn was summed over, with the client's
# own count of loop steps kept beside them.
assert rows[0]["turns"] == 3 and rows[0]["client_turns"] == 3, (rows[0]["turns"], rows[0]["client_turns"])
assert rows[0]["procedure"] == "srs-arch" and rows[0]["procedure_size"]["words"] == 999, rows[0]["procedure_size"]
assert rows[1]["procedure_size"]["words"] == int(sys.argv[1]), rows[1]["procedure_size"]
assert [c["passed"] for c in rows[1]["checks"]] == [False, False, False, False, True], rows[1]["checks"]
assert rows[0]["stop"] == "success" and rows[1]["stop"] == "error_max_turns", (rows[0]["stop"], rows[1]["stop"])
PY
echo "proc-eval: canned traces are accounted and scored exactly, and the procedure's size is the file's"

# --- The client prints one `assistant` event per content block of a response,
# --- and every one of them carries that whole response's usage, so a response
# --- of three blocks appears three times over. The account folds them: a run
# --- is charged for each request it made to the model and no more, and the
# --- turns it reports are those requests rather than the client's own count
# --- of loop steps, so that what was burned is the turns times the context.
python3 - <<'FOLD' || { echo "proc-eval: a response repeated across content blocks is charged more than once"; exit 1; }
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools")
import srs_proc_eval as e

def turn(created, read, out, fresh=2):
    return {"input_tokens": fresh, "cache_creation_input_tokens": created,
            "cache_read_input_tokens": read, "output_tokens": out}

once = [turn(20000, 0, 10), turn(1500, 20000, 40), turn(300, 21500, 200)]
# The same three responses as the client prints them: three blocks, two, one.
split = [once[0]] * 3 + [once[1]] * 2 + [once[2]]
plain = e.account({"turns": once})
folded = e.account({"turns": split})
assert folded["burned"] == plain["burned"] == 63556, (folded["burned"], plain["burned"])
assert folded["floor"] == plain["floor"] == 20002, (folded["floor"], plain["floor"])
assert folded["added"] == plain["added"] == 1800, (folded["added"], plain["added"])
assert folded["output"] == plain["output"] == 250, (folded["output"], plain["output"])
assert folded["requests"] == plain["requests"] == 3, (folded["requests"], plain["requests"])

# Two responses that genuinely repeat a number are not one: the fold reads the
# records the client grouped, and a run whose context did not grow still made
# two requests. Only an exactly equal neighbour is a repeat, and these differ.
assert e.account({"turns": [turn(0, 5000, 7), turn(0, 5000, 8)]})["requests"] == 2

# What the line reports is the requests, not the client's count of loop steps.
trace = {"turns": split, "num_turns": 99, "is_error": False}
line = e.report_line("srs-arch", 1, e.account(trace), trace, [])
assert "turns  3" in line, line
assert "burned    63556" in line, line
FOLD
echo "proc-eval: a response split across content blocks is one request, charged once"

# --- A malformed scenario is refused before anything runs, with the fault
# --- named: a check of an unknown kind, a missing procedure, a procedure
# --- that does not ship, a max_turns that is not a number, no checks.
BROKEN=$(mktemp -d)
python3 - "$BROKEN" <<'PY' || { echo "proc-eval: a malformed scenario was accepted"; exit 1; }
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
import srs_proc_eval as e
cases = {
    "shouted": ("---\nprocedure: srs\ncheck: shouted LOUD\n---\nDo.\n", "kinds are"),
    "noproc": ("---\ncheck: skill srs\n---\nDo.\n", "no `procedure:`"),
    "ghost": ("---\nprocedure: srs-ghost\ncheck: skill srs-ghost\n---\nDo.\n", "does not ship"),
    "turns": ("---\nprocedure: srs\nmax_turns: many\ncheck: skill srs\n---\nDo.\n", "max_turns"),
    "nocheck": ("---\nprocedure: srs\n---\nDo.\n", "no `check:`"),
    "noprompt": ("---\nprocedure: srs\ncheck: skill srs\n---\n\n", "no prompt"),
    "key": ("---\nprocedure: srs\ncolour: blue\ncheck: skill srs\n---\nDo.\n", "unknown header key"),
}
for name, (text, expected) in cases.items():
    directory = os.path.join(sys.argv[1], name)
    os.makedirs(directory)
    open(os.path.join(directory, "prompt.md"), "w").write(text)
    scenario, problem = e.read_scenario(directory)
    assert scenario is None and expected in problem, (name, problem)
PY
echo "proc-eval: a malformed scenario is refused with the fault named"

# --- Where no agent client is on the path the command says so and exits 2,
# --- rather than reporting a measurement nobody took.
EMPTY=$(mktemp -d)
ln -s "$(command -v python3)" "$EMPTY/python3"
set +e
PATH="$EMPTY" python3 tools/srs_proc_eval.py > $WORK/srs-proc-eval-noclient.out 2>&1
status=$?
set -e
[ "$status" -eq 2 ] && grep -q 'no `claude` on the path' $WORK/srs-proc-eval-noclient.out \
    || { echo "proc-eval: without a client the command did not stop with exit 2 (got $status)"; cat $WORK/srs-proc-eval-noclient.out; exit 1; }
echo "proc-eval: without an agent client the command stops and says so"
echo "proc-eval-smoke: the procedure measurement reads every shipped scenario, accounts a trace exactly, and asks nobody"

# verifies: INV-SPEC-140
# --- The traces go where nobody has to ignore them: the default directory
# --- carries its own ignore file, and a path somebody named is left alone.
python3 - <<'PY_IGNORE'
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
import srs_proc_eval as e

e.ensure_save_dir(os.path.join(e.SAVE_DIR, "unused.jsonl"))
guard = os.path.join(e.SAVE_DIR, ".gitignore")
assert os.path.isfile(guard), "the default trace directory does not ignore itself"
assert open(guard, encoding="utf-8").read() == "*\n", \
    "the trace directory's ignore file does not ignore the directory"
with tempfile.TemporaryDirectory() as named:
    e.ensure_save_dir(os.path.join(named, "trace.jsonl"))
    assert not os.path.exists(os.path.join(named, ".gitignore")), \
        "a directory the caller named was given an ignore file it did not ask for"
PY_IGNORE

# srs-end: INV-SPEC-140
