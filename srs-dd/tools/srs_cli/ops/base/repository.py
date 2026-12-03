# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The repository a call was made in, and what an operation asks of it."""

from __future__ import annotations

import subprocess
from pathlib import Path

from srs_cli.base.tools import SHIPPED

# What a command that could not find git at all ends on: the shell's own
# number for that, because a caller reads a code and this is not one git
# could have exited with.
ABSENT = 127


# implements: FR-CI-010, FR-SPEC-020
# One object for the repository, and its operations are the questions the
# callers have rather than the git commands that answer them: the gate asks
# whether a file is held and whether it differs, the dating asks for one log
# of the whole specification. Written out per plugin, those were two runners
# of `git` differing in what they returned and in what they raised, and the
# plumbing stood in the middle of a method about staleness.
#
# Nothing here raises. A non-zero exit, a directory that is no work tree, a
# history too shallow to read and a machine with no git are each an answer
# the caller turns into a sentence.
class Repository:
    """The project a call was made in: where it is, and what git says about it."""

    def __init__(self, path: Path | None = None) -> None:
        """The project at that path, or the one this command was installed in."""
        self.path = path if path is not None else SHIPPED.project

    # Read off this package's own location rather than asked of a tool. Three
    # plugins asked three different tools for it and a fourth computed it,
    # and all four agreed — measured — because every one of them derives it
    # from the file it is written in. The reading that needs no tool is the
    # one that still answers in a project keeping neither optional layer.
    def __repr__(self) -> str:
        """The path, so a failure in a lab says which tree was being read."""
        return f"Repository({self.path})"

    def _git(self, *args: str, said: str | None = None) -> subprocess.CompletedProcess[str]:
        """One git command in this repository, its output held rather than printed.

        What is said to it is for the commands that take a list too long to
        hand over as arguments. A character the encoding will not carry is
        replaced rather than raised, here as in what git says back, so a path
        no encoding holds is handed over altered and answered for as some
        other path — which is why a caller matches what came back against
        what it sent rather than trusting the order.
        """
        try:
            return subprocess.run(  # noqa: S603 — git, by name, with no shell
                ["git", *args],  # noqa: S607 — found on the path, as every tool here finds it
                cwd=self.path,
                input=said,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                errors="replace",
                check=False,
            )
        except OSError:
            return subprocess.CompletedProcess(args=("git", *args), returncode=ABSENT, stdout="", stderr="")

    def is_a_repository(self) -> bool:
        """Whether git reads this directory as a work tree at all."""
        return self._git("rev-parse", "--is-inside-work-tree").returncode == 0

    def is_shallow(self) -> bool | None:
        """Whether the clone holds a cut history; nothing where git could not answer."""
        answer = self._git("rev-parse", "--is-shallow-repository")
        if answer.returncode != 0:
            return None
        return answer.stdout.strip() == "true"

    def holds(self, path: str) -> bool:
        """Whether git has that path at all, staged or committed."""
        return self._git("ls-files", "--error-unmatch", "--", path).returncode == 0

    def differs(self, path: str) -> bool:
        """Whether what is on disk at that path is other than what git holds for it."""
        return self._git("diff", "--quiet", "--", path).returncode != 0

    def difference(self, path: str) -> str:
        """What changed at that path, as a person reads a diff."""
        return self._git("--no-pager", "diff", "--", path).stdout

    def staged(self) -> list[str]:
        """The paths this commit adds, copies or changes, as git lists them."""
        listing = self._git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACM")
        return [path for path in listing.stdout.split("\0") if path]

    def tags(self, pattern: str) -> list[str] | None:
        """The tags matching that pattern; nothing where git could not be asked at all.

        Nothing and an empty list are two answers: a repository with no such
        tag has been read, and one git could not read has not, which is a
        finding of the checker's own.
        """
        listed = self._git("tag", "-l", pattern)
        return None if listed.returncode != 0 else listed.stdout.split()

    # implements: FR-SPEC-240
    # Over every commit of every branch rather than over the files git holds
    # now: a record added and deleted again was published all the same, and
    # what the rule about a dead number protects is a reference from an old
    # discussion, which is older than the current state of any file.
    def matched(self, pattern: str, paths: list[str]) -> bool | None:
        """Whether any commit of this repository added or removed a line matching that pattern under those paths.

        A pattern and a path rather than a word anywhere, because the
        question is always about a line in a place: the identifier of a
        record occurs in another record's reasons, in a decision and in a
        suite's fixture, and none of those is the record. Nothing where this
        is no repository at all: a project outside git has published nothing,
        and that is an answer rather than a failure. `None` where git was
        asked and could not say, which is not the same answer as no.
        """
        if not self.is_a_repository():
            return False
        found = self._git("log", "--all", "-G", pattern, "--format=%H", "-1", "--", *paths)
        return None if found.returncode != 0 else bool(found.stdout.strip())

    # srs-end: FR-SPEC-240

    # implements: FR-CI-250
    # Asked of every path at once rather than of each in turn: one call answers
    # for the three thousand paths a compiled project keeps under its root,
    # where a call per path would cost more than reading them all. Each answer
    # is asked for with the file the rule was written in, because which rules
    # are the project's own cannot be read off the paths they match.
    FIELDS = 4

    def ignores(self, paths: list[str]) -> set[str]:
        """Which of those paths the project itself declares are not its content.

        A rule the project wrote, and no other. Git answers from every rule
        it has, which for a project standing inside a repository it does not
        own includes that repository's — and a tree told to ignore files of
        some name never said anything about this project's files of that
        name. So the file each rule was written in is asked for too, and an
        answer counts only where that file stands inside the project: a rule
        in the project's own directory or under it, and not one from the
        tree around it, nor one from a file outside the work tree
        altogether, which is one person's machine and not the project at
        all — the reading must not turn on who ran it.

        None of them where this is no repository at all or where git could
        not be asked: a project that declares nothing leaves nothing out,
        which is the reading as it stood before anybody asked. A path whose
        name the encoding will not carry is handed over altered and comes
        back unnamed, so it is not among them either, and the paths beside it
        are answered for as they would have been.

        A path the declaration matches and the project holds all the same is
        not among them — git answers for a path in its index that it is not
        excluded, and a file staged and never committed is in its index. So a
        project that keeps a generated file of its own under a pattern of its
        own keeps it in this reading too.
        """
        if not paths:
            return set()
        # Where the project stands under the repository's own root, as the
        # prefix every source git names is written against. Empty where the
        # two are the same directory, which is the ordinary project.
        where = self._git("rev-parse", "--show-prefix")
        if where.returncode != 0:
            return set()
        inside = where.stdout.strip()
        asked = self._git("check-ignore", "-z", "-v", "--stdin", said="\0".join(paths) + "\0")
        said = asked.stdout.split("\0")
        answers = zip(said[0 :: self.FIELDS], said[self.FIELDS - 1 :: self.FIELDS], strict=False)
        # A source git writes as an absolute path stands outside the work
        # tree, whatever the prefix: the file every repository on one machine
        # is read against, which no project declared.
        return {path for source, path in answers if not source.startswith("/") and source.startswith(inside)}

    # srs-end: FR-CI-250

    def history(self, paths: list[str]) -> str | None:
        """Every revision that added or changed those paths, oldest first, with its date and its diff.

        One pass over the whole history, because a revision-by-revision walk
        costs a `git show` per file per revision. Nothing where git could not
        read it.
        """
        log = self._git("log", "--reverse", "--format=%x00%ad", "--date=short", "-p", "--diff-filter=AM", "--", *paths)
        return None if log.returncode != 0 else log.stdout


# srs-end: FR-CI-010, FR-SPEC-020
