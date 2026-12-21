#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Every command the documentation names is one that accepts it: for each
# line of README.md and docs/*.md that names an operation of the command, or
# a tool of this repository, together with a flag, the flag is one that
# invocation lists when asked.
set -eo pipefail
cd "$(dirname "$0")/.."

# file verifies: FR-DOC-020
# The pair is what is checked — a flag on its own belongs to nothing, and
# the drift this exists to catch is a document naming the wrong operation for
# a flag it knows. An operation of the command, or a tool it has not reached
# yet, says what it accepts on -h: the argparse ones print their help, the
# hand-parsed ones refuse -h and print their usage line, and either output
# carries every flag. Neither runs anything for its effect.
# An operation the command does not perform has no flags at all, so a
# document naming one fails here on its first flag.
python3 - <<'PY'
import glob, os, re, subprocess, sys

TOOL = re.compile(r"\bsrs-dd/spec [a-z][a-z-]*|\bsrs_[a-z_]+\.py\b")
FLAG = re.compile(r"(?<![\w-])--[a-z][a-z-]*")

accepted = {}
def flags_of(named):
    """What the invocation the document named lists when asked for its help."""
    if named not in accepted:
        if named.startswith("srs-dd/spec "):
            call = named.split() + ["-h"]
        else:
            home = "srs-dd/tools/" if os.path.exists("srs-dd/tools/" + named) else "tools/"
            call = ["python3", home + named, "-h"]
        run = subprocess.run(call, capture_output=True, text=True)
        accepted[named] = set(FLAG.findall(run.stdout + run.stderr))
    return accepted[named]

pairs, reached, failures = 0, 0, []
for path in ["README.md"] + sorted(glob.glob("docs/*.md")):
    carried = None      # the tool a backslash-continued command line started with
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            # A pair is a tool and a flag on one line — or on the continuation
            # lines of a command the tool's line ended with a backslash.
            spans = [(m.group(), m.end()) for m in TOOL.finditer(line)]
            if carried and not spans:
                spans = [(carried, 0)]
            for index, (tool, start) in enumerate(spans):
                end = len(line)
                if index + 1 < len(spans):
                    end = line.index(spans[index + 1][0], start)
                for flag in FLAG.findall(line[start:end]):
                    pairs += 1
                    reached += tool.startswith("srs-dd/spec ")
                    if flag not in flags_of(tool):
                        failures.append("%s:%d — %s does not accept %s"
                                        % (path, number, tool, flag))
            carried = spans[-1][0] if line.rstrip().endswith("\\") and spans else None

if pairs == 0:
    sys.exit("docs-commands: no command-and-flag pair found in the documentation; "
             "the pattern is broken, not the docs")
if not reached:
    sys.exit("docs-commands: not one pair named an operation of the command, "
             "and the documentation instructs through it (INV-SPEC-180) — "
             "the pattern is broken, not the docs")
for text in failures:
    print(text)
if failures:
    sys.exit(1)
print("docs-commands: %d documented command flags are accepted by their tools" % pairs)
PY
