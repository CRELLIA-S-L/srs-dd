#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The lowest Python the project supports, exercised rather than inspected.
#
# file verifies: FR-CI-210
#
# Two readings, because they fail differently: the sources are parsed, which
# catches syntax newer than the floor in a tool nobody imports on a run, and
# the engine is imported and asked for an answer, which catches what only
# shows at run time — an annotation evaluated eagerly, a dataclass option
# that arrived later, a standard-library call that did not exist yet.
set -eo pipefail
cd "$(dirname "$0")/.."

FLOOR=3.9

# implements: FR-CI-210
# Optional the way the self-test's YAML parser is (FR-CI-030): an interpreter
# of the floor version is not something a contributor is made to install, and
# the pipeline has one. `uv` is used where it is there because it fetches the
# interpreter without touching the system one.
if command -v "python$FLOOR" >/dev/null 2>&1; then
    RUN=("python$FLOOR")
elif command -v uv >/dev/null 2>&1; then
    RUN=(uv run --quiet --python "$FLOOR" python)
else
    echo "floor: no Python $FLOOR and no uv — this check was skipped, nothing else"
    exit 0
fi

export PYTHONDONTWRITEBYTECODE=1

# Every shipped and framework-only tool, by directory rather than by a list:
# a list here would be a copy of what the directories hold (INV-SPEC-110).
"${RUN[@]}" - <<'PARSE'
import ast
import pathlib
import sys

sources = sorted(pathlib.Path("srs-dd/tools").glob("**/*.py"))
sources += sorted(pathlib.Path("tools").glob("*.py"))
sources.append(pathlib.Path("srs-dd/spec"))
bad = []
for path in sources:
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except SyntaxError as exc:
        bad.append("%s: %s" % (path, exc))
if bad:
    sys.stderr.write("floor: these do not parse on %s\n  %s\n"
                     % (sys.version.split()[0], "\n  ".join(bad)))
    raise SystemExit(1)
print("floor: %d sources parse on %s" % (len(sources), sys.version.split()[0]))
PARSE

# And the engine answers, which is the half a parse cannot reach.
PYTHONPATH=srs-dd/tools "${RUN[@]}" - <<'ANSWER'
import sys

import srs_cli
from srs_cli.base.surface import Answer

answer = Answer(text="floor", severity=0)
assert answer.to_json().strip().startswith("{"), answer
command = srs_cli.Command()
assert command.registry.problems == [], command.registry.problems
assert sorted(command.registry.operations), "no operation was discovered"
asked = command.perform(["vocabulary"])
assert asked.severity == 0, asked
assert asked.text.strip(), "the operation answered with nothing"
print("floor: the engine answers on %s" % sys.version.split()[0])
ANSWER
# srs-end: FR-CI-210
