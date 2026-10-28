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

# file implements: NFR-SPEC-010, FR-SPEC-020, CON-SPEC-030

from __future__ import annotations

import re
import subprocess
from pathlib import Path

# The specification checker, which is the next of the tools to become a module
# of this package; until it is, it answers to its own name beside it.
import srs_check

from srs_cli import parse

ROOT = srs_check.ROOT
RE_ADDED = re.compile(r"^\+### ([A-Za-z][A-Za-z0-9]*-[A-Za-z][A-Za-z0-9_]*-\d+)\s")  # implements: IF-SPEC-040
RE_HEADING = srs_check.RE_HEADING
RE_FENCE_OPEN = re.compile(r"^\s*```+\s*yaml\s*$")
RE_FENCE_CLOSE = re.compile(r"^\s*```+\s*$")
RE_ANY_HEADING = parse.RE_ANY_HEADING
RE_CREATED = re.compile(r"^\s*created\s*:")


def first_seen(paths: list[str]) -> tuple[dict[str, str], str | None]:
    """{identifier: date} from one pass over the history, or a problem.

    One subprocess and one stream, where a revision-by-revision walk costs a
    `git show` per file per revision.
    """

    def git(*args: str) -> str:
        return subprocess.check_output(  # noqa: S603 — git, by name, with no shell
            ["git", "-C", str(ROOT), *args],  # noqa: S607 — found on the path, as every tool here finds it
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", "replace")

    try:
        if git("rev-parse", "--is-shallow-repository").strip() == "true":
            return {}, "the clone is shallow, so the earlier revisions are absent"
        stream = git("log", "--reverse", "--format=%x00%ad", "--date=short", "-p", "--diff-filter=AM", "--", *paths)
    except (OSError, subprocess.CalledProcessError):
        return {}, "this is not a repository, or git could not read it"

    born: dict[str, str] = {}
    date = ""
    for line in stream.split("\n"):
        if line.startswith("\x00"):
            date = line[1:].strip()
        else:
            match = RE_ADDED.match(line)
            if match and match.group(1) not in born:
                born[match.group(1)] = date
    return born, None


def _date_block(lines: list[str], index: int, out: list[str], born_on: str | None) -> tuple[int, bool]:
    """The metadata block of one record, copied out with its date written in where it had none.

    From the opening fence to just past the closing one. What comes back is
    where reading stopped and whether a date was written.
    """
    out.append(lines[index])
    index += 1
    total = len(lines)
    seen_created = False
    dated = False
    while index < total:
        line = lines[index]
        if RE_CREATED.match(line):
            seen_created = True
        if RE_FENCE_CLOSE.match(line):
            if not seen_created and born_on is not None:
                out.append(f"created: {born_on}")
                dated = True
            out.append(line)
            index += 1
            break
        out.append(line)
        index += 1
    return index, dated


def _date_record(lines: list[str], index: int, out: list[str], born_on: str | None) -> tuple[int, bool]:
    """From just under a record's heading to the end of its metadata block, or to what ended it.

    The metadata block is the first ```yaml fence under the heading; anything
    else fenced before it is somebody's example, and is stepped over whole.
    """
    total = len(lines)
    while index < total:
        line = lines[index]
        if RE_ANY_HEADING.match(line):
            break  # no block; nothing to date
        if RE_FENCE_OPEN.match(line):
            return _date_block(lines, index, out, born_on)
        if parse.RE_FENCE.match(line):
            end = parse.skip_fence(lines, index)
            out.extend(lines[index:end])
            index = end
            continue
        out.append(line)
        index += 1
    return index, False


def date_file(path: str, born: dict[str, str], *, dry_run: bool) -> list[tuple[str, str]]:
    """Write `created` into every undated block of one file, and answer with what was dated.

    Fenced blocks are stepped over whole at both levels: an example inside a
    fence is documentation, and the checker reads it the same way.
    """
    with Path(path).open(encoding="utf-8") as handle:
        lines = handle.read().split("\n")

    out: list[str] = []
    dated: list[tuple[str, str]] = []
    index = 0
    total = len(lines)
    while index < total:
        line = lines[index]
        if parse.RE_FENCE.match(line):
            end = parse.skip_fence(lines, index)
            out.extend(lines[index:end])
            index = end
            continue
        out.append(line)
        heading = RE_HEADING.match(line)
        if not heading:
            index += 1
            continue
        rid = heading.group(1)
        index, written = _date_record(lines, index + 1, out, born.get(rid))
        if written:
            dated.append((rid, born[rid]))

    if dated and not dry_run:
        with Path(path).open("w", encoding="utf-8") as handle:
            handle.write("\n".join(out))
    return dated


def report(*, dry_run: bool = False) -> tuple[str, str, int]:
    """What was dated, or would be: the report, what belongs beside it, and an exit code.

    Returned rather than written, in the two parts the two streams take, so
    that nothing has to hold a stream to read what this did.
    """
    files = srs_check.collect_spec_files()
    if not files:
        return "", "no specification files under specs/.", 2

    paths = [rel for _full, rel in files]
    born, problem = first_seen(paths)
    if problem:
        return (
            "",
            (
                f"the history could not be read ({problem}), and a date invented from today would be wrong "
                "in the direction that makes every requirement look new. Nothing was written."
            ),
            2,
        )

    lines: list[str] = []
    dated: list[tuple[str, str, str]] = []
    for full, rel in files:
        for rid, date in date_file(full, born, dry_run=dry_run):
            dated.append((rel, rid, date))
            lines.append(f"{rel} — {rid} created {date}")

    undated = [
        rid for full, rel in files for rid in [r.id for r in srs_check.parse_file(full, rel, [])] if rid not in born
    ]
    # implements: INV-SPEC-090
    if undated:
        named = ", ".join(sorted(set(undated), key=parse.id_key))
        lines.append("")
        lines.append(
            f"Not in the history and therefore not dated: {named}. A requirement "
            "that has never been committed has no first appearance to read."
        )
    # srs-end: INV-SPEC-090

    verb = "would be dated" if dry_run else "dated"
    lines.append("")
    # The tool's own name, which is what every one of these reports carries
    # and what a reader comparing two runs of the tooling matches on.
    lines.append(f"{len(dated)} requirement(s) {verb}. (srs_dates {srs_check.__version__})")
    return "\n".join(lines), "", 0
