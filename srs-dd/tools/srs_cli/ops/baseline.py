# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The row that freezes the specification at a version.

    srs-dd/spec baseline 1.2.0 --dry-run
    srs-dd/spec baseline 1.2.0

It writes version, date and what changed into `specs/92-baselines.md` and
stops: committing and any `spec/vX.Y.Z` tag are the maintainer's, and the row
is what makes the baseline. Where the tag came first, the row describes that
revision. A baseline is not a release.
"""

# file implements: FR-SPEC-010, INV-SPEC-030, INV-SPEC-040

from __future__ import annotations

import argparse
import re
from pathlib import Path

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import SHIPPED, Repository, Voice
from srs_cli.read import check, view, view_model

SAYS = Voice("baseline")

EMPTY_NOTE = "*No baselines yet.*\n"
RE_VERSION = re.compile(r"^\d+\.\d+\.\d+$")
RE_TABLE_ANCHOR = re.compile(r"^\|---\|---\|---\|---\|$", re.MULTILINE)


class Log:
    """The baseline log: the versions it holds, and the row added to its table."""

    path: Path
    text: str

    def __init__(self) -> None:
        """The log where this project keeps it, nothing of it read yet."""
        self.path = check.SPECS / "92-baselines.md"
        self.text = ""

    @property
    def name(self) -> str:
        """The log as this repository names it, from the root and with forward slashes."""
        return self.path.relative_to(SHIPPED.project).as_posix()

    def read(self) -> None:
        """Hold the log as it stands; `OSError` where there is none to read."""
        with self.path.open(encoding="utf-8") as handle:
            self.text = handle.read()

    def holds(self, version: str) -> bool:
        """Whether that version already has a row here."""
        return version in view_model.Baselines().logged()

    def add(self, row: str) -> bool:
        """Put the row at the top of the table, and say whether there was a table to put it in.

        Newest first, and the placeholder the skeleton carries goes with the
        first row that replaces it.
        """
        anchor = RE_TABLE_ANCHOR.search(self.text)
        if anchor is None:
            return False
        logged = self.text[: anchor.end()] + "\n" + row + self.text[anchor.end() :]
        self.text = logged.replace("\n" + EMPTY_NOTE, "\n", 1)
        return True

    def write(self) -> None:
        """Replace the file with what is held."""
        with self.path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(self.text)


class Freeze:
    """One baseline: its version, its date, and the row it writes into the log."""

    def __init__(self, version: str, date: str | None = None) -> None:
        """The baseline of that version, dated as given or by the model."""
        self.version = version.lstrip("v")
        self.date = date
        self.log = Log()

    def refusal(self) -> Answer | None:
        """The first reason this baseline cannot be written, or nothing.

        All three are settled before the check runs, because a refusal here
        has regenerated nothing.
        """
        if not RE_VERSION.match(self.version):
            return SAYS.refuses(f"{self.version} is not a version of the form X.Y.Z")
        try:
            self.log.read()
        except OSError as exc:
            return SAYS.refuses(f"there is no baseline log to write to: {exc}")
        if self.log.holds(self.version):
            return SAYS.refuses(f"{self.version} is already in {self.log.name}; there is nothing to write")
        return None

    def checked(self, *, write_matrix: bool) -> tuple[str, int]:
        """The check that stands before a baseline: everything it said, and the code it ended on.

        Its two streams are read as one, in the order that checker's own
        `main` writes them, because a refusal here carries the reasons and
        they were never two things to a reader.
        """
        # implements: FR-SPEC-060
        # It also regenerates the matrix, so both files go into one commit; a
        # dry run writes nothing, the matrix included.
        text, aside, code = check.Checker(Repository()).report(write=write_matrix)
        said = (f"{aside}\n" if aside else "") + (f"{text}\n" if text else "")
        # srs-end: FR-SPEC-060
        return said, code

    def committed(self) -> list[str]:
        """What the commit carrying this baseline has to hold: the log, and the matrix the check rewrote."""
        files = [self.log.name]
        matrix = check.SPECS / "90-traceability.md"
        if matrix.exists():
            files.append(matrix.relative_to(SHIPPED.project).as_posix())
        return files

    def answer(self, *, dry_run: bool = False) -> Answer:
        """The row written, or the reason it was not."""
        refusal = self.refusal()
        if refusal is not None:
            return refusal

        said, code = self.checked(write_matrix=not dry_run)
        if code != 0:
            return SAYS.refuses(f"the checker does not pass; nothing was written\n{said.rstrip()}")
        lines = [said.rstrip("\n")]

        try:
            row = view_model.Baselines().row(self.version, self.date)
        except view_model.ViewError as exc:
            return SAYS.refuses(str(exc))
        if not self.log.add(row):
            return SAYS.refuses(f"{self.log.name} has no table to add a row to")

        lines.append(f"  {row.strip()}")
        # implements: FR-SPEC-060
        if dry_run:
            lines += ["", "Dry run: nothing was written."]
            return Answer(text="\n".join(lines))
        # srs-end: FR-SPEC-060
        self.log.write()

        lines += [
            "",
            f"Written. Commit {' and '.join(self.committed())} — that commit is the baseline.",
            f"A tag is optional; where you want one it is `spec/v{self.version}`, on that same commit.",
        ]
        return Answer(text="\n".join(lines))


# implements: FR-DB-020, FR-DB-040
# One verb for the row, computed either of the two ways: written here, with
# the check that has to pass first, or taken from the viewer's reading of a
# specification nobody has checked. Neither commits, and neither tags.
@operation
class Baseline:
    """Write the row that freezes the specification, or compute it and write nothing."""

    name = "baseline"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The version, its date, and which of the two ways of not writing is wanted."""
        parser.add_argument("version", metavar="X.Y.Z", help="the baseline, e.g. 1.2.0")
        parser.add_argument("--date", metavar="YYYY-MM-DD", help="the baseline's date; today where it is left out")
        quiet = parser.add_mutually_exclusive_group()
        quiet.add_argument("--dry-run", action="store_true", help="run the checker, print the row, write nothing")
        quiet.add_argument("--row", action="store_true", help="compute the row alone, without running the checker")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Freeze the specification, or ask the viewer for the row alone."""
        if args.row:
            # The row alone is the reading's: it is computed from the
            # specification in front of it and runs no checker to do it.
            return view.answered(lambda terminal: cls.row(terminal, args))
        return Freeze(args.version, args.date).answer(dry_run=args.dry_run)

    # implements: FR-VIEW-120
    @staticmethod
    def row(terminal: view.Terminal, args: argparse.Namespace) -> None:
        """The row this version would carry, computed against the one before it."""
        terminal.writing.line(view_model.Baselines().row(args.version, args.date))

    # srs-end: FR-VIEW-120


# srs-end: FR-DB-020, FR-DB-040
