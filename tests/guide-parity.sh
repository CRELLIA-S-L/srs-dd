#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The framework's own counterpart of a file it ships carries every rule the
# shipped file states: this repository is the first project it is applied
# to, and its guides and hook are its instances of what a target gets.
# Two roads bring a rule into a guide, so two checks hold it: a requirement
# naming the shipped file names the counterpart too, and a list of literal
# tokens per pair is found in both files.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."

# file verifies: INV-SKILL-010, FR-SKILL-380, FR-SKILL-390, FR-SKILL-430, FR-SKILL-440
# file verifies: FR-SKILL-540, FR-SKILL-550, FR-SKILL-570, FR-SKILL-590, FR-SKILL-700, FR-SKILL-710, FR-SKILL-720
# file verifies: FR-SKILL-545
# file verifies: FR-SKILL-1080, FR-SKILL-1090
# file verifies: FR-SKILL-750, FR-SKILL-755, FR-SKILL-760, FR-SKILL-790, FR-SKILL-810
# file verifies: INV-SPEC-210
python3 - <<'PY'
import contextlib, glob, io, os, re, subprocess, sys

# (this repository's counterpart, the shipped file, the token list)
PAIRS = (("AGENTS.md", "skeleton/AGENTS.md", "AGENTS.txt"),
         ("CLAUDE.md", "skeleton/CLAUDE.md", "CLAUDE.txt"),
         (".githooks/pre-commit", "ci/pre-commit", "pre-commit.txt"))

# A requirement that names only the shipped file, each with its reason:
# what concerns a target alone.
TARGET_ONLY = {
    "FR-INIT-220": "the width line the installer fills in for a target",
}

RE_HEAD = re.compile(r"^### (\S+) — ", re.M)
RE_CODE = re.compile(r"^code: \[(.*?)\]", re.M)


def code_fields(text):
    """(identifier, [paths]) for every block that has a `code` field, each
    read inside its own section so that a heading without one never lends
    it the next block's."""
    heads = list(RE_HEAD.finditer(text))
    for index, head in enumerate(heads):
        end = heads[index + 1].start() if index + 1 < len(heads) else len(text)
        code = RE_CODE.search(text, head.end(), end)
        if code:
            yield head.group(1), [item.strip() for item in code.group(1).split(",")]


def tokens(path):
    with open(path, encoding="utf-8") as handle:
        return [line.strip() for line in handle
                if line.strip() and not line.startswith("#")]


def check(root, pairs, exempt):
    problems = []
    for own, shipped, listed in pairs:
        with open(os.path.join(root, own), encoding="utf-8") as handle:
            own_text = handle.read()
        with open(os.path.join(root, shipped), encoding="utf-8") as handle:
            shipped_text = handle.read()
        wanted = tokens(os.path.join(root, "tests/guide-parity", listed))
        if not wanted:
            problems.append((own, "has an empty list, which holds the pair to nothing"))
        for token in wanted:
            for path, text in ((own, own_text), (shipped, shipped_text)):
                if token not in text:
                    problems.append((path, "no longer names `%s`" % token))
    for path in sorted(glob.glob(os.path.join(root, "specs", "**", "*.md"), recursive=True)):
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        for rid, items in code_fields(text):
            for own, shipped, _ in pairs:
                if shipped in items and own not in items and rid not in exempt:
                    problems.append((rid, "names %s in `code` and not %s" % (shipped, own)))
    return problems


# --- Negation first, on a lab: a token lost from either side, a requirement
# --- naming only the shipped file, and an empty list must each be red.
import shutil, tempfile
lab = tempfile.mkdtemp()
for sub in ("skeleton", "specs", "tests/guide-parity"):
    os.makedirs(os.path.join(lab, sub))
open(os.path.join(lab, "OWN.md"), "w").write("Run `srs-dd/tools/srs_check.py`. SRS-DD-ART-030 binds.\n")
open(os.path.join(lab, "skeleton/OWN.md"), "w").write("Run `srs-dd/tools/srs_check.py`.\n")
open(os.path.join(lab, "HOOK"), "w").write("hook\n")
open(os.path.join(lab, "skeleton/HOOK"), "w").write("hook\n")
open(os.path.join(lab, "tests/guide-parity/own.txt"), "w").write("# list\nsrs-dd/tools/srs_check.py\nSRS-DD-ART-030\n")
open(os.path.join(lab, "tests/guide-parity/hook.txt"), "w").write("# nothing\n")
open(os.path.join(lab, "specs/10-fr-x.md"), "w").write(
    "### FR-X-010 — Both\n\n```yaml\ncode: [OWN.md, skeleton/OWN.md]\n```\n\n"
    "### FR-X-020 — Shipped only\n\n```yaml\ncode: [skeleton/OWN.md]\n```\n\n"
    "### FR-X-030 — Excused\n\n```yaml\ncode: [skeleton/OWN.md]\n```\n")
lab_pairs = (("OWN.md", "skeleton/OWN.md", "own.txt"), ("HOOK", "skeleton/HOOK", "hook.txt"))
found = check(lab, lab_pairs, {"FR-X-030": "a target alone"})
assert ("skeleton/OWN.md", "no longer names `SRS-DD-ART-030`") in found, found
assert ("FR-X-020", "names skeleton/OWN.md in `code` and not OWN.md") in found, found
assert any(path == "HOOK" and "empty list" in why for path, why in found), found
assert not any(path in ("OWN.md", "FR-X-010", "FR-X-030") for path, _ in found), found
assert len(found) == 3, found
shutil.rmtree(lab)
print("guide-parity: a lost token, a requirement naming only the shipped file and an empty list are each red")

# --- Then the repository.
found = check(".", PAIRS, TARGET_ONLY)

# A file identical in every project is no pair: it ships from this
# repository's own tree, so there is one copy and nothing to keep in step.
sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
import srs_init
template = os.path.join("specs", "adr", "template.md")
if (template, template) not in srs_init.collect_spec_skeleton():
    found.append((template, "is not shipped from this repository's own tree"))
if os.path.exists(os.path.join("skeleton", template)):
    found.append((os.path.join("skeleton", template), "is a second copy of %s" % template))

# The shipped guide names every operation the command performs: an answer
# the tooling gained reaches a project's agents only through the guide they
# read in every session, and a guide that leaves one out costs its reader
# the round trip of asking the command what it does (FR-SKILL-380).
# The set is the command's own, asked of it rather than listed here.
def operations():
    run = subprocess.run(["srs-dd/spec", "--help"], capture_output=True, text=True)
    listed = re.search(r"\{([a-z0-9,-]+)\}", run.stdout)
    if not listed:
        sys.exit("guide-parity: the command listed no operations; it is broken, not the guide")
    return listed.group(1).split(",")


def unnamed(text, names):
    return ["srs-dd/spec %s" % name for name in names if "srs-dd/spec %s" % name not in text]


assert unnamed("run `srs-dd/spec check`", ("check", "dates")) == ["srs-dd/spec dates"], \
    "an operation the guide leaves out must be reported"
performed = operations()
assert len(performed) > 10, performed
with open("srs-dd/guide.md", encoding="utf-8") as handle:
    for operation in unnamed(handle.read(), performed):
        found.append(("srs-dd/guide.md", "does not name %s, which the command performs" % operation))

# verifies: FR-SKILL-385
# The flags beside the operations, and asked of the command in the same way:
# argparse writes the usage of every call the command can take, so the set is
# read off what the command prints rather than listed here, and a flag written
# later is asked of the guide on the day it ships.
# The usage alone and not the whole help, because a flag named in the prose of
# another flag's help is no declaration; the help argparse adds of its own is
# nothing the command declared and is left out by name.
# A flag is looked for with nothing word-like after it: `--up` stands inside
# `--upgrade`, and a guide naming the second would have answered for the first.
RE_USAGE = re.compile(r"\Ausage:.*?(?=\n\n)", re.S)
RE_FLAG = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")


def accepted():
    """Every flag the command's operations accept, read off the usage each prints."""
    from srs_cli.base.command import Command

    command = Command()
    parser = command.parser()
    flags = set()
    for name in sorted(command.registry.operations):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed), contextlib.suppress(SystemExit):
            parser.parse_args([name, "--help"])
        usage = RE_USAGE.search(printed.getvalue())
        if usage is None:
            sys.exit("guide-parity: %s printed no usage; the command is broken, not the guide" % name)
        flags |= set(RE_FLAG.findall(usage.group(0)))
    return sorted(flags - {"--help"})


def unflagged(text, flags):
    return [flag for flag in flags
            if not re.search("%s(?![\\w-])" % re.escape(flag), text)]


assert unflagged("it takes `--bare`", ("--bare", "--tree")) == ["--tree"]
assert unflagged("`--upgrade`", ("--up",)) == ["--up"], "a longer flag does not answer for a shorter one"
taken = accepted()
assert len(taken) > 40, taken
with open("srs-dd/guide.md", encoding="utf-8") as handle:
    for flag in unflagged(handle.read(), taken):
        found.append(("srs-dd/guide.md", "does not name %s, which an operation accepts" % flag))
# srs-end: FR-SKILL-385

# The framework's guide is one text: the region of this repository's
# AGENTS.md and of the shipped starter each carry srs-dd/guide.md verbatim.
REGION = re.compile(r"<!-- srs-dd -->\n(.*?)\n<!-- /srs-dd -->", re.S)


def region_gaps(guide, guides):
    gaps = []
    for path, text in guides:
        hit = REGION.search(text)
        if not hit:
            gaps.append((path, "carries no region <!-- srs-dd --> … <!-- /srs-dd -->"))
        elif hit.group(1).strip("\n") != guide.strip("\n"):
            gaps.append((path, "its region differs from srs-dd/guide.md"))
    return gaps


assert region_gaps("a\nb", (("x", "t\n<!-- srs-dd -->\na\nb\n<!-- /srs-dd -->\nz"),)) == []
assert region_gaps("a\nb", (("x", "t\n<!-- srs-dd -->\na\n<!-- /srs-dd -->"),)) == [("x", "its region differs from srs-dd/guide.md")]
assert region_gaps("a", (("x", "no region"),)) == [("x", "carries no region <!-- srs-dd --> … <!-- /srs-dd -->")]
with open("srs-dd/guide.md", encoding="utf-8") as handle:
    guide_text = handle.read()
found += region_gaps(guide_text, [(path, open(path, encoding="utf-8").read())
                                  for path in ("AGENTS.md", "skeleton/AGENTS.md")])

# How a report to a person is written is a rule of the shipped guide, and the
# reason it is held here rather than left to prose: an agent reads this file in
# every session, and a rule that can be deleted silently is one that will be.
# The phrases are the rule's own words, not a paraphrase of them.
PLAINNESS = ("no figure of speech where a plain verb exists",
             "claim no action and no number that a tool result here does not show",
             "a subject the task did not ask about goes in one line at the end")


def plainness_gaps(guide):
    return [("srs-dd/guide.md", "does not say: %s" % phrase)
            for phrase in PLAINNESS if phrase not in guide]


assert plainness_gaps(" ".join(PLAINNESS)) == []
assert plainness_gaps(" ".join(PLAINNESS[:-1])) \
    == [("srs-dd/guide.md", "does not say: %s" % PLAINNESS[-1])]
assert len(plainness_gaps("")) == 3


# The test every sentence of a report has to pass, held by its own words. A
# list of forbidden shapes was what this rule had until 2026-12-05, and a
# maintainer named three sentences none of its four clauses caught: an agent
# writes a new shape faster than the list grows, so what is checked now is
# the test, the two cuts it does not cover on its own, and the pass that
# applies it.
ASKING = ("either states something about the work that the reader can check or asks them for something",
          "A sentence that neither states nor asks is not written",
          "only repeats what the reader said or what the project's rules already say",
          "where the work waits on the reader, what it needs from them takes its place",
          "in the words of a request")


def asking_gaps(guide):
    return [("srs-dd/guide.md", "does not say: %s" % phrase)
            for phrase in ASKING if phrase not in guide]


assert asking_gaps(" ".join(ASKING)) == []
assert asking_gaps(ASKING[0]) == [("srs-dd/guide.md", "does not say: %s" % phrase)
                                  for phrase in ASKING[1:]]
assert len(asking_gaps("")) == 5


# verifies: FR-SKILL-980
# A reading that takes several identifiers is written as one call over all of
# them: an agent copies the form it was shown, and a call per identifier
# charges the whole context again per identifier. The ellipsis after the
# metavariable is the form this guide already uses for the citation.
BATCHED = ("srs-dd/spec show <ID>…", "srs-dd/spec cite <ID>…")


def batched_gaps(guide):
    return [("srs-dd/guide.md", "does not write it as one call over all of them: %s" % call)
            for call in BATCHED if call not in guide]


assert batched_gaps(" ".join(BATCHED)) == []
assert batched_gaps(BATCHED[1]) \
    == [("srs-dd/guide.md", "does not write it as one call over all of them: %s" % BATCHED[0])]
assert len(batched_gaps("")) == 2

found += batched_gaps(guide_text)

# srs-end: FR-SKILL-980
# verifies: FR-SKILL-990
# The sentence that forbids the filter, held by its own literal. The other
# road — showing no cut-down call — is already true of every shipped
# instruction and an absence proves nothing, so the sentence is what is
# checked; FR-SKILL-300 is what holds the procedures to naming the reading.
WHOLE = "read whole, never through"


def whole_gaps(guide):
    if WHOLE in guide:
        return []
    return [("srs-dd/guide.md", "does not say an operation's output is read whole: %s" % WHOLE)]


assert whole_gaps("its output is read whole, never through a filter") == []
assert len(whole_gaps("")) == 1

found += whole_gaps(guide_text)

# srs-end: FR-SKILL-990
# verifies: FR-SKILL-985
# The call that searches by word, held by its own literal: over one session an
# agent searched those files by hand 1 083 times and asked the command 151,
# and this filter is what answers four fifths of those searches. An agent
# writes the form it was shown, so the form has to be in the guide.
BY_WORD = "srs-dd/spec list --grep <word>"


def by_word_gaps(guide):
    if BY_WORD in guide:
        return []
    return [("srs-dd/guide.md", "does not write the call that searches by word: %s" % BY_WORD)]


assert by_word_gaps("… %s for the requirements holding it …" % BY_WORD) == []
assert len(by_word_gaps("")) == 1

found += by_word_gaps(guide_text)

# srs-end: FR-SKILL-985


# What the installer ships keeps sensitive data out of the repository: the
# guide names the article, and the constitution carries it with each kind
# of data it names. A guide that drops the line and a constitution that drops
# the article or one of its kinds are each reported.
SENSITIVE_KINDS = ("credentials", "personal data", "in confidence", "raw output")


VISIBILITY = "whatever the repository's visibility"


def sensitive_gaps(guide, method):
    gaps = []
    if "SRS-DD-ART-100" not in guide:
        gaps.append(("srs-dd/guide.md", "does not name SRS-DD-ART-100"))
    if VISIBILITY not in guide:
        gaps.append(("srs-dd/guide.md", "does not say the ban holds %s" % VISIBILITY))
    start = method.find("## SRS-DD-ART-100")
    article = method[start:method.find("\n## ", start + 1)] if start >= 0 else ""
    if not article:
        gaps.append(("srs-dd/method.md", "carries no SRS-DD-ART-100"))
    gaps += [("srs-dd/method.md", "SRS-DD-ART-100 does not name %s" % kind)
             for kind in SENSITIVE_KINDS if article and kind not in article]
    if article and VISIBILITY not in article:
        gaps.append(("srs-dd/method.md", "SRS-DD-ART-100 does not say it holds %s" % VISIBILITY))
    return gaps


whole = ("## SRS-DD-ART-100 — x\n\nNo credentials; no personal data; nothing in confidence; "
         "no raw output, %s.\n" % VISIBILITY)
rule = "rule (SRS-DD-ART-100), %s" % VISIBILITY
assert sensitive_gaps(rule, whole) == []
assert sensitive_gaps(VISIBILITY, whole) == [("srs-dd/guide.md", "does not name SRS-DD-ART-100")]
assert sensitive_gaps("SRS-DD-ART-100", "## SRS-DD-ART-090 — y\n") \
    == [("srs-dd/guide.md", "does not say the ban holds %s" % VISIBILITY),
        ("srs-dd/method.md", "carries no SRS-DD-ART-100")]
assert sensitive_gaps(rule, whole.replace("no raw output", "no logs")) \
    == [("srs-dd/method.md", "SRS-DD-ART-100 does not name raw output")]
assert sensitive_gaps(rule, whole.replace(", %s" % VISIBILITY, "")) \
    == [("srs-dd/method.md", "SRS-DD-ART-100 does not say it holds %s" % VISIBILITY)]
with open("srs-dd/method.md", encoding="utf-8") as method:
    method_text = method.read()
found += sensitive_gaps(guide_text, method_text)
found += plainness_gaps(guide_text)
found += asking_gaps(guide_text)

# verifies: FR-SKILL-1040
# The model an agent is given of the operations, before it meets any bullet:
# a write that answered has written, the identifier is the address from then
# on, and where a record is kept is nobody else's business. Held in the guide
# and in the standard both, and by the sentence's own words rather than by a
# paraphrase, because the paraphrase a reader forms instead of the model is
# the habit this replaces.
STORE = ("are trusted as one",
         "a write that answered has happened",
         "the record's address from then on",
         "the store's own business")


def store_gaps(guide, standard):
    return [(path, "does not say %r" % phrase)
            for path, text in (("srs-dd/guide.md", guide), ("srs-dd/standard.md", standard))
            for phrase in STORE if phrase not in text]


_SAID = ("are trusted as one, a write that answered has happened, the record's address from then on, "
         "the store's own business")
assert store_gaps(_SAID, _SAID) == []
assert store_gaps(_SAID, "") == [("srs-dd/standard.md", "does not say %r" % phrase) for phrase in STORE]
assert store_gaps(_SAID.replace("are trusted as one", "are fine"), _SAID) \
    == [("srs-dd/guide.md", "does not say 'are trusted as one'")]
with open("srs-dd/standard.md", encoding="utf-8") as standard:
    standard_text = standard.read()
found += store_gaps(guide_text, standard_text)
# srs-end: FR-SKILL-1040

# verifies: FR-SKILL-1030
# The article that keeps an agent from handing a person work it has the means
# to do itself. The three kinds a person may be asked for are what make a
# refusal answerable — "I cannot" and "I did not look" read alike until one of
# the three is named — so each is held by its own words.
ASKABLE_KINDS = ("the agent carries out",
                 "established before the asking",
                 "a decision the method reserves",
                 "an authority or a credential it must not hold",
                 "an act outside the machine it runs on")


def askable_gaps(method):
    start = method.find("## SRS-DD-ART-140")
    if start < 0:
        return [("srs-dd/method.md", "carries no SRS-DD-ART-140")]
    end = method.find("\n## ", start + 1)
    article = method[start:] if end < 0 else method[start:end]
    return [("srs-dd/method.md", "SRS-DD-ART-140 does not name %s" % kind)
            for kind in ASKABLE_KINDS if kind not in article]


_ALL = ("## SRS-DD-ART-140 — x\n\nA step it can take, the agent carries out. What it can do is established before the asking.\n"
        "Ask for a decision the method reserves, an authority or a credential it must not hold, an act outside the "
        "machine it runs on.\n")
assert askable_gaps(_ALL) == []
assert askable_gaps(_ALL + "\n## SRS-DD-ART-150 — y\n") == [], "an article followed by another is read to its own end"
assert askable_gaps("## SRS-DD-ART-130 — y\n") == [("srs-dd/method.md", "carries no SRS-DD-ART-140")]
assert askable_gaps(_ALL.replace("an act outside the machine it runs on", "something else")) \
    == [("srs-dd/method.md", "SRS-DD-ART-140 does not name an act outside the machine it runs on")]
found += askable_gaps(method_text)
# srs-end: FR-SKILL-1030

# Every article the framework asserts stands in srs-dd/method.md, spelled
# apart from a project's own (SRS-DD-ART-*), so none of them takes a number in
# the project's space.
METHOD_ARTICLES = ("010", "020", "030", "050", "060", "100", "110", "120", "130", "140")
for number in METHOD_ARTICLES:
    if "## SRS-DD-ART-%s — " % number not in method_text:
        found.append(("srs-dd/method.md", "carries no SRS-DD-ART-%s" % number))

# verifies: FR-INIT-390, FR-SKILL-430
# The payload ships no constitution: a project's principles are a file the
# project creates, in its own number space, and everything the framework
# asserts is an article of the method.
if os.path.exists("skeleton/specs/constitution.md"):
    found.append(("skeleton/specs/constitution.md",
                  "is shipped, and a project's constitution is the project's own file"))
if "ART-NNN" not in method_text:
    found.append(("srs-dd/method.md", "does not say where a project's own articles live"))
# srs-end: FR-INIT-390

# verifies: FR-SKILL-470
# The method asks for minimal comments: in its own number space, so the rule
# travels into a project unchanged and takes no number of the project's.
comments = re.search(r"^## SRS-DD-ART-\d{3} — Comments are minimal\n(.*?)(?=\n## |\Z)",
                     method_text, re.M | re.S)
if comments is None:
    found.append(("srs-dd/method.md", "carries no article on minimal comments"))
else:
    for phrase in ("a line or two", "the logic is what gets improved first",
                   "may be as long as the shape it describes"):
        if phrase not in comments.group(1):
            found.append(("srs-dd/method.md",
                          "its article on comments does not say %r" % phrase))
# srs-end: FR-SKILL-470

# A starter that points at `README.md` pointed at the standard until it moved
# to srs-dd/ in 0.22.0; the path then resolved to nothing a target has, and
# no link check reaches the payload — FR-DOC-190 covers the landing page and
# docs/ alone.
for path in sorted(glob.glob("skeleton/**/*.md", recursive=True)):
    with open(path, encoding="utf-8") as handle:
        if "`README.md`" in handle.read():
            found.append((path, "points at `README.md`, which a target has only under srs-dd/"))

for path, why in found:
    print("  %s: %s" % (path, why))
if found:
    print("guide-parity: %d problem(s)" % len(found))
    sys.exit(1)
# verifies: FR-SKILL-988
# The fields a reading can be asked for are declared in the engine and named
# in the guide, which is two places for one fact: the list is read off the
# engine rather than copied here, so a field added to a reading and not to the
# guide is red (INV-SPEC-110).
sys.path.insert(0, "srs-dd/tools")
sys.dont_write_bytecode = True
from srs_cli.read.view import FIELD_NAMES  # noqa: E402 — the engine is on the path from the line above

for counterpart, shipped, _listed in (PAIRS[0],):
    for where in (counterpart, shipped, "srs-dd/guide.md"):
        with open(where, encoding="utf-8") as handle:
            guide = handle.read()
        absent = [name for name in FIELD_NAMES if name not in guide]
        if absent:
            print("  %s: names no field %s, which a reading prints" % (where, ", ".join(absent)))
            sys.exit(1)
        # The guide names them in a sequence, and a record is printed in one
        # order: a reader who takes the sequence for the order is right, so the
        # two are the same list. Presence alone was green while two pairs stood
        # swapped against what every reading prints (2026-11-09).
        after = guide.split("--fields", 1)[1]
        seen, named = set(), []
        for word in re.findall(r"[a-z_]+", after):
            if word in FIELD_NAMES and word not in seen:
                seen.add(word)
                named.append(word)
        if named != list(FIELD_NAMES):
            pairs = [(a, b) for a, b in zip(named, FIELD_NAMES) if a != b]
            print("  %s: names the fields in another order than a record is printed in: %s"
                  % (where, ", ".join("%s where %s is printed" % pair for pair in pairs)))
            sys.exit(1)
print("guide-parity: both guides name every one of the %d fields a reading can be asked for, in the printed order"
      % len(FIELD_NAMES))
# srs-end: FR-SKILL-988

count = sum(len(tokens(os.path.join("tests/guide-parity", listed))) for _, _, listed in PAIRS)
print("guide-parity: every counterpart carries what its shipped file states (%d tokens over %d pairs)"
      % (count, len(PAIRS)))
PY
