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

sys.dont_write_bytecode = True
sys.path.insert(0, "srs-dd/tools")

from srs_cli.ops.base import article
from srs_cli.read import arch, check, grounds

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


def blocks(path, lines=None):
    """Every fenced block of one file: the lines inside it, with their numbers.

    One walk for both halves of this suite — where a line of an example
    breaks, and what that example shows — because what makes a block an
    example is one rule and a second spelling of it would drift.
    """
    if lines is None:
        lines = open(path, encoding="utf-8").read().split("\n")
    index, opened, block = 0, None, []
    while index < len(lines):
        marker = FENCE.match(lines[index])
        if opened is None:
            opened = marker.group(1) if marker else None
            block = []
        elif marker and marker.group(1)[0] == opened[0] and len(marker.group(1)) >= len(opened):
            yield block
            opened = None
        else:
            block.append((index + 1, lines[index]))
        index += 1
    # A fence nobody closed holds the rest of the file. Read it rather than
    # pass it over: a silent miss is what this file exists to stop, and an
    # example written without its closing fence is still an example.
    if opened is not None:
        yield block


def broken(path, lines=None):
    """The lines of an example of a record in one file that end mid-sentence."""
    found = []
    for block in blocks(path, lines):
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


# --- The other half of the format an example teaches: the heading that names
# --- the record, the block under it, the keys that block carries and the
# --- status it declares. Every rule is asked of the module that declares the
# --- kind — the specification's checker, the architecture layer's, the
# --- register's — so an example is compared with the format rather than with
# --- a second spelling of it here.

# A key of a metadata block, as the block writes one.
KEY = re.compile(r"^([a-z_]+):")
# The identifier and the name after it, which is the one field written
# outside the block; the level of the heading is the document's own.
HEAD = re.compile(r"^#{1,6}\s+(\S+)\s+—\s+(\S.*)$")
# What the architecture layer and the register letter their records with.
LAYER = re.compile(r"^([A-Z])-\d")
# Where the prose stops obliging and starts explaining, in the words the
# project declares for it.
RATIONALE = re.compile(r"^\*\*(?:{})\b".format(
    "|".join(re.escape(word) for word in check.Configuration.declared().rationale_markers)))


def declared(identifier):
    """What the format declares for the kind that identifier names.

    The kind's own word, the keys it requires, the keys it knows where it
    declares a closed set of them, and the statuses it allows.
    """
    letter = identifier.split("-")[0]
    if LAYER.match(identifier) and letter in arch.WRITTEN:
        written = arch.WRITTEN[letter]
        return written["named"], written["required"], tuple(written["keys"]), tuple(written["statuses"])
    if LAYER.match(identifier) and letter in grounds.REQUIRED:
        return grounds.KINDS[letter], grounds.REQUIRED[letter], (), tuple(grounds.STATUSES[letter])
    kind = check.QUESTION if check.RE_QUESTION_ID.match(identifier) else check.REQUIREMENT
    return kind.name, kind.required, tuple(kind.known), tuple(kind.sets["status"][0])


def malformed(path, lines=None):
    """What an example of a record shows that the format of its kind does not allow."""
    found = []
    for block in blocks(path, lines):
        heads = [(number, line) for number, line in block if RECORD.match(line)]
        if not heads:
            continue
        number, head = heads[0]
        named = HEAD.match(head)
        if named is None:
            found.append((path, number, "shows a heading that is not an identifier and a name after it"))
            continue
        word, required, known, statuses = declared(named.group(1))
        found += _block(path, block, word, required, known, statuses)
        found += _obliges(path, block, word)
    return found


def _obliges(path, block, word):
    """Whether the statement of an example of a requirement obliges anything.

    One bolded modal verb is what makes a statement a statement, and the
    verbs are the project's own declaration rather than a list here. Asked
    of a requirement alone: the other kinds state what they are rather than
    what somebody must do.
    """
    if word != check.REQUIREMENT.name:
        return []
    modal = check.Configuration.declared().modal
    prose = [(number, line) for number, line in block
             if not APART.match(line) and not FENCE.match(line) and not RATIONALE.match(line)]
    counted = sum(len(modal.findall(line)) for _, line in prose)
    if counted == 1:
        return []
    return [(path, block[0][0],
             f"shows {article(word)} {word} whose statement carries {counted} of the modal verbs the project "
             "declares, where the format asks for one")]


def _block(path, block, word, required, known, statuses):
    """What the metadata block of one example shows against what that kind declares."""
    fences = [(number, line) for number, line in block if FENCE.match(line)]
    keys = {}
    for number, line in block:
        key = KEY.match(line)
        if key and key.group(1) not in keys:
            keys[key.group(1)] = (number, line)
    found = []
    if not fences or fences[0][1].strip().lstrip("`~") != "yaml":
        found.append((path, block[0][0], f"shows the block of {article(word)} {word} fenced as something other than yaml"))
    for key in required:
        if key not in keys:
            found.append((path, block[0][0], f"shows {article(word)} {word} with no {key}, which the format requires"))
    for key, (number, _) in keys.items():
        if known and key not in known:
            found.append((path, number, f"shows the key {key}, which the format of {article(word)} {word} does not declare"))
    if "status" in keys and statuses:
        held = keys["status"][1].split(":", 1)[1].strip()
        if held not in statuses:
            found.append((path, keys["status"][0], f"shows the status {held}, which {article(word)} {word} may not carry"))
    return found


# --- The cases this one has to decide, as the sweep cannot: an example that
# --- is right, and one of each way of being wrong.
element = ["````markdown", "### E-010 — The document store", "", "```yaml", "status: built",
           "carries: [src/store]", "requirements: [FR-CORE-010]", "```", "", "What it holds.", "````"]
assert malformed("case.md", element) == [], "a complete example of an element is how the layer writes one"
assert [text for _, _, text in malformed("case.md", [line for line in element if "requirements:" not in line])] \
    == ["shows an element with no requirements, which the format requires"], \
    "a required key the example does not show is the drift this half exists for"
assert [text for _, _, text in malformed("case.md", [*element[:6], "invented: yes", *element[6:]])] \
    == ["shows the key invented, which the format of an element does not declare"], \
    "a key the format does not declare teaches a key nobody can write"
assert [text for _, _, text in malformed("case.md", ["````markdown", "### E-010 — The document store", "```yaml",
                                                     "status: finished", "carries: [src]", "requirements: [FR-A-010]",
                                                     "```", "````"])] \
    == ["shows the status finished, which an element may not carry"], "a status outside the set teaches that status"
assert [text for _, _, text in malformed("case.md", ["````markdown", "### E-010 — The document store", "```json",
                                                     "status: built", "carries: [src]", "requirements: [FR-A-010]",
                                                     "```", "````"])] \
    == ["shows the block of an element fenced as something other than yaml"], "the fence of the block is the format too"
assert [text for _, _, text in malformed("case.md", ["````markdown", "### E-010", "```yaml", "status: built", "```",
                                                     "````"])] \
    == ["shows a heading that is not an identifier and a name after it"], "the name after the identifier is the title"
assert malformed("case.md", ["```", "srs-dd/spec check", "```"]) == [], "a block holding no record is no example"
# The statement of a requirement, which is the one prose a format obliges.
statement = ["````markdown", "### FR-CORE-020 — A title", "```yaml", "status: implemented", "verification: T",
             "created: 2026-01-01", "```", "", "The system **shall** do one thing.", "",
             "**Rationale.** Why, with a **shall** nobody obliges anything with.", "````"]
assert malformed("case.md", statement) == [], "one modal verb in the statement is a statement"
assert [text for _, _, text in malformed("case.md", [line.replace("**shall** do", "does") for line in statement])] \
    == ["shows a requirement whose statement carries 0 of the modal verbs the project declares, "
        "where the format asks for one"], "a statement obliging nothing teaches a statement that obliges nothing"
assert [text for _, _, text in malformed("case.md", [line.replace("do one thing", "do one thing and **may** do another")
                                                     for line in statement])] \
    == ["shows a requirement whose statement carries 2 of the modal verbs the project declares, "
        "where the format asks for one"], "two modal verbs are two requirements"
# A requirement and a hypothesis read their rules from two other modules, so
# one case of each says the resolution reaches them.
assert [text for _, _, text in malformed("case.md", ["````markdown", "### FR-CORE-020 — A title", "```yaml",
                                                     "status: implemented", "created: 2026-01-01", "```", "",
                                                     "The system **shall** do one thing.", "````"])] \
    == ["shows a requirement with no verification, which the format requires"], \
    "the specification's own kinds are read from the checker"
assert [text for _, _, text in malformed("case.md", ["````markdown", "### H-010 — A claim", "```yaml",
                                                     "status: untested", "class: II", "```", "````"])][0] \
    == "shows a hypothesis with no population, which the format requires", \
    "the register's kinds are read from the register's own checker"
print("example-shape: a complete example, a missing key, an undeclared key, a status outside the set, "
      "a block that is not yaml, a heading with no name and the three modules that declare a kind are decided")

wrong = []
for path in SHIPPED:
    wrong += malformed(path)

for path, number, text in wrong:
    sys.stderr.write(
        "example-shape: %s:%d %s — the example teaches the shape it shows (INV-SPEC-230)\n" % (path, number, text))
if wrong:
    sys.exit(1)
sys.stdout.write("example-shape: every example of a record the framework ships carries the keys, "
                 "the status and the block its own kind declares\n")
PY
