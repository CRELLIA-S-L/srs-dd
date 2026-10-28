#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification gate — what the pre-commit hook and the pipeline run.

    python3 srs-dd/tools/srs_gate.py            check, regenerate, compare
    python3 srs-dd/tools/srs_gate.py --staged   the same, then the register's
                                         report on what the commit touches
    python3 srs-dd/tools/srs_gate.py --strict   warnings fail the checkers too

The checker runs, and where the project keeps them the grounds register's
and the architecture layer's checkers, each regenerating the file it
writes. Every file is regenerated before any is compared, and the gate
fails naming every one that differs from what git holds for it, or that
git does not hold at all. In a pipeline what git holds is the commit; in
the hook it is what is staged — one comparison serves both.

Exit codes: 0 passed · 1 a checker failed or a generated file is stale ·
2 could not run, or a checker could not.
"""

# file implements: NFR-SPEC-010, CON-SPEC-030

import os
import subprocess
import sys

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import srs_check                                            # noqa: E402

# The two optional layers' checkers sit beside this file only where the
# project keeps that layer. Imported here and not inside the run: whoever
# imports this module may have put this directory on the path for the length
# of that import alone.
try:
    import srs_grounds                                      # noqa: E402
except ImportError:
    srs_grounds = None
try:
    import srs_arch                                         # noqa: E402
except ImportError:
    srs_arch = None

# implements: FR-CI-180
# (checker, the file it writes, the configuration that says the project keeps it —
# None for the specification). What the shipped .gitattributes has to pin to LF.
GENERATED = (
    (srs_check, "specs/90-traceability.md", None),
    (srs_grounds, "grounds/90-dashboard.md", "grounds/grounds-config.json"),
    (srs_arch, "arch/90-map.md", "arch/arch-config.json"),
)
# srs-end: FR-CI-180


# Everything this gate says leaves through these two. While `_SINK` is None —
# which is every run of `main` — they write where the gate has always
# written, the checkers' own reports with them: called rather than run as
# children, each of them answers with its report and the gate puts it on the
# stream that report has always gone to.
_SINK = None


def emit(text):
    """Part of the gate's answer, exactly as given."""
    if _SINK is None:
        sys.stdout.write(text)
    else:
        _SINK[0].append(text)


def warn(text):
    """A line that belongs beside the answer rather than in it."""
    if _SINK is None:
        sys.stderr.write(text)
    else:
        _SINK[1].append(text)


def said(answered):
    """A checker's report, each part on the stream that part has always gone to."""
    text, aside, code = answered
    if aside:
        warn(aside + "\n")
    if text:
        emit(text + "\n")
    return code


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


# implements: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300
def stale(path):
    """Whether git holds something other than what was just written: nothing at all, or a
    copy differing from the index, which in a fresh checkout is the commit."""
    if git("ls-files", "--error-unmatch", "--", path).returncode != 0:
        return True
    return git("diff", "--quiet", "--", path).returncode != 0


def run_gate(strict, show):
    """Every checker the project keeps, then every file they wrote; a checker that fails
    stops the gate with its own exit code."""
    compared = []
    for checker, written, config in GENERATED:
        if config and not os.path.isfile(os.path.join(ROOT, config)):
            continue
        if checker is None:
            # The configuration says the project keeps this layer and the
            # checker of it is not beside this file: a half install, which
            # is the gate's own refusal and not a checker's finding.
            warn("srs_gate.py: %s says this project keeps that layer and its checker is not "
                 "beside this file — refresh the tooling.\n" % config)
            return 2
        code = said(checker.report(strict=strict))
        if code != 0:
            return code
        compared.append(written)
    found = [path for path in compared if stale(path)]
    for path in found:
        # A pipeline's log is read after the fact, and the difference is
        # what says whether the file is stale or the checker changed.
        if show:
            emit(git("--no-pager", "diff", "--", path).stdout.decode("utf-8", "replace"))
        warn("srs_gate.py: %s was regenerated and differs from what git holds — "
             "stage it and commit again.\n" % path)
    return 1 if found else 0
# srs-end: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300


# implements: FR-GND-310
def report_staged():
    """What the requirements this commit touches are staked on — a report, never a verdict:
    a refuted hypothesis may be what the committer is repairing. Every staged file counts."""
    if not os.path.isfile(os.path.join(ROOT, "grounds", "grounds-config.json")):
        return
    listing = git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACM")
    paths = [p for p in listing.stdout.decode("utf-8", "replace").split("\0") if p]
    if paths:
        # The report and not its verdict: what it ends on has never been the
        # commit's, and a register that cannot be read says so in its own text.
        said(srs_grounds.staked(paths))
# srs-end: FR-GND-310


def run(staged=False, strict=False):
    """The gate, as the hook and the pipeline run it: the whole verdict and nothing of the call."""
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        warn("srs_gate.py: this is not a git repository, and the gate compares "
             "what the checkers write with what git holds.\n")
        return 2
    code = run_gate(strict, show=not staged)
    if code == 0 and staged:
        report_staged()
    return code


def report(staged=False, strict=False):
    """The gate as a value: everything it and its checkers said, what belongs beside it, and a code."""
    global _SINK
    _SINK = ([], [])
    try:
        code = run(staged=staged, strict=strict)
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) else 2
    finally:
        text, aside = "".join(_SINK[0]), "".join(_SINK[1])
        _SINK = None
    return text.rstrip("\n"), aside.rstrip("\n"), code


def main(argv):
    flags = set(argv)
    unknown = sorted(flags - {"--staged", "--strict"})
    if unknown:
        warn("srs_gate.py: unknown flag %s — usage: python3 srs-dd/tools/srs_gate.py "
             "[--staged] [--strict]\n" % " ".join(unknown))
        return 2
    return run(staged="--staged" in flags, strict="--strict" in flags)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
