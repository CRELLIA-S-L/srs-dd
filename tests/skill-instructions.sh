#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# A procedure keeps its instructions when it is shortened: every shipped
# procedure is held to a list of what it must name — commands, articles,
# files and other procedures — written off the original before the cut.
# The list proves the command is still named; a person reads whether the
# sentence around it still tells the reader to run it.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."

# file verifies: FR-SKILL-300
# file verifies: FR-SKILL-480, FR-SKILL-490
# file verifies: FR-SKILL-510, FR-SKILL-340, FR-SKILL-350, FR-SKILL-360, FR-SKILL-370, FR-SKILL-400
# file verifies: FR-SKILL-365, FR-SKILL-368, FR-SKILL-755
# file verifies: FR-SKILL-410, FR-SKILL-420, FR-SKILL-460
# file verifies: FR-SKILL-670, FR-SKILL-680, FR-SKILL-690
# file verifies: FR-SKILL-730, FR-SKILL-740, FR-SKILL-780, FR-SKILL-800
# file verifies: FR-SKILL-820, FR-SKILL-830, FR-SKILL-840, FR-SKILL-850, FR-SKILL-860
# file verifies: FR-SKILL-870, FR-SKILL-880
# file verifies: FR-SKILL-890, FR-SKILL-900, FR-SKILL-910
# file verifies: FR-SKILL-920, FR-SKILL-940, FR-SKILL-950
# file verifies: FR-SKILL-980
# file verifies: FR-SKILL-965
# file verifies: FR-SKILL-1000
# file verifies: FR-SKILL-1010
# file verifies: FR-SKILL-1020
# file verifies: FR-SKILL-1023, FR-SKILL-1025, FR-SKILL-1028
# file verifies: FR-SKILL-1060, FR-SKILL-1070
# file verifies: FR-SKILL-885, FR-SKILL-635
# file verifies: INV-SPEC-210
# The lists live in tests/skill-instructions/<procedure>.txt, one literal
# token per line, `#` for a comment. A command token is `srs-dd/spec <op>`,
# `tools/x.py`, or either of those with a flag; with a flag it holds when
# some invocation of that command in the text carries it, whatever else it
# carries. Every other token is a substring the text must contain as
# written. A token written `!<text>` is the other way round: a phrase the
# procedure must not carry, for an instruction taken out on purpose that
# would come back under its own wording.
python3 - <<'PY'
import glob, os, re, sys


def tokens(path):
    with open(path, encoding="utf-8") as handle:
        return [line.strip() for line in handle
                if line.strip() and not line.startswith("#")]


def invocations(text, tool):
    """Every run of the tool in the text, as the flags that follow it on
    that line — up to a closing backtick or the end of the line."""
    runs = []
    for match in re.finditer(re.escape(tool) + r"([^`\n]*)", text):
        runs.append(set(re.findall(r"(?<!\S)(--?[\w-]+)", match.group(1))))
    return runs


def split(token):
    """(the command named, its flags) — the flags are what follows the first
    of them, so `srs-dd/spec list --code` names an operation and not a tool
    called `srs-dd/spec`."""
    words = token.split()
    for index, word in enumerate(words):
        if word.startswith("-"):
            return " ".join(words[:index]), words[index:]
    return token, []


def missing(text, wanted):
    lost = []
    for token in wanted:
        command, flags = split(token)
        if flags and command.startswith(("tools/", "srs-dd/tools/", "srs-dd/spec")):
            runs = invocations(text, command)
            if not all(any(flag in carried for carried in runs) for flag in flags):
                lost.append(token)
        elif token not in text:
            lost.append(token)
    return lost


def sides(lines):
    """(what the text must name, what it must not) — a line opening with `!`
    is the second."""
    return ([line for line in lines if not line.startswith("!")],
            [line[1:].strip() for line in lines if line.startswith("!")])


def check(root):
    """[(list name, problem)] over root: a list for a procedure that does
    not ship, a shipped procedure without a list, a token the text lost."""
    problems = []
    shipped = {p.split("/")[-2] for p in glob.glob(os.path.join(root, ".claude/skills/*/SKILL.md"))}
    listed = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(root, "tests/skill-instructions/*.txt"))}
    for name in sorted(listed - shipped):
        problems.append((name, "has a list and no procedure — a stale list, or one written for a procedure that never shipped"))
    for name in sorted(shipped - listed):
        problems.append((name, "ships with no list of what it must name"))
    for name in sorted(shipped & listed):
        with open(os.path.join(root, ".claude/skills", name, "SKILL.md"), encoding="utf-8") as handle:
            text = handle.read()
        wanted, forbidden = sides(tokens(os.path.join(root, "tests/skill-instructions", name + ".txt")))
        if not wanted:
            problems.append((name, "has an empty list, which holds the procedure to nothing"))
        for token in missing(text, wanted):
            problems.append((name, "no longer names `%s`" % token))
        for token in forbidden:
            if token in text:
                problems.append((name, "names `%s` again, which its list took out" % token))
    return problems


# --- Negation first, on a lab: each of the four findings must be reachable,
# --- or a green over the repository proves nothing.
import shutil, tempfile
lab = tempfile.mkdtemp()
for name in ("kept", "cut", "empty", "unlisted", "returned"):
    os.makedirs(os.path.join(lab, ".claude/skills", name))
os.makedirs(os.path.join(lab, "tests/skill-instructions"))
original = ("# Kept\n\nRun `srs-dd/spec list --code <path>` first; then `srs-dd/spec list --area X`.\n"
            "Never without confirmation (SRS-DD-ART-030). Then `srs-new`.\n")
open(os.path.join(lab, ".claude/skills/kept/SKILL.md"), "w").write(original)
open(os.path.join(lab, ".claude/skills/cut/SKILL.md"), "w").write(original.replace("--code <path>", "<path>"))
open(os.path.join(lab, ".claude/skills/empty/SKILL.md"), "w").write(original)
open(os.path.join(lab, ".claude/skills/unlisted/SKILL.md"), "w").write(original)
open(os.path.join(lab, ".claude/skills/returned/SKILL.md"), "w").write(original + "\n**Number.** The next free one.\n")
wanted = "# list\nsrs-dd/spec list\nsrs-dd/spec list --code\nsrs-dd/spec list --area\nSRS-DD-ART-030\nsrs-new\n"
for name in ("kept", "cut", "stale"):
    open(os.path.join(lab, "tests/skill-instructions", name + ".txt"), "w").write(wanted)
open(os.path.join(lab, "tests/skill-instructions/empty.txt"), "w").write("# nothing\n")
open(os.path.join(lab, "tests/skill-instructions/returned.txt"), "w").write(wanted + "!**Number.**\n")
found = check(lab)
assert ("cut", "no longer names `srs-dd/spec list --code`") in found, found
assert not any(name == "kept" for name, _ in found), found       # --area is found in the second invocation
assert any(name == "stale" and "no procedure" in why for name, why in found), found
assert any(name == "unlisted" and "no list" in why for name, why in found), found
assert any(name == "empty" and "empty list" in why for name, why in found), found
assert ("returned", "names `**Number.**` again, which its list took out") in found, found
assert len(found) == 5, found
shutil.rmtree(lab)
print("skill-instructions: a lost command, a phrase taken out and come back, a stale list, "
      "an unlisted procedure and an empty list are each red")

# --- Then the repository.
found = check(".")
for name, why in found:
    print("  %s: %s" % (name, why))
if found:
    print("skill-instructions: %d problem(s)" % len(found))
    sys.exit(1)
count = sum(len(tokens(p)) for p in glob.glob("tests/skill-instructions/*.txt"))
print("skill-instructions: every shipped procedure still names what its list asks (%d tokens over %d lists)"
      % (count, len(glob.glob("tests/skill-instructions/*.txt"))))
PY
