# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write into each requirement the date its identifier first appeared.

    srs-dd/spec dates             date what is undated
    srs-dd/spec dates --dry-run   say what would be written

The date git already holds, written into the block once so later readings come
off the file. A requirement that carries `created` is left alone, so a second
run costs nothing. The one operation that writes requirement blocks, run by a
person and never by a gate, a hook or an installer.
"""

# file implements: FR-SPEC-020

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path
from types import ModuleType

from srs_cli import parse
from srs_cli.surface import REFUSED, Answer, operation
from srs_cli.tools import tool

RE_ADDED = re.compile(r"^\+### ([A-Za-z][A-Za-z0-9]*-[A-Za-z][A-Za-z0-9_]*-\d+)\s")  # implements: IF-SPEC-040
RE_CREATED = re.compile(r"^\s*created\s*:")


def spec_checker() -> ModuleType:
    """The specification checker, which says which files are the specification and what is in them.

    Reached by name rather than imported, for the reason `srs_cli.tools`
    gives, and when it is wanted rather than when this module is discovered.
    """
    return tool("srs_check")


class History:
    """What git remembers of a specification: the date each identifier first appeared.

    One pass over the whole history, because a revision-by-revision walk costs
    a `git show` per file per revision.
    """

    born: dict[str, str]
    problem: str | None

    def __init__(self, paths: list[str]) -> None:
        """Read the first appearance of every identifier in those files, or why it could not be read."""
        self.born: dict[str, str] = {}
        self.problem: str | None = None
        self._read(paths)

    @staticmethod
    def _git(*args: str) -> str:
        """One git command, its output as text."""
        return subprocess.check_output(  # noqa: S603 — git, by name, with no shell
            ["git", "-C", str(spec_checker().ROOT), *args],  # noqa: S607 — on the path, as every tool here finds it
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", "replace")

    def _read(self, paths: list[str]) -> None:
        """One log, read as a stream: a date, then the identifiers that revision added."""
        try:
            if self._git("rev-parse", "--is-shallow-repository").strip() == "true":
                self.problem = "the clone is shallow, so the earlier revisions are absent"
                return
            stream = self._git(
                "log", "--reverse", "--format=%x00%ad", "--date=short", "-p", "--diff-filter=AM", "--", *paths
            )
        except (OSError, subprocess.CalledProcessError):
            self.problem = "this is not a repository, or git could not read it"
            return

        date = ""
        for line in stream.split("\n"):
            if line.startswith("\x00"):
                date = line[1:].strip()
            else:
                match = RE_ADDED.match(line)
                if match and match.group(1) not in self.born:
                    self.born[match.group(1)] = date

    def born_on(self, rid: str) -> str | None:
        """The date that identifier first appeared, or nothing where the history has never held it."""
        return self.born.get(rid)

    def never(self, identifiers: list[str]) -> list[str]:
        """Those of them the history does not hold at all."""
        return [rid for rid in identifiers if rid not in self.born]


class Dating:
    """One specification file, rewritten with the date of every record that had none.

    Fenced blocks are stepped over whole at both levels: an example inside a
    fence is documentation, and the checker reads it the same way.
    """

    out: list[str]
    dated: list[tuple[str, str]]
    index: int

    def __init__(self, path: str, history: History) -> None:
        """The file at that path, dated from that history."""
        self.path = Path(path)
        self.history = history
        self.heading = spec_checker().RE_HEADING
        self.lines: list[str] = []
        self.out: list[str] = []
        self.dated: list[tuple[str, str]] = []
        self.index = 0

    def run(self, *, dry_run: bool) -> list[tuple[str, str]]:
        """Date every undated block, write the file unless nothing is to be written, and say what was dated."""
        with self.path.open(encoding="utf-8") as handle:
            self.lines = handle.read().split("\n")
        self.out, self.dated, self.index = [], [], 0
        self._walk()
        if self.dated and not dry_run:
            with self.path.open("w", encoding="utf-8") as handle:
                handle.write("\n".join(self.out))
        return self.dated

    def _fence(self) -> None:
        """A fenced block, copied out whole and unread."""
        end = parse.skip_fence(self.lines, self.index)
        self.out.extend(self.lines[self.index : end])
        self.index = end

    def _walk(self) -> None:
        """The file from its first line, record by record."""
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if parse.RE_FENCE.match(line):
                self._fence()
                continue
            self.out.append(line)
            heading = self.heading.match(line)
            if not heading:
                self.index += 1
                continue
            self.index += 1
            self._record(heading.group(1))

    def _record(self, rid: str) -> None:
        """From just under a record's heading to the end of its metadata block, or to what ended it.

        The metadata block is the first ```yaml fence under the heading;
        anything else fenced before it is somebody's example.
        """
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if parse.RE_ANY_HEADING.match(line):
                return  # no block; nothing to date
            if parse.RE_FENCE_OPEN.match(line):
                self._block(rid)
                return
            if parse.RE_FENCE.match(line):
                self._fence()
                continue
            self.out.append(line)
            self.index += 1

    def _block(self, rid: str) -> None:
        """The metadata block, copied out with the date written in where it carried none."""
        self.out.append(self.lines[self.index])
        self.index += 1
        born_on = self.history.born_on(rid)
        seen_created = False
        while self.index < len(self.lines):
            line = self.lines[self.index]
            if RE_CREATED.match(line):
                seen_created = True
            if parse.RE_FENCE_CLOSE.match(line):
                if not seen_created and born_on is not None:
                    self.out.append(f"created: {born_on}")
                    self.dated.append((rid, born_on))
                self.out.append(line)
                self.index += 1
                return
            self.out.append(line)
            self.index += 1


class Written:
    """What a run of this operation dated, and the report it answers with."""

    def __init__(self, *, dry_run: bool = False) -> None:
        """A run that writes, or one that only says what it would write."""
        self.dry_run = dry_run
        self.files = spec_checker().collect_spec_files()
        self.dated: list[tuple[str, str, str]] = []

    def answer(self) -> Answer:
        """The dates written, or the reason none could be."""
        if not self.files:
            return Answer(aside="no specification files under specs/.", severity=REFUSED)

        history = History([rel for _full, rel in self.files])
        if history.problem:
            return Answer(
                aside=(
                    f"the history could not be read ({history.problem}), and a date invented from today "
                    "would be wrong in the direction that makes every requirement look new. "
                    "Nothing was written."
                ),
                severity=REFUSED,
            )

        lines: list[str] = []
        for full, rel in self.files:
            for rid, date in Dating(full, history).run(dry_run=self.dry_run):
                self.dated.append((rel, rid, date))
                lines.append(f"{rel} — {rid} created {date}")
        lines += self._undated(history)

        verb = "would be dated" if self.dry_run else "dated"
        lines.append("")
        # The tool's own name, which is what every one of these reports
        # carries and what a reader comparing two runs matches on.
        lines.append(f"{len(self.dated)} requirement(s) {verb}. (srs_dates {spec_checker().__version__})")
        return Answer(text="\n".join(lines))

    def _undated(self, history: History) -> list[str]:
        """What the history does not hold, named in the order of their numbers."""
        # implements: INV-SPEC-090
        undated = history.never([r.id for full, rel in self.files for r in spec_checker().parse_file(full, rel, [])])
        if not undated:
            return []
        named = ", ".join(sorted(set(undated), key=parse.id_key))
        return [
            "",
            (
                f"Not in the history and therefore not dated: {named}. A requirement "
                "that has never been committed has no first appearance to read."
            ),
        ]
        # srs-end: INV-SPEC-090


# implements: FR-DB-020, FR-DB-040
# The one operation here that writes requirement blocks, which is why it is
# run by a person and never by a gate: the dry run is a switch and not the
# default, because the migration is the reason it exists.
@operation
class Dates:
    """Write into each undated requirement the date its identifier first appeared."""

    name = "dates"

    def arguments(self, parser_: argparse.ArgumentParser) -> None:
        """Whether the dates are written or only said."""
        parser_.add_argument("--dry-run", action="store_true", help="say what would be written and write nothing")

    def run(self, args: argparse.Namespace) -> Answer:
        """Date what is undated, or say what dating would write."""
        return Written(dry_run=args.dry_run).answer()


# srs-end: FR-DB-020, FR-DB-040
