# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gate: what the pre-commit hook and the pipeline run.

    srs-dd/spec gate            check, regenerate, compare
    srs-dd/spec gate --staged   the same, then the register's report on what
                                the commit touches
    srs-dd/spec gate --strict   warnings fail the checkers too

The specification's checker runs, and where the project keeps them the grounds
register's and the architecture layer's, each regenerating the file it writes.
Every file is regenerated before any is compared, and the gate fails naming
every one that differs from what git holds for it, or that git does not hold
at all. In a pipeline what git holds is the commit; in the hook it is what is
staged — one comparison serves both.

Exit codes: 0 passed · 1 a checker failed or a generated file is stale ·
2 could not run, or a checker could not.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from types import ModuleType

from srs_cli.surface import REFUSED, Answer, operation
from srs_cli.tools import tool

PROGRAM = "spec gate"

# implements: FR-CI-180
# (the checker, the file it writes, the configuration that says the project
# keeps it — None for the specification). What the shipped .gitattributes has
# to pin to LF.
GENERATED = (
    ("srs_check", "specs/90-traceability.md", None),
    ("srs_grounds", "grounds/90-dashboard.md", "grounds/grounds-config.json"),
    ("srs_arch", "arch/90-map.md", "arch/arch-config.json"),
)
# srs-end: FR-CI-180


def checker(name: str) -> ModuleType | None:
    """The checker of that name, or nothing where this project does not have it.

    The two optional layers' checkers are installed only where the project
    keeps that layer, and a configuration that says it does with no checker
    beside it is a half install rather than a finding of anybody's.
    """
    try:
        return tool(name)
    except ImportError:
        return None


def root() -> Path:
    """The repository the gate was run in, as the checkers compute it."""
    return Path(tool("srs_check").ROOT)


def git(*args: str) -> subprocess.CompletedProcess[bytes]:
    """One git command in this repository, its output held rather than printed."""
    return subprocess.run(  # noqa: S603 — git, by name, with no shell
        ["git", *args],  # noqa: S607 — found on the path, as every tool here finds it
        cwd=root(),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
    )


class Gate:
    """One run of the gate: what the checkers said, what is stale, and the verdict."""

    text: list[str]
    aside: list[str]

    def __init__(self, *, staged: bool = False, strict: bool = False) -> None:
        """A run comparing against the index or against the commit, strict or not."""
        self.staged = staged
        self.strict = strict
        self.text = []
        self.aside = []

    def answer(self) -> Answer:
        """The whole of what this run said, and the number the commit's verdict is."""
        if git("rev-parse", "--is-inside-work-tree").returncode != 0:
            return Answer(
                aside=f"{PROGRAM}: this is not a git repository, and the gate compares "
                "what the checkers write with what git holds.",
                severity=REFUSED,
            )
        code = self.run()
        if code == 0 and self.staged:
            self.staked()
        return Answer(text="\n".join(self.text).rstrip("\n"), aside="\n".join(self.aside).rstrip("\n"), severity=code)

    def said(self, report: tuple[str, str, int]) -> int:
        """A checker's report, each part kept where that part has always gone."""
        text, aside, code = report
        if aside:
            self.aside.append(aside)
        if text:
            self.text.append(text)
        return code

    # implements: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300
    def run(self) -> int:
        """Every checker the project keeps, then every file they wrote.

        A checker that fails stops the gate with its own exit code, because
        what it found is what has to be read first.
        """
        compared = []
        for name, written, config in GENERATED:
            if config and not (root() / config).is_file():
                continue
            kept = checker(name)
            if kept is None:
                self.aside.append(
                    f"{PROGRAM}: {config} says this project keeps that layer and its checker "
                    "is not installed — refresh the tooling."
                )
                return REFUSED
            code = self.said(kept.report(strict=self.strict))
            if code != 0:
                return code
            compared.append(written)
        return self.compare(compared)

    def compare(self, written: list[str]) -> int:
        """Whether git holds what the checkers just wrote, naming every file it does not."""
        found = [path for path in written if self.stale(path)]
        for path in found:
            # A pipeline's log is read after the fact, and the difference is
            # what says whether the file is stale or the checker changed.
            if not self.staged:
                self.text.append(git("--no-pager", "diff", "--", path).stdout.decode("utf-8", "replace"))
            self.aside.append(
                f"{PROGRAM}: {path} was regenerated and differs from what git holds — stage it and commit again."
            )
        return 1 if found else 0

    def stale(self, path: str) -> bool:
        """Whether git holds something other than what was just written.

        Nothing at all, or a copy differing from the index — which in a fresh
        checkout is the commit.
        """
        if git("ls-files", "--error-unmatch", "--", path).returncode != 0:
            return True
        return git("diff", "--quiet", "--", path).returncode != 0

    # srs-end: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300

    # implements: FR-GND-310
    def staked(self) -> None:
        """What the requirements this commit touches are standing on.

        A report, never a verdict: a refuted hypothesis may be what the
        committer is repairing. Every staged file counts.
        """
        register = checker("srs_grounds")
        if register is None or not (root() / "grounds" / "grounds-config.json").is_file():
            return
        listing = git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACM")
        paths = [p for p in listing.stdout.decode("utf-8", "replace").split("\0") if p]
        if paths:
            self.said(register.staked(paths))

    # srs-end: FR-GND-310


# implements: FR-DB-020, FR-DB-040
# The operation a hook and a pipeline run, and the one whose answer is a
# verdict: everything the checkers said belongs to it, which is why they are
# asked for their reports rather than run where they would write past it.
@operation
class GateOperation:
    """Run the checkers and compare every generated file with what git holds."""

    name = "gate"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """What is compared, and what a warning is worth."""
        parser.add_argument("--staged", action="store_true", help="and what the staged files are staked on")
        parser.add_argument("--strict", action="store_true", help="a warning fails the checkers too")

    def run(self, args: argparse.Namespace) -> Answer:
        """Run the gate and answer with the whole of what it and the checkers said."""
        return Gate(staged=args.staged, strict=args.strict).answer()


# srs-end: FR-DB-020, FR-DB-040
