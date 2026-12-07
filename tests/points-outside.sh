#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# What a file this repository keeps may point at: the addresses it declares as
# its own, the ones that exist to be examples, and nothing else.
#
# file implements: FR-CI-270
#
# This repository is published, and a measurement taken over somebody's
# project gives the framework no right to name it or to write down where it
# sits. The principle is SRS-DD-ART-100's and ART-070's, and an article binds
# without being checked; this file is the half a check can hold.
#
# What it does not reach, said rather than left implied. A project's bare
# name, with no address and no path, is not detectable: a check refusing one
# would have to write down what it forbids. And the declaration below is read
# as a list of prefixes, so a name that extends a permitted one — a sibling
# repository under the same owner — passes; the names it is written against
# are the ones that do not extend anything here.
set -eo pipefail
cd "${1:-$(dirname "$0")/..}"

python3 - <<'PY'
import io
import os
import re
import subprocess
import sys

# An address with a host anybody could reach: a dotted name ending in
# letters. A format string and a prefix a page is searched for name no host,
# and neither is an address of anything.
ADDRESS = re.compile(r"https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}[^\s\"'`)\],]*")
# A path into somebody's home directory, which is where the machine a file
# was written on shows through.
HOMEWARD = re.compile(r"(?:/Users/|/home/|/root/|~/)[A-Za-z0-9._/-]+")

# What this repository permits itself to point at, and why each one is
# permitted. The declaration is this repository's own and ships nowhere: a
# target that received it would be held to a stranger's list. It stands at the
# top of the check rather than in a file beside it, which is the shape
# ADR-0032 settled for an exception only one check reads.
PERMITTED = (
    # This repository, by each address it is reached at.
    "https://github.com/CRELLIA-S-L/srs-dd",
    "https://raw.githubusercontent.com/CRELLIA-S-L/srs-dd/",
    "https://crellia-s-l.github.io/srs-dd/",
    # The one project outside this one that this repository names: the
    # framework's user, named on the landing page and cloned by the pipeline
    # that proves an install against a repository that already has code.
    "https://github.com/CRELLIA-S-L/crawl-call",
    # Addresses that exist to be examples: a domain reserved for the purpose,
    # a forge path with a made-up owner, and a form whose parts are written
    # as the places they stand for.
    "https://example.invalid",
    "https://gitlab.com/acme/",
    "https://github.com/<owner>/",
    # A convention named where it is followed, and an XML namespace, which is
    # a name rather than a place.
    "https://keepachangelog.com/",
    "http://www.w3.org/",
    # A path of somebody's own, in the case that proves a reading keeps one
    # out of what it publishes.
    "/home/somebody",
)


def outside(path, lines=None):
    """What the lines of one file point at that this repository has not declared."""
    found = []
    source = lines if lines is not None else io.open(path, encoding="utf-8").read().split("\n")
    for number, line in enumerate(source, 1):
        for pattern in (ADDRESS, HOMEWARD):
            for hit in pattern.findall(line.rstrip("\n")):
                if not hit.startswith(PERMITTED):
                    found.append((path, number, hit))
    return found


def kept(root):
    """The files that directory keeps: the ones its own repository holds, or every file under it.

    The repository is asked only where the directory is the top of one, so a
    lab standing inside this working tree is read as the files that are there
    rather than as the files this repository tracks — which is none of them,
    and a check that read none would pass having read nothing.
    """
    top = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True, check=False)
    if top.returncode == 0 and os.path.realpath(top.stdout.strip()) == os.path.realpath(root):
        listed = subprocess.run(["git", "-C", root, "ls-files", "-z"],
                                capture_output=True, text=True, check=True)
        return sorted(name for name in listed.stdout.split("\0") if name)
    walked = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [name for name in dirs if name != ".git"]
        walked += [os.path.relpath(os.path.join(base, name), root) for name in names]
    return sorted(walked)


# --- The cases this check cannot be held to from outside: what it permits,
# --- what it refuses, and the two shapes that look like an address and are
# --- none. `checker-rules.sh` runs it against a target of its own, which
# --- reaches the refusal and nothing of the declaration.
#
# What this check refuses cannot stand here as a literal: a file holding one
# is a file that points outside, and this check reads its own source like any
# other. Each is composed from its parts, as the line-width check composes
# the line that is too wide.
ELSEWHERE = "https://%s/%s/%s" % ("github.com", "somebody", "their-app")
HOMEWARDS = "/%s/%s/work/their-app/specs" % ("Users", "somebody")
TWO = ["https://%s.%s" % (word, "example.org") for word in ("one", "two")]
assert outside("case.md", ["see https://github.com/CRELLIA-S-L/srs-dd/blob/main/README.md"]) == [], \
    "an address of this repository is what the declaration is for"
assert outside("case.md", ["see https://github.com/CRELLIA-S-L/crawl-call#readme"]) == [], \
    "the project the landing page names is the one project outside this one"
assert outside("case.md", ["see https://example.invalid/blob/main/src/app.py"]) == [], \
    "an address that exists to be an example points nowhere"
assert outside("case.md", ["cloned from " + ELSEWHERE]) == [("case.md", 1, ELSEWHERE)], \
    "somebody else's project is what this check exists to refuse"
assert outside("case.md", ["measured at " + HOMEWARDS]) == [("case.md", 1, HOMEWARDS)], \
    "a path into a home directory is the machine showing through"
assert outside("case.sh", ['  "private_note": "/home/somebody/a path of their own"']) == [], \
    "the path a case publishes is declared, and is nobody's"
assert outside("case.py", ['url = "https://%s/%s" % (host, repo)']) == [], \
    "a format string names no host"
assert outside("case.sh", ['if grep -q "https://cdn" index.html; then']) == [], \
    "a prefix a page is searched for names no host either"
# Two on one line, so a finding is each of them rather than the first.
assert len(outside("case.md", ["%s and %s" % (TWO[0], TWO[1])])) == 2, \
    "each address of a line is its own finding"
print("points-outside: an address of ours, of the named project, of nowhere, of somebody else, "
      "a home path, a declared path, two shapes that are no address, and two on one line")

wrong = []
for path in kept("."):
    try:
        wrong += outside(path)
    except (UnicodeDecodeError, OSError):
        continue

for path, number, hit in wrong:
    sys.stderr.write(
        "points-outside: %s:%d points at %s, which this repository has not declared as one of its "
        "own — take it out, or declare it in tests/points-outside.sh (FR-CI-270)\n" % (path, number, hit))
if wrong:
    sys.exit(1)
sys.stdout.write("points-outside: no file this repository keeps names an address or a home path "
                 "it has not declared\n")
PY
