# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Run the checks this project registers, several at a time.

    srs-dd/spec checks

What is run is what the verification document names, which is the one list of
its own checks a project keeps. How many run at the same time is the project's
own declaration: a count, or as many as the machine can run at once, which is
what a project declaring nothing is read as declaring. A project whose checks
cannot run beside each other declares one.

A check that failed does not stop the ones after it. The answer names every
check that failed and says what it said; a check that passed is not named,
because a transcript of fifty-nine passes is not what the person who ran this
is reading it for.
"""

# file implements: FR-CI-240

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.ops.base.covers import Registered
from srs_cli.ops.base.repository import Repository
from srs_cli.read import check

SAYS = Voice("checks")
# What is kept of a failing check's own output, in lines, counted from the end:
# the answer is read by somebody who will open the check to see the rest.
KEPT = 20
# What a check that the system would not run is answered for with: the code a
# shell gives a file it could not execute, so that a reader who knows shells
# knows this one without being told.
UNRUNNABLE = 126
# implements: IF-CI-030
# The name a check reads to find the place it was given. A check that writes
# where it likes passes alone and fails beside another check that writes
# there too, so the place is handed down rather than agreed on.
PLACE = "SRS_DD_WORK"
# srs-end: IF-CI-030


# implements: FR-CI-250
# The one directory a reading of the project leaves out whatever the project
# says: a check that runs git moves the index and nothing else, and reading
# that would make every such check a change. The requirement records it as what
# this does not reach.
GIT = ".git"
# How many of the paths a run changed the answer carries, the rest counted: a
# run that emptied a directory is read by somebody who then opens the project.
NAMED = 20


class Snapshot:
    """What every file under a project holds, for comparison across a run."""

    def __init__(self, root: Path) -> None:
        """The project's own root, never a place handed to a check, which lies outside it."""
        self.root = root

    def __repr__(self) -> str:
        """The root, so a failure in a lab says which project was read."""
        return f"Snapshot({self.root})"

    def taken(self) -> dict[str, str]:
        """Each of the project's own files by what it holds, in a mapping of path to that.

        A file this cannot open is held by the reason instead, so one that
        became unreadable while the checks ran reads as changed rather than
        as gone.

        The project is asked what it counts as its own before anything is
        read, and what it leaves out is not opened at all: a project that
        compiles inside its working tree keeps thousands of files there that
        it has already said are not its content, and hashing them costs more
        than every file it does keep.
        """
        found: dict[str, Path] = {}
        for here, folders, files in os.walk(self.root):
            folders[:] = [name for name in folders if name != GIT]
            for name in files:
                path = Path(here) / name
                found[str(path.relative_to(self.root))] = path
        left_out = Repository(self.root).ignores(list(found))
        held: dict[str, str] = {}
        for named, path in found.items():
            if named in left_out:
                continue
            try:
                held[named] = hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError as refused:
                held[named] = f"unreadable: {refused.strerror or refused}"
        return held


class Moved:
    """What a run of the checks did to the project it was checking."""

    def __init__(self, before: dict[str, str], after: dict[str, str]) -> None:
        """The two readings of that project, in the order they were taken."""
        self.before = before
        self.after = after

    def __repr__(self) -> str:
        """How many paths differ, which is what the answer turns on."""
        return f"Moved({len(self.paths)})"

    @property
    def paths(self) -> list[str]:
        """A line per path the run added, removed or altered, in path order."""
        lines = []
        for name in sorted(set(self.before) | set(self.after)):
            if name not in self.before:
                lines.append(f"added {name}")
            elif name not in self.after:
                lines.append(f"removed {name}")
            elif self.before[name] != self.after[name]:
                lines.append(f"changed {name}")
        return lines

    @property
    def complaint(self) -> str:
        """What the run did, as the answer carries it: the paths under a line naming the fault."""
        paths = self.paths
        kept = paths[:NAMED]
        rest = len(paths) - len(kept)
        lines = [*kept, f"and {rest} more"] if rest else kept
        return "\n".join(["the run left the project other than it found it:", *(f"  {line}" for line in lines)])


# srs-end: FR-CI-250


class Check:
    """One file of checks, run as a child of this command, with what it said and how it ended."""

    def __init__(self, project: check.Project, named: str, under: Path) -> None:
        """The project it belongs to, the path that names it, and the root its own place is made under."""
        self.project = project
        self.named = named
        # implements: IF-CI-030
        # The path itself under the root, so that a person reading a kept
        # place after a failure can tell whose it was and no two checks are
        # given one place: a registered check is a file, so no registered
        # path stands inside another and the places cannot nest. Flattening
        # the separator instead would hand `tests/a/b.sh` and `tests/a-b.sh`
        # the same name.
        self.place = under / named
        # srs-end: IF-CI-030
        self.code = 0
        self.said = ""

    def __repr__(self) -> str:
        """The path, which is what every line of the answer names it by."""
        return f"Check({self.named})"

    def ran(self) -> Check:
        """Run it from the project's root, in a place of its own, keeping what it said and its code."""
        # implements: IF-CI-030
        # Made here rather than beside the others, so that a place exists for
        # exactly as long as the check it belongs to, and empty because it is
        # made and never found: a run reuses nothing.
        self.place.mkdir(parents=True)
        try:
            finished = subprocess.run(  # noqa: S603
                [str(self.project.root / self.named)],
                cwd=self.project.root,
                # implements: FR-CI-260
                # The two streams merged as they were written rather than one
                # after the other: a check's last line is what somebody reading
                # it would have read last, and a tool it drives writing to the
                # error stream would otherwise stand after the check's own
                # closing line.
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                # srs-end: FR-CI-260
                # implements: FR-CI-280
                # A check inherits what the run was handed unless it is given
                # something, and a check that reads a stream nobody will close
                # is a run that stops without failing: handed a closed one it
                # fails in milliseconds and names itself.
                stdin=subprocess.DEVNULL,
                # srs-end: FR-CI-280
                text=True,
                check=False,
                env={**os.environ, PLACE: str(self.place)},
            )
            # srs-end: IF-CI-030
        except OSError as refused:
            # A registered file the system will not run: no executable bit, no
            # interpreter line, a name that is no longer a program. It is a
            # check that failed and is answered for as one — raised from here
            # it would take down the checks beside it, and the run goes past
            # the first that failed.
            self.code = UNRUNNABLE
            self.said = f"{self.named} could not be run: {refused.strerror or refused}"
            return self
        self.code = finished.returncode
        self.said = finished.stdout
        return self

    @property
    def failed(self) -> bool:
        """Whether this check ended on anything other than nothing to report."""
        return self.code != 0

    # implements: FR-CI-260
    @property
    def quiet(self) -> bool:
        """Whether it ended on nothing to report and said nothing of what it established.

        The line looked for begins with the check's own name, which is its
        file without the extension: a check that ended on nothing and printed
        nothing, or printed the voice of a command it drove, is one a reader
        of a green run cannot tell from a check whose filter matched nothing.
        """
        if self.failed:
            return False
        lines = [line for line in self.said.split("\n") if line.strip()]
        return not lines or not lines[-1].startswith(Path(self.named).stem)

    # srs-end: FR-CI-260

    @property
    def complaint(self) -> str:
        """What this check said, as the answer carries it: the end of its output, under its name."""
        tail = [line for line in self.said.split("\n") if line.strip()][-KEPT:]
        if not tail:
            # Said rather than left as a colon with nothing under it: a reader
            # of the answer cannot otherwise tell a check that printed nothing
            # from output this lost on the way.
            return f"{self.named} failed, ending on {self.code}, saying nothing"
        return "\n".join([f"{self.named} failed, ending on {self.code}:", *(f"  {line}" for line in tail)])


class Batch:
    """Every check one project registers, run at the width that project declared."""

    def __init__(self, project: check.Project) -> None:
        """The project whose checks are run, read for what it registered and how wide."""
        self.project = project
        self.registered = Registered(project)

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose checks were run."""
        return f"Batch({self.project.root})"

    def answer(self) -> Answer:
        """Run them all and say which failed, or refuse the call with nothing run."""
        wrong = self.registered.refusal()
        if wrong is not None:
            return SAYS.refuses(wrong)
        at_once = check.Configuration.load(self.project).at_once
        under = Path(tempfile.mkdtemp(prefix="srs-checks-"))
        checks = [Check(self.project, named, under) for named in self.registered.named]
        # implements: FR-CI-250
        project = Snapshot(self.project.root)
        before = project.taken()
        with ThreadPoolExecutor(max_workers=at_once) as pool:
            ran = list(pool.map(Check.ran, checks))
        moved = Moved(before, project.taken())
        changed = moved.paths
        # srs-end: FR-CI-250
        failed = [one for one in ran if one.failed]
        # implements: FR-CI-260
        # Beside the answer and not in it: the rule is this framework's way of
        # writing a check rather than anything a project agreed to, so it is
        # said and the run is left as the checks left it.
        quiet = [one.named for one in ran if one.quiet]
        aside = ""
        if quiet:
            aside = "\n".join(
                ["these checks passed without saying what they established:", *(f"  {named}" for named in quiet)]
            )
        # srs-end: FR-CI-260
        counted = f"{len(ran)} checks at {at_once} at a time, {len(failed) or 'none'} failed"
        if not failed:
            # Nothing to come back to: what the places hold is of interest only
            # where a check failed in one of them.
            shutil.rmtree(under, ignore_errors=True)
        said = [one.complaint for one in failed] + ([moved.complaint] if changed else [])
        if not said:
            return Answer(text=counted, data={"checks": len(ran), "failed": [], "at_once": at_once}, aside=aside)
        data = {"checks": len(ran), "failed": [one.named for one in failed], "at_once": at_once}
        if changed:
            data["changed"] = changed
        if failed:
            counted = f"{counted}; what they left is under {under}"
            data["left"] = str(under)
        return Answer(text="\n\n".join([*said, counted]), data=data, severity=1, aside=aside)


# implements: FR-DB-020, FR-DB-040
@operation
class Checks:
    """Run the checks this project registers, several at a time."""

    name = "checks"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """Nothing of its own: what is run and how wide are both the project's own declarations."""

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Run every check the verification document names."""
        try:
            return Batch(check.HERE).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
