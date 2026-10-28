# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Freeze the specification: write the baseline row.

    srs-dd/spec baseline 1.2.0 --dry-run
    srs-dd/spec baseline 1.2.0

It writes version, date and what changed into `specs/92-baselines.md` and
stops: committing and any `spec/vX.Y.Z` tag are the maintainer's, and the row
is what makes the baseline. Where the tag came first, the row describes that
revision. A baseline is not a release.

Exit codes: 0 written · 2 refused, the log untouched — outside a dry run the
check it ran may have regenerated the matrix first.
"""

# file implements: FR-SPEC-010, INV-SPEC-030, INV-SPEC-040, CON-SPEC-030
# file implements: NFR-SPEC-010

from __future__ import annotations

import re
from pathlib import Path

# The specification checker, whose report goes into this one, and the model,
# which holds the row and the log. Not the viewer: the page it would drag in
# has nothing to do with a baseline. Both are tools of their own until their
# turn to become modules of this package.
import srs_check
import srs_view_model

ROOT = Path(srs_view_model.ROOT)
BASELINES = Path(srs_view_model.SPECS) / "92-baselines.md"
MATRIX = Path(srs_view_model.SPECS) / "90-traceability.md"

EMPTY_NOTE = "*No baselines yet.*\n"
RE_VERSION = re.compile(r"^\d+\.\d+\.\d+$")
RE_TABLE_ANCHOR = re.compile(r"^\|---\|---\|---\|---\|$", re.MULTILINE)


def refused(message: str) -> tuple[str, str, int]:
    """A refusal, in the form every caller of `report` gets it.

    Nothing on the stream the row would have gone to, and the reason on the
    other.
    """
    return "", f"srs-baseline: {message}", 2


def read(path: Path) -> str:
    """The whole of a file, as text."""
    with path.open(encoding="utf-8") as handle:
        return handle.read()


def write(path: Path, text: str) -> None:
    """Replace a file with that text, newlines as they are written."""
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def relative(path: Path) -> str:
    """The path as this repository names it, from the root and with forward slashes."""
    return path.relative_to(ROOT).as_posix()


def checked(*, write_matrix: bool) -> tuple[str, int]:
    """The check that stands before a baseline: everything it said, and the code it ended on.

    Its two streams are read as one, in the order its own `main` writes them,
    because a refusal here carries the reasons and they were never two things
    to a reader.
    """
    # implements: FR-SPEC-060
    # It also regenerates the matrix, so both files go into one commit; a dry
    # run writes nothing, the matrix included.
    text, aside, code = srs_check.report(write=write_matrix)
    said = (f"{aside}\n" if aside else "") + (f"{text}\n" if text else "")
    # srs-end: FR-SPEC-060
    return said, code


def before(version: str) -> tuple[str, tuple[str, str, int] | None]:
    """The log a row would be added to, or the first reason this version cannot be written.

    Everything that is settled before the check runs, because a refusal here
    has not regenerated anything.
    """
    if not RE_VERSION.match(version):
        return "", refused(f"{version} is not a version of the form X.Y.Z")
    try:
        baselines = read(BASELINES)
    except OSError as exc:
        return "", refused(f"there is no baseline log to write to: {exc}")
    if version in srs_view_model.logged_baselines():
        return "", refused(f"{version} is already in {relative(BASELINES)}; there is nothing to write")
    return baselines, None


def report(version: str, date: str | None = None, *, dry_run: bool = False) -> tuple[str, str, int]:
    """The row written, or the reason it was not, as text and an exit code.

    Returned rather than written: the operation answers with a value, and
    nothing here holds a stream to say what it did.
    """
    version = version.lstrip("v")
    baselines, refusal = before(version)
    if refusal is not None:
        return refusal

    said, code = checked(write_matrix=not dry_run)
    if code != 0:
        return refused(f"the checker does not pass; nothing was written\n{said.rstrip()}")
    lines = [said.rstrip("\n")]

    try:
        row = srs_view_model.baseline_row(version, date)
    except srs_view_model.ViewError as exc:
        return refused(str(exc))
    anchor = RE_TABLE_ANCHOR.search(baselines)
    if not anchor:
        return refused(f"{relative(BASELINES)} has no table to add a row to")
    logged = baselines[: anchor.end()] + "\n" + row + baselines[anchor.end() :]
    logged = logged.replace("\n" + EMPTY_NOTE, "\n", 1)

    lines.append(f"  {row.strip()}")
    # implements: FR-SPEC-060
    if dry_run:
        lines.append("")
        lines.append("Dry run: nothing was written.")
        return "\n".join(lines), "", 0
    # srs-end: FR-SPEC-060
    write(BASELINES, logged)

    files = [relative(BASELINES)]
    if MATRIX.exists():
        files.append(relative(MATRIX))
    lines.append("")
    lines.append(f"Written. Commit {' and '.join(files)} — that commit is the baseline.")
    lines.append(f"A tag is optional; where you want one it is `spec/v{version}`, on that same commit.")
    return "\n".join(lines), "", 0
