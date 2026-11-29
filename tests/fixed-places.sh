#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# A check names no fixed place to work: every source file this repository's
# declared test roots hold is read for a path under the system's temporary
# directory.
#
# file implements: INV-CI-010
# file verifies: INV-CI-010
#
# Read off the source files the declared test roots hold rather than off the
# registry, so that a check written tomorrow is covered the day it lands: the
# registry names the files the operation runs, and a file of checks is also a
# module one of those runs and a helper it drives, each of which inherits the
# place that run was handed and collides in it the same way. Over the text
# of the file and nowhere near its structure: the first version of this rule
# tried to skip what a heredoc writes into a fixture, mistook a `<<'MD'` inside
# a comment for the opening of one, and reported fourteen files that were fine.
# An absolute rule has no parser to be wrong about.
set -eo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import io
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "srs-dd/tools")
from srs_cli.read import check

# What the rule refuses, assembled from its pieces rather than written out.
# This file is itself a registered check, so the rule holds over it, and the
# one file in the repository that has to name the system's temporary directory
# is the one file that may not. A path assembled while a file runs is invisible
# to this rule, which INV-CI-010 accepts as its weakness; here that weakness is
# what lets the rule be stated inside its own subject.
TMP = "/" + "tmp"
NAME = "TMPDIR"
FOLDERS = "/var/" + "folders/"

# The fallback the rule permits, in both spellings a shell gives it and in the
# one Python gives it: the place is handed down, and a check somebody runs on
# its own still has somewhere to write.
FALLBACK = re.compile(r"\$\{SRS_DD_WORK:?-%s\}"
                      r"|os\.environ\.get\(\s*[\"']SRS_DD_WORK[\"']\s*,\s*[\"']%s[\"']\s*\)" % (TMP, TMP))
# That directory by every name it answers to: the environment's name for it,
# where macOS keeps it, the path under the private root it is reached by there,
# and the path itself where nothing of a check's own stands in front of it.
SHARED = re.compile(r"\$\{?%s\b|%s|/private%s(?![\w-])|(?<![\w$}./])%s(?![\w-])"
                    % (NAME, FOLDERS, TMP, TMP))


def named(lines):
    """[(line number, what it names)] for every line of those that names a shared place.

    The fallback is taken out of the line before it is read, so that the one
    permitted spelling is permitted where it stands and nowhere else: a line
    carrying the fallback and a bare path as well is still red.
    """
    found = []
    for number, line in enumerate(lines, 1):
        hit = SHARED.search(FALLBACK.sub("", line.rstrip("\n")))
        if hit:
            found.append((number, hit.group(0)))
    return found


# --- Negation first, over lines rather than a lab: a named path, a fallback of
# --- some other name and the environment's own name are red, while the two
# --- spellings of the permitted fallback, a path of the check's own ending in
# --- that word, that name assigned rather than read, and a place nobody named
# --- are not.
assert named(["LAB=%s/srs-arch" % TMP]) == [(1, TMP)], "a path under it is named"
assert named(["cd /private%s/srs-arch" % TMP]) == [(1, "/private" + TMP)], "the same directory by its other name"
assert named(["LAB=%ssrs-arch" % FOLDERS]) == [(1, FOLDERS)], "where macOS keeps it"
assert named(["cp x $%s/y" % NAME]) == [(1, "$" + NAME)], "and the name the environment gives it"
assert named(["WORK=${SRS_DD_WORK:-%s}" % TMP]) == [], "the fallback is what the rule permits"
assert named(["WORK=${SRS_DD_WORK-%s}" % TMP]) == [], "in either spelling of the same fallback"
assert named(['WORK = os.environ.get("SRS_DD_WORK", "%s")' % TMP]) == [], "and in Python's spelling of it"
assert named(["WORK=${OTHER:-%s}" % TMP]) == [(1, TMP)], "a fallback of another name is not that fallback"
assert named(["WORK=${SRS_DD_WORK:-%s}; cd %s" % (TMP, TMP)]) == [(1, TMP)], \
    "a line carrying the fallback and a bare path as well is red"
assert named(['mkdir -p "$FETCH/tmp"']) == [], "a directory of the check's own ending in that word is not it"
assert named(['%s="$FETCH/tmp"' % NAME]) == [], "and pointing that name at one is how a check keeps its own"
assert named(["rm -rf ./tmp"]) == [], "nor is a relative one"
assert named(["lab=$(mktemp -d)"]) == [], "a place nobody named is the shape this rule asks for"
# The quote closed before the slash reads as a path of its own, and the rule
# says so: the direction it errs in is a line somebody rewords, never a line
# that quietly passes.
assert named(['cd "%s"' % TMP]) == [(1, TMP)], "a quoted absolute path is named"
assert named(['cd "$WORK"%s' % TMP]) == [(1, TMP)], "and so is one the rule cannot tell from it"
assert named(["x", "cd %s" % TMP]) == [(2, TMP)], "the line is the one the path is on"
sys.stdout.write("fixed-places: a named path, that directory's other names, a fallback of another name and a "
                 "bare path beside the permitted one are red, and the fallback, a check's own directory and an "
                 "unnamed place are not\n")

# --- Then the repository.
# The engine's own reading of the roots this project declares, test roots
# alone: the files under them are the checks and what the checks are made of,
# while the files under the code roots are what they check.
sources = check.Sources(check.Configuration.load(check.HERE), check.HERE)
checks = sorted(set(sources.paths()) - set(sources.code_paths()))
assert checks, "the declared test roots hold no file of checks"
found = []
for path in checks:
    with io.open(check.HERE.root / path, encoding="utf-8") as handle:
        found += [(path, number, said) for number, said in named(handle)]

for path, number, said in found:
    sys.stderr.write("fixed-places: %s:%d names %s, which every check that runs beside it shares — write under "
                     "the directory the run hands it, $SRS_DD_WORK (INV-CI-010)\n" % (path, number, said))
if found:
    sys.exit(1)
sys.stdout.write("fixed-places: no source file under the test roots names a place it would share with the "
                 "checks beside it (%d read)\n" % len(checks))
PY
