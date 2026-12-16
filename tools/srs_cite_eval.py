#!/usr/bin/env python3
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""Measure whether a fresh agent instance names records the way the guide asks.

    python3 tools/srs_cite_eval.py                       # the default questions
    python3 tools/srs_cite_eval.py --questions FILE      # another set
    python3 tools/srs_cite_eval.py --score FILE          # score canned answers instead of asking

It asks a non-interactive Claude Code instance each question in this repository and
scores how many records it names at their first mention in the citation form, with
the project's own titles. A measurement and not a gate: answers vary run to run, and
asking never runs in CI.
"""
# file implements: FR-SKILL-290, NFR-SPEC-010, CON-SPEC-030

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "srs-dd", "tools"))
from srs_cli.read import parse as srs_parse  # noqa: E402
from srs_eval_lab import copied  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS = os.path.join(ROOT, "tests", "eval", "citation-questions.txt")
# Which operation names a record of each kind. A requirement and a decision are
# the command's own `cite`; a layer's record is cited by that layer's operation.
LAYERS = {"E": "arch", "H": "grounds", "B": "grounds",
          "U": "grounds", "I": "grounds", "F": "grounds"}
COMMAND = os.path.join("srs-dd", "spec")


def read_questions(path):
    with open(path, encoding="utf-8") as handle:
        return [line.strip() for line in handle
                if line.strip() and not line.startswith("#")]


def identifier_pattern(areas):
    """Every identifier this project can name, as (core, mention, span): the bare
    alternation, one mention of it, and a span with it at either end."""
    area = "|".join(re.escape(a) for a in areas)
    # implements: INV-SPEC-080
    number = srs_parse.NUMBER
    core = r"(?:FR|NFR|IF|INV|CON)-(?:%s)-%s|ADR-\d{4}|[EHBUIF]-%s" % (area, number, number)
    mention = re.compile(r"\b(%s)\b" % core)
    span = re.compile(SPAN.replace("ID", core))
    return mention, span
    # srs-end: INV-SPEC-080


def citations(ids):
    """What each tool prints for the identifiers it holds, {id: line}; one no tool resolves
    is not a record of this project."""
    found = {}
    groups = {}
    for rid in ids:
        kind = rid.split("-")[0]
        if kind in ("FR", "NFR", "IF", "INV", "CON", "ADR"):
            groups.setdefault("cite", []).append(rid)
        elif kind in LAYERS:
            groups.setdefault(LAYERS[kind], []).append(rid)
    for operation, wanted in groups.items():
        call = [os.path.join(ROOT, COMMAND), operation]
        if operation != "cite":
            call.append("--cite")
        # implements: INV-SPEC-090
        run = subprocess.run(call + sorted(wanted, key=srs_parse.id_key),
                             capture_output=True, text=True, cwd=ROOT)
        # srs-end: INV-SPEC-090
        for line in run.stdout.splitlines():
            rid = line.split(" — ", 1)[0].strip()
            if rid in wanted:
                found[rid] = line.strip()
    return found


# The far end may be a number alone — "FR-GND-010…540" — which is how a span is
# written when both ends share the area.
SPAN = r"`?(ID)`?\s*(?:through|to|…|\.\.\.|–|—|-)\s*`?(?:(ID)|\d{3,})`?"


def mentions(answer, mention, span):
    """Where each record is named on its own, {id: [offsets]} in the order they stand; the
    ends of a span are one name for a set, so an occurrence inside one is passed over."""
    places = {}
    for match in mention.finditer(answer):
        rid = match.group(1)
        around = answer[max(0, match.start() - 40):match.end() + 40]
        if any(rid in (g for g in m.groups() if g) for m in span.finditer(around)):
            continue
        places.setdefault(rid, []).append(match.start())
    return places


def printed(answer, known):
    """Where a citation stands in the answer exactly as a tool printed it, as (start, end).
    A citation carries the record's own title and status, and a status may carry another
    record's number — a superseded decision names its successor — so an identifier inside
    one of these was printed by the tool and is not a record the answer names."""
    where = []
    for line in known.values():
        at = answer.find(line)
        while at >= 0:
            where.append((at, at + len(line)))
            at = answer.find(line, at + 1)
    return where


def authored(places, where):
    """Where each record is first named by whoever wrote the answer, {id: offset}: the
    first occurrence that falls inside no citation but its own. A record occurring
    nowhere else was never named — the tool printed its number, and it is not counted."""
    order = {}
    for rid, offsets in places.items():
        for at in offsets:
            if not any(start < at < end for start, end in where):
                order[rid] = at
                break
    return order


def score(answer, pattern):
    """`pattern` is what identifier_pattern returned. (cited, retyped, bare, unknown): the records the answer names at their
    first mention with the citation the project prints; the ones named with
    the right title, file and status but not as printed; the ones named bare
    or with a citation the project does not print; and the identifiers that
    are nobody's record here. The ends of a span are not mentions, and neither
    is a number a tool printed inside a citation."""
    mention, span = pattern
    places = mentions(answer, mention, span)
    known = citations(list(places))
    order = authored(places, printed(answer, known))
    cited, retyped, bare, unknown = [], [], [], []
    for rid, first in order.items():
        if rid not in known:
            unknown.append(rid)
            continue
        # The citation is what the tool printed, from the identifier on. A
        # mention that carries the right title and status within the next few
        # hundred characters but not as printed — bold around it, something
        # added inside the brackets — was retyped, and is counted apart:
        # right in substance, and the one form an invented citation can hide
        # in.
        if answer[first:first + len(known[rid])] == known[rid]:
            cited.append(rid)
        else:
            title, rest = known[rid].split(" — ", 1)[1].rsplit(" (", 1)
            status = rest.rstrip(")")
            window = answer[first:first + len(known[rid]) + 200]
            if title in window and status in window:
                retyped.append(rid)
            else:
                bare.append(rid)
    return cited, retyped, bare, unknown


def ask(question, max_turns):
    """One question to a fresh instance, in this repository, reading only."""
    command = [
        "claude", "-p", question, "--output-format", "json",
        "--max-turns", str(max_turns), "--no-session-persistence",
        # Both spellings the client documents for the command, because a
        # declined --cite is an instance citing by hand, which is the failure
        # this measures and must not be the harness's doing.
        "--allowedTools", "Read,Grep,Glob,Bash(python3 tools/*),Bash(srs-dd/spec:*),"
                          "Bash(python3 srs-dd/spec:*)",
    ]
    # implements: FR-SKILL-1050, CON-SKILL-010
    # A copy for the run, as the other two measurements take one. The
    # readings this tool makes of the project itself stay where the project
    # is: they are the harness asking, not the instance under measurement.
    lab = copied(ROOT)
    try:
        run = subprocess.run(command, capture_output=True, text=True, cwd=lab)
    finally:
        shutil.rmtree(lab.parent, ignore_errors=True)
    if run.returncode != 0:
        return None, "claude exited %d: %s" % (run.returncode, run.stderr.strip()[:200])
    # srs-end: FR-SKILL-1050, CON-SKILL-010
    try:
        payload = json.loads(run.stdout)
    except ValueError:
        return None, "claude printed something other than JSON"
    if payload.get("is_error"):
        return None, "claude reported %s: %s" % (payload.get("subtype", "an error"),
                                                 str(payload.get("result") or "")[:200])
    return payload.get("result") or "", None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--questions", default=QUESTIONS, metavar="FILE")
    parser.add_argument("--score", metavar="FILE",
                        help="score the answers in FILE (one JSON object per line, "
                             "with 'question' and 'answer') instead of asking an agent")
    parser.add_argument("--max-turns", type=int, default=24)
    parser.add_argument("--save", metavar="FILE",
                        help="append every answer to FILE as JSON lines, so a run can be re-scored")
    args = parser.parse_args(argv)

    model = json.loads(subprocess.run(
        [os.path.join(ROOT, COMMAND), "model"],
        capture_output=True, text=True, cwd=ROOT, check=True).stdout)
    pattern = identifier_pattern(model["areas"])

    if args.score:
        with open(args.score, encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        answers = [(row["question"], row["answer"], None) for row in rows]
    else:
        if shutil.which("claude") is None:
            sys.stderr.write("srs_cite_eval: no `claude` on the path — this measurement asks a "
                             "fresh Claude Code instance, and there is none to ask. Not run.\n")
            return 2
        answers = []
        for question in read_questions(args.questions):
            answer, problem = ask(question, args.max_turns)
            answers.append((question, answer, problem))
            if args.save and answer is not None:
                with open(args.save, "a", encoding="utf-8") as handle:
                    handle.write(json.dumps({"question": question, "answer": answer},
                                            ensure_ascii=False) + "\n")

    totals = {"cited": 0, "retyped": 0, "bare": 0}
    for question, answer, problem in answers:
        sys.stdout.write("Q: %s\n" % question)
        if problem:
            sys.stdout.write("   not answered — %s\n\n" % problem)
            continue
        cited, retyped, bare, unknown = score(answer, pattern)
        totals["cited"] += len(cited)
        totals["retyped"] += len(retyped)
        totals["bare"] += len(bare)
        sys.stdout.write("   cited %d, retyped %d, bare %d%s\n" % (
            len(cited), len(retyped), len(bare),
            ", not this project's: %s" % ", ".join(unknown) if unknown else ""))
        for rid in retyped:
            sys.stdout.write("   retyped: %s\n" % rid)
        for rid in bare:
            sys.stdout.write("   bare: %s\n" % rid)
        sys.stdout.write("\n")
    named = sum(totals.values())
    if named:
        sys.stdout.write("Records named: %d — cited as printed %d (%.0f%%), retyped %d (%.0f%%), bare %d (%.0f%%).\n"
                         % (named, totals["cited"], 100.0 * totals["cited"] / named,
                            totals["retyped"], 100.0 * totals["retyped"] / named,
                            totals["bare"], 100.0 * totals["bare"] / named))
    else:
        sys.stdout.write("Records named: 0.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
