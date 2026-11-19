#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The examples the framework ships are written as the format they teach.
#
# file verifies: INV-SPEC-230
#
# An example is copied and a rule is applied, so an example that breaks the
# format teaches the break. Nothing else reads these: FR-CHK-110 makes a
# fenced block opaque to the checker on purpose, which is what keeps an
# example requirement from being parsed as a real one.
# The landing page's example is held from the other end — placed in a project
# and put through the checker (FR-DOC-150) — and that says nothing about how
# its lines break.
set -eo pipefail
cd "${1:-$(dirname "$0")/..}"

python3 - <<'PY'
import glob
import re
import sys

# A fence opens with at least three of either character and closes on no
# fewer of the same, which is how an example holding its own ```yaml block
# is written: the outer fence is longer than the one inside it.
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
# What makes a fenced block an example of a record rather than a list of
# commands or something a tool printed, which CONTRIBUTING.md exempts: a
# heading whose text opens with an identifier.
RECORD = re.compile(r"^#{1,6}\s+[A-Z]+(?:-[A-Z_]+)?-\d")
# Lines of a record that are not its prose: the heading, a field of its
# block, a list item, a row, a quotation, nothing at all.
APART = re.compile(r"^\s*(#|[-*+]\s|\d+[.)]\s|>|\||[a-z_]+:|$)")
# Where a sentence can have ended. A line of prose that ends anywhere else
# was ended by a ruler.
ENDS = tuple(".!?:;")
CONTINUES = re.compile(r"^[a-z]")

# What the framework ships as documents: its own directory, the starters a
# project is given, and the procedures. This repository's own files are not
# here — the landing page's example answers to FR-DOC-150 instead.
SHIPPED = (sorted(glob.glob("srs-dd/*.md"))
           + sorted(glob.glob("skeleton/**/*.md", recursive=True))
           + sorted(glob.glob(".claude/skills/*/SKILL.md")))


def broken(path, lines=None):
    """The lines of an example of a record in one file that end mid-sentence."""
    if lines is None:
        lines = open(path, encoding="utf-8").read().split("\n")
    found, index, opened, block = [], 0, None, []
    while index < len(lines):
        marker = FENCE.match(lines[index])
        if opened is None:
            opened = marker.group(1) if marker else None
            block = []
        elif marker and marker.group(1)[0] == opened[0] and len(marker.group(1)) >= len(opened):
            found += _mid_sentence(path, block)
            opened = None
        else:
            block.append((index + 1, lines[index]))
        index += 1
    # A fence nobody closed holds the rest of the file. Read it rather than
    # pass it over: a silent miss is what this file exists to stop, and an
    # example written without its closing fence is still an example.
    if opened is not None:
        found += _mid_sentence(path, block)
    return found


def _mid_sentence(path, block):
    """The lines of one fenced example that no sentence ended."""
    if not any(RECORD.match(line) for _, line in block):
        return []
    prose = [(number, line) for number, line in block
             if not APART.match(line) and not FENCE.match(line)]
    found = []
    for (number, line), (following, under) in zip(prose, prose[1:]):
        if following != number + 1 or line.rstrip().endswith(ENDS):
            continue
        if CONTINUES.match(under):
            found.append((path, number))
    return found


# --- The cases the sweep below cannot reach: it reads the files as they are,
# --- and what has to be decided is what makes a block an example, where a line
# --- of its prose may end, and which of its lines are prose at all.
record = ["````markdown", "### FR-CORE-010 — A title", "", "```yaml", "status: implemented", "```", ""]
assert broken("case.md", [*record, "A statement on one line, however long it is.", "````"]) == [], \
    "a statement on one line is how a record is written"
assert broken("case.md", [*record, "A statement broken", "in the middle of itself.", "````"]) \
    == [("case.md", 8)], "a statement broken mid-sentence is the whole point of this"
assert broken("case.md", [*record, "One sentence ends here.", "Another begins here.", "````"]) == [], \
    "a break between two sentences is where the meaning breaks"
assert broken("case.md", ["```", "srs-dd/spec check     check the", "specification", "```"]) == [], \
    "a fenced block holding no record is a list of commands or something a tool printed"
assert broken("case.md", [*record, "**Rationale.** Why, broken", "in the middle.", "````"]) \
    == [("case.md", 8)], "a rationale is prose of the record like any other"
assert broken("case.md", [*record, "A statement broken", "in the middle."]) == [("case.md", 8)], \
    "a fence nobody closed holds an example like any other"
# The characters a sentence may end on, from the rule and not from the code: a
# colon and a semicolon are where meaning breaks as surely as a full stop.
assert broken("case.md", [*record, "Where the meaning breaks:", "the clause under it.", "````"]) == [], \
    "a colon is where a sentence may end"
assert broken("case.md", [*record, "Where the meaning breaks;", "the clause under it.", "````"]) == [], \
    "a semicolon is where a sentence may end"
nested = ["````markdown", "### FR-CORE-010 — A title", "```yaml", "status: implemented", "```",
          "and the prose right under the block.", "````"]
assert broken("case.md", nested) == [], \
    "the line closing a block inside the example is no line of its prose"
print("example-shape: the trigger, a sentence on one line, a break between two, a break inside one, a rationale, the characters a sentence may end on, the block inside an example and a fence nobody closed are decided")

bad = []
for path in SHIPPED:
    bad += broken(path)

for path, number in bad:
    sys.stderr.write(
        "example-shape: %s:%d ends mid-sentence inside an example of a record — "
        "the example teaches the shape it shows (INV-SPEC-230)\n" % (path, number))
if bad:
    sys.exit(1)
sys.stdout.write("example-shape: every example of a record the framework ships "
                 "breaks its lines where the meaning breaks\n")
PY
