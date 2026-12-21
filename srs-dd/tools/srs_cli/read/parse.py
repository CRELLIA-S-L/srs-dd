# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The physical shape of a record — heading, fenced `yaml` block, body.

Nothing about its meaning: field names, required keys and well-formed
identifiers belong to the caller (ADR-0015, ADR-0019). What is reported here
is only what no caller can recover from: a metadata line without a colon, a
duplicate key, an unterminated fence, a record with no metadata block.

Every checker reads a block through this module, which is why the framework's
version lives here and each of them re-exports it (ADR-0021).
"""

# file implements: NFR-SPEC-010, FR-CHK-110

from __future__ import annotations

import re

__version__ = "0.26.0"

# implements: INV-SPEC-080, INV-SPEC-090
# What every identifier grammar shares: a tail of three digits or more, no
# leading zero beyond the third, so `0100` is not a number (ADR-0028).
NUMBER = r"(?:\d{3}|[1-9]\d{3,})"
# srs-end: INV-SPEC-080, INV-SPEC-090
# implements: IF-SPEC-040
# An area's name: uppercase words joined by single underscores, never by the
# hyphen that separates an identifier's segments.
AREA = r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*"
# srs-end: IF-SPEC-040
RE_NUMBER_TAIL = re.compile(r"-(\d+)$")


def id_key(rid: str) -> tuple[str, int]:
    """The prefix as a string and the number as a number.

    So `FR-CORE-1000` follows `FR-CORE-990` rather than `FR-CORE-100`.
    """
    match = RE_NUMBER_TAIL.search(rid)
    if not match:
        return (rid, -1)
    return (rid[: match.start()], int(match.group(1)))


RE_ANY_HEADING = re.compile(r"^#{1,6}\s")
RE_FENCE = re.compile(r"^\s*(`{3,})")
RE_FENCE_OPEN = re.compile(r"^\s*```+\s*yaml\s*$")
RE_FENCE_CLOSE = re.compile(r"^\s*```+\s*$")
RE_FENCE_BARE = re.compile(r"^\s*(`{3,})\s*$")


def fence_len(line: str) -> int:
    """The length of the backtick run opening a fence; 0 where the line opens none."""
    match = RE_FENCE.match(line)
    return len(match.group(1)) if match else 0


def closer_len(line: str) -> int:
    """The length of a bare closing fence; 0 for anything else.

    Per CommonMark a closer carries no info string.
    """
    match = RE_FENCE_BARE.match(line)
    return len(match.group(1)) if match else 0


def skip_fence(lines: list[str], index: int) -> int:
    """From a fence opener to just past its closer.

    Which, per CommonMark, is a backtick run at least as long.
    """
    opener = fence_len(lines[index])
    index += 1
    total = len(lines)
    while index < total and closer_len(lines[index]) < opener:
        index += 1
    return index + 1


def split_fields(lines: list[str], path: str, line_no: int, errors: list[str]) -> dict[str, str | list[str]]:
    """A restricted YAML subset: flat keys, scalars, bracketed lists."""
    fields: dict[str, str | list[str]] = {}
    for offset, raw in enumerate(lines):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        if ":" not in text:
            errors.append(f"{path}:{line_no + offset} — metadata line without a colon: {text!r}")
            continue
        key, _, value = text.partition(":")
        key = key.strip()
        value = value.strip()
        if key in fields:
            errors.append(f"{path}:{line_no + offset} — duplicate key {key!r}")
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            fields[key] = [v.strip() for v in inner.split(",") if v.strip()] if inner else []
        else:
            fields[key] = value
    return fields


class Entry:
    """One record as the text presents it, before anything judges it."""

    def __init__(self, identifier: str, title: str, path: str, line: int) -> None:
        """A record found at that line of that file, with nothing read out of it yet."""
        self.id = identifier  # exactly as written
        self.title = title
        self.path = path  # path relative to the repository root
        self.line = line  # 1-based line number of the heading
        self.fields: dict[str, str | list[str]] = {}
        # Every line from the end of the metadata block to the next
        # heading, fenced blocks kept whole.
        self.body: list[str] = []
        self.has_metadata = False

    @property
    def where(self) -> str:
        """The file and the line, as every finding about this record names it."""
        return f"{self.path}:{self.line}"


class Reader:
    """A reading of one file's records: where it has got to, and what it has found.

    The cursor is the state, so that the walk is one object moving through the
    lines rather than an index handed back and forth. Nothing of what a record
    means is decided here (ADR-0015, ADR-0019).
    """

    def __init__(self, text: str, path: str, errors: list[str], heading: re.Pattern[str]) -> None:
        """A file's text, the path findings about it name, where they go, and what a heading looks like."""
        self.lines = text.split("\n")
        self.path = path
        self.errors = errors
        self.heading = heading
        self.index = 0
        self.found: list[Entry] = []

    def records(self) -> list[Entry]:
        """Every record in the file, read from the top."""
        while self.index < len(self.lines):
            # Fenced code blocks may contain example headings and example
            # statements; they never contribute records.
            if RE_FENCE.match(self.lines[self.index]):
                self.index = skip_fence(self.lines, self.index)
                continue
            match = self.heading.match(self.lines[self.index])
            if not match:
                self.index += 1
                continue
            self._record(Entry(match.group(1), match.group(2).strip(), self.path, self.index + 1))
        return self.found

    def _record(self, entry: Entry) -> None:
        """One record, from its heading to the line the next one starts at."""
        self.index += 1
        self._to_metadata()
        if self.index < len(self.lines) and RE_FENCE_OPEN.match(self.lines[self.index]):
            entry.has_metadata = True
            entry.fields = self._metadata(entry)
        if not entry.has_metadata:
            self.errors.append(f"{entry.where} — no metadata block")
            self.found.append(entry)
            return
        entry.body = self._body()
        self.found.append(entry)

    def _to_metadata(self) -> None:
        """Forward to this record's metadata fence, or to whatever ended the search.

        A fenced block of some other kind standing before it is stepped over
        whole, as is any ordinary line. The cursor stops at the opening fence,
        at the next heading, or at the end of the file.
        """
        while self.index < len(self.lines):
            if RE_ANY_HEADING.match(self.lines[self.index]) or RE_FENCE_OPEN.match(self.lines[self.index]):
                return
            if RE_FENCE.match(self.lines[self.index]):
                self.index = skip_fence(self.lines, self.index)
                continue
            self.index += 1

    def _metadata(self, entry: Entry) -> dict[str, str | list[str]]:
        """The fields of the block the cursor stands at the opening fence of.

        A block the file never closes is reported at the record rather than at
        the fence, because what follows an unclosed one is read as that
        record's and the record is what a reader goes to.
        """
        opener = fence_len(self.lines[self.index])
        self.index += 1
        start = self.index + 1
        meta: list[str] = []
        while self.index < len(self.lines) and not self._closes(opener) and not self._next_record():
            meta.append(self.lines[self.index])
            self.index += 1
        if self.index < len(self.lines) and self._closes(opener):
            self.index += 1
        else:
            self.errors.append(f"{entry.where} — unterminated metadata fence")
        return split_fields(meta, self.path, start, self.errors)

    def _closes(self, opener: int) -> bool:
        """Whether the line the cursor stands on closes a fence that long."""
        return RE_FENCE_CLOSE.match(self.lines[self.index]) is not None and fence_len(self.lines[self.index]) >= opener

    def _next_record(self) -> bool:
        """Whether the line the cursor stands on begins the next record."""
        return self.heading.match(self.lines[self.index]) is not None

    def _body(self) -> list[str]:
        """Everything to the next heading, fenced blocks kept whole and unread.

        A `###` inside an example would otherwise mint a phantom record.
        """
        body: list[str] = []
        while self.index < len(self.lines):
            if RE_FENCE.match(self.lines[self.index]):
                opener = self.index
                self.index = skip_fence(self.lines, self.index)
                body.extend(self.lines[opener : self.index])
                continue
            if RE_ANY_HEADING.match(self.lines[self.index]):
                break
            body.append(self.lines[self.index])
            self.index += 1
        return body


def parse_entries(text: str, path: str, errors: list[str], heading: re.Pattern[str]) -> list[Entry]:
    """Every record in one file already held in memory.

    Text rather than a path, so a past revision is read the same way.

    `heading` captures the identifier and the title, and is meant to be a
    broad net: anything ID-shaped is captured for the caller to judge loudly.
    """
    return Reader(text, path, errors, heading).records()


# implements: IF-SPEC-030
# The head of a decision, which three tools read and none of them owns: the
# number names the record, the status and the related requirements stand
# either in a front matter or as a bullet under the heading. The shape is
# here, as every record shape is (ADR-0019); what the field's text means —
# which identifiers are well-formed, which of them exist — is the caller's.
RE_DECISION_HEADING = re.compile(r"^# (ADR-\d{4}) — (.+?)\s*$")
# What each field of a decision's head is labelled, keyed by the name a reading
# and a write call it: the lines are built from these and read by the patterns
# below, so the label is spelled once and a write cannot name the field one way
# while the reading looks for another.
DECISION_LABELS = {"status": "Status", "related_requirements": "Related requirements"}
RE_DECISION_STATUS = re.compile(rf"^- \*\*{DECISION_LABELS['status']}:\*\* (.+?)\s*$")
RE_DECISION_RELATED = re.compile(rf"^- \*\*{DECISION_LABELS['related_requirements']}:\*\* (.+?)\s*$")
# A line of a head, whatever field it labels: what a write looks for to put a
# new one among the lines a head already carries, rather than between the
# heading and them.
RE_DECISION_LINE = re.compile(r"^- \*\*.+?:\*\*")
DECISION_HEAD_LINES = 11


def _front_matter(lines: list[str]) -> tuple[dict[str, str], list[str]]:
    """A front matter standing before the heading, and what is left after it."""
    front: dict[str, str] = {}
    if not lines or lines[0].strip() != "---":
        return front, lines
    for index, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return front, lines[index + 1 :]
        key, colon, value = line.partition(":")
        if colon and key.strip():
            front[key.strip().lower()] = value.strip()
    return front, lines


def decision_head(lines: list[str]) -> dict[str, str | None] | None:
    """The head of one decision as {id, title, status, related}, or None where it is no decision.

    No decision means no `# ADR-NNNN — <title>` heading, which is what an
    index and a template under `adr/` are. A front matter may stand before the
    heading and carry the two fields as its `status` and `related_requirements`
    keys; a bullet among the lines after the heading carries them otherwise,
    and wins where a file has both. `status` and `related` are None where the
    record states neither, and are returned as written.
    """
    front, body = _front_matter(lines)
    first = next((index for index, line in enumerate(body) if line.strip()), None)
    if first is None:
        return None
    heading = RE_DECISION_HEADING.match(body[first])
    if not heading:
        return None
    head: dict[str, str | None] = {
        "id": heading.group(1),
        "title": heading.group(2),
        "status": front.get("status") or None,
        "related": front.get("related_requirements") or None,
    }
    for line in body[first + 1 : first + 1 + DECISION_HEAD_LINES]:
        status = RE_DECISION_STATUS.match(line)
        if status:
            head["status"] = status.group(1)
        related = RE_DECISION_RELATED.match(line)
        if related:
            head["related"] = related.group(1)
    return head


# srs-end: IF-SPEC-030
