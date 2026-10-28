#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Freeze the specification: write the baseline row.

    python3 srs-dd/tools/srs_baseline.py 1.2.0 --dry-run
    python3 srs-dd/tools/srs_baseline.py 1.2.0

It writes version, date and what changed into `specs/92-baselines.md` and stops:
committing and any `spec/vX.Y.Z` tag are yours, and the row is what makes the
baseline. Where the tag came first, the row describes that revision. A baseline is
not a release.

Exit codes: 0 written · 2 refused, the log untouched — outside a dry run the
checker it ran may have regenerated the matrix first.
"""

# file implements: FR-SPEC-010, INV-SPEC-030, INV-SPEC-040, CON-SPEC-030
# file implements: NFR-SPEC-010

import argparse
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True                              # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "srs-dd", "tools"))

# The model, not the viewer: the row and the log are what this command needs,
# and the page it would otherwise drag in has nothing to do with a baseline.
import srs_view_model                                       # noqa: E402

CHECKER = os.path.join(ROOT, "srs-dd", "tools", "srs_check.py")
BASELINES = os.path.join(srs_view_model.SPECS, "92-baselines.md")
MATRIX = os.path.join(srs_view_model.SPECS, "90-traceability.md")

EMPTY_NOTE = "*No baselines yet.*\n"


def refused(message):
    """A refusal, in the form every caller of `report` gets it: nothing on the
    stream the row would have gone to, and the reason on the other."""
    return "", "srs-baseline: %s" % message, 2


def read(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def relative(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def report(version, date=None, dry_run=False):
    """The row written, or the reason it was not, as text and an exit code.

    Returned rather than written: the command's operation answers with a
    value, and `main` is the same report written to the stream the number
    picks.
    """
    version = version.lstrip("v")
    if not re.match(r"^\d+\.\d+\.\d+$", version):
        return refused("%s is not a version of the form X.Y.Z" % version)

    try:
        baselines = read(BASELINES)
    except OSError as exc:
        return refused("there is no baseline log to write to: %s" % exc)
    if version in srs_view_model.logged_baselines():
        return refused("%s is already in %s; there is nothing to write"
                       % (version, relative(BASELINES)))

    # The checker runs first because it also regenerates the matrix, so both files go
    # into one commit; its output is captured so a refusal carries the reasons. A dry
    # run writes nothing, the matrix included.
    # implements: FR-SPEC-060
    command = [sys.executable, CHECKER] + (["--no-write"] if dry_run else [])
    probe = subprocess.Popen(command, cwd=ROOT,
                             stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT)
    output = probe.communicate()[0].decode("utf-8", "replace")
    # srs-end: FR-SPEC-060
    if probe.returncode != 0:
        return refused("the checker does not pass; nothing was written\n%s"
                       % output.rstrip())
    lines = [output.rstrip("\n")]

    try:
        row = srs_view_model.baseline_row(version, date)
    except srs_view_model.ViewError as exc:
        return refused("%s" % exc)
    anchor = re.search(r"^\|---\|---\|---\|---\|$", baselines, re.M)
    if not anchor:
        return refused("%s has no table to add a row to" % relative(BASELINES))
    logged = baselines[:anchor.end()] + "\n" + row + baselines[anchor.end():]
    logged = logged.replace("\n" + EMPTY_NOTE, "\n", 1)

    lines.append("  %s" % row.strip())
    # implements: FR-SPEC-060
    if dry_run:
        lines.append("")
        lines.append("Dry run: nothing was written.")
        return "\n".join(lines), "", 0
    # srs-end: FR-SPEC-060
    write(BASELINES, logged)

    files = [relative(BASELINES)]
    if os.path.exists(MATRIX):
        files.append(relative(MATRIX))
    lines.append("")
    lines.append("Written. Commit %s — that commit is the baseline."
                 % " and ".join(files))
    lines.append("A tag is optional; where you want one it is `spec/v%s`, on that "
                 "same commit." % version)
    return "\n".join(lines), "", 0


def main():
    parser = argparse.ArgumentParser(
        description="Write the row that freezes the specification.")
    parser.add_argument("version", help="the baseline, e.g. 1.2.0")
    parser.add_argument("--date", metavar="YYYY-MM-DD",
                        help="baseline date; today, or the tag's own date "
                             "where the tag was made first")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the row and write nothing")
    args = parser.parse_args()

    text, aside, code = report(args.version, args.date, args.dry_run)
    if aside:
        sys.stderr.write(aside + "\n")
    if text:
        sys.stdout.write(text + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
