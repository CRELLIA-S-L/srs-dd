#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# tools/srs_cite_eval.py scores canned answers exactly, and refuses to run
# where there is no agent to ask. The test asks nobody: the live run is a
# measurement for the register, not a suite.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

# file verifies: FR-SKILL-290
# Seven answers: a full citation and a bare key beside it; a register record
# and a decision cited, a bet bare; a citation whose status is not what the
# project prints; one retyped; a span, which is one name for a set; a span end
# named again on its own; and a superseded decision cited, whose citation
# carries its successor's number — printed by the tool and named by nobody.
# The tool must count exactly that, from what the command prints.
CANNED=$WORK/srs-cite-eval.jsonl
python3 - > "$CANNED" <<'PY'
import json, subprocess
def cite(operation, rid):
    """The citation as the project prints it: `spec cite` for a requirement, the layer's own for its records."""
    call = ["./srs-dd/spec", operation] + (["--cite"] if operation != "cite" else []) + [rid]
    return subprocess.check_output(call, text=True).strip()
rows = [
    {"question": "one", "answer": "Governed by %s; later FR-VIEW-240 again is fine. Also %s, while FR-CHK-010 is bare."
                                   % (cite("cite", "FR-VIEW-240"), cite("arch", "E-020"))},
    # ADR-0027 is cited because it is superseded: its citation prints the
    # successor's number, which the answer never names. Three records here.
    {"question": "two", "answer": "%s and B-010 bare, then %s." % (cite("grounds", "H-030"), cite("cite", "ADR-0027"))},
    {"question": "three", "answer": cite("cite", "FR-VIEW-240").replace("implemented", "deferred") + " has a status that moved."},
    {"question": "four", "answer": "**" + cite("cite", "FR-VIEW-330").replace(" (implemented)", "** (implemented, created today)") + " is right in substance and retyped."},
    {"question": "five", "answer": "The whole family, `FR-DOC-010` through `FR-DOC-210` and `B-010`–`B-210`, plus CON-GND-010…030, is a set and not a mention; but %s is singled out." % cite("cite", "FR-DOC-140")},
    {"question": "six", "answer": "First as a span end, FR-DOC-020 through FR-DOC-060, and later on its own: %s." % cite("cite", "FR-DOC-020")},
    # The successor is inside the first citation and cited on its own after it:
    # the record is named, and named where the answer names it.
    {"question": "seven", "answer": "%s, which is why %s." % (cite("cite", "ADR-0027"), cite("cite", "ADR-0117"))},
]
for row in rows:
    print(json.dumps(row))
PY
python3 tools/srs_cite_eval.py --score "$CANNED" > $WORK/srs-cite-eval.out
grep -q "^Records named: 12 — cited as printed 8 (67%), retyped 1 (8%), bare 3 (25%)" $WORK/srs-cite-eval.out \
    || { echo "cite-eval: the score is not 8 cited, 1 retyped, 3 bare of 12 — a span end counted as a mention, a record scored at its span rather than where it stands alone, or a number the tool itself printed inside a citation counted as a record the answer named?"; cat $WORK/srs-cite-eval.out; exit 1; }
grep -q "bare: FR-CHK-010" $WORK/srs-cite-eval.out && grep -q "bare: B-010" $WORK/srs-cite-eval.out \
    && grep -q "bare: FR-VIEW-240" $WORK/srs-cite-eval.out && grep -q "retyped: FR-VIEW-330" $WORK/srs-cite-eval.out \
    || { echo "cite-eval: the bare and retyped records are not the ones expected"; cat $WORK/srs-cite-eval.out; exit 1; }
echo "cite-eval: canned answers score exactly as the tools' citations say"

# --- Where no agent client is on the path the command says so and exits 2,
# --- rather than reporting a measurement nobody took.
rc=0
PATH=/usr/bin:/bin python3 tools/srs_cite_eval.py > $WORK/srs-cite-eval-none.out 2>&1 || rc=$?
[ "$rc" = 2 ] || { echo "cite-eval: without claude the command exited $rc, expected 2"; cat $WORK/srs-cite-eval-none.out; exit 1; }
grep -q "no \`claude\` on the path" $WORK/srs-cite-eval-none.out \
    || { echo "cite-eval: the command did not say why it did not run"; cat $WORK/srs-cite-eval-none.out; exit 1; }
echo "cite-eval: with no agent to ask the command refuses and says so"
echo "cite-eval-smoke: the citation measurement scores canned answers exactly and runs nothing without an agent"
