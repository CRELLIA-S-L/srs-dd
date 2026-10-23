#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Reads the physical shape of a record — heading, fenced `yaml` block, body —
and nothing about its meaning: field names, required keys and well-formed
identifiers belong to the caller (ADR-0015, ADR-0019). It reports only what no
caller can recover from: a metadata line without a colon, a duplicate key, an
unterminated fence, a record with no metadata block.

Standard library only, compatible with Python 3.9.
"""

# file implements: NFR-SPEC-010, FR-CHK-110

import re

# The framework's version, not this module's, kept in the one file every checker
# must have beside it; each re-exports it (ADR-0021).
__version__ = "0.25.0"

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


def id_key(rid):
    """Prefix as a string, number as a number, so FR-CORE-1000 follows FR-CORE-990
    rather than FR-CORE-100."""
    match = RE_NUMBER_TAIL.search(rid)
    if not match:
        return (rid, -1)
    return (rid[:match.start()], int(match.group(1)))


RE_ANY_HEADING = re.compile(r"^#{1,6}\s")
RE_FENCE = re.compile(r"^\s*(`{3,})")
RE_FENCE_OPEN = re.compile(r"^\s*```+\s*yaml\s*$")
RE_FENCE_CLOSE = re.compile(r"^\s*```+\s*$")
RE_FENCE_BARE = re.compile(r"^\s*(`{3,})\s*$")


def fence_len(line):
    match = RE_FENCE.match(line)
    return len(match.group(1)) if match else 0


def closer_len(line):
    """Length of a bare closing fence; 0 for anything else — per CommonMark a closer
    carries no info string."""
    match = RE_FENCE_BARE.match(line)
    return len(match.group(1)) if match else 0


def skip_fence(lines, index):
    """From a fence opener to just past its closer, which per CommonMark is a backtick
    run at least as long."""
    opener = fence_len(lines[index])
    index += 1
    total = len(lines)
    while index < total and closer_len(lines[index]) < opener:
        index += 1
    return index + 1


def split_fields(lines, path, line_no, errors):
    """Parses a restricted YAML subset: flat keys, scalars, bracketed lists."""
    fields = {}
    for offset, raw in enumerate(lines):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        if ":" not in text:
            errors.append("%s:%d — metadata line without a colon: %r"
                          % (path, line_no + offset, text))
            continue
        key, _, value = text.partition(":")
        key = key.strip()
        value = value.strip()
        if key in fields:
            errors.append("%s:%d — duplicate key %r" % (path, line_no + offset, key))
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            fields[key] = [v.strip() for v in inner.split(",") if v.strip()] if inner else []
        else:
            fields[key] = value
    return fields


class Entry(object):
    """One record as the text presents it, before anything judges it."""

    def __init__(self, identifier, title, path, line):
        self.id = identifier      # exactly as written
        self.title = title
        self.path = path          # path relative to the repository root
        self.line = line          # 1-based line number of the heading
        self.fields = {}
        # Every line from the end of the metadata block to the next
        # heading, fenced blocks kept whole.
        self.body = []
        self.has_metadata = False

    @property
    def where(self):
        return "%s:%d" % (self.path, self.line)


def parse_entries(text, path, errors, heading):
    """Every record in one file already held in memory; text rather than a path, so a
    past revision is read the same way.

    `heading` captures the identifier and the title, and is meant to be a broad net:
    anything ID-shaped is captured for the caller to judge loudly.
    """
    lines = text.split("\n")

    entries = []
    index = 0
    total = len(lines)

    while index < total:
        # Fenced code blocks may contain example headings and example
        # statements; they never contribute records.
        if RE_FENCE.match(lines[index]):
            index = skip_fence(lines, index)
            continue

        match = heading.match(lines[index])
        if not match:
            index += 1
            continue

        entry = Entry(match.group(1), match.group(2).strip(), path, index + 1)
        index += 1

        # Metadata block: the first ```yaml fence before the next heading.
        meta_lines = []
        while index < total:
            if RE_ANY_HEADING.match(lines[index]):
                break
            if RE_FENCE_OPEN.match(lines[index]):
                entry.has_metadata = True
                opener = fence_len(lines[index])
                index += 1
                start = index + 1
                while index < total \
                        and not (RE_FENCE_CLOSE.match(lines[index])
                                 and fence_len(lines[index]) >= opener) \
                        and not heading.match(lines[index]):
                    meta_lines.append(lines[index])
                    index += 1
                if index < total and RE_FENCE_CLOSE.match(lines[index]) \
                        and fence_len(lines[index]) >= opener:
                    index += 1  # closing fence
                else:
                    errors.append("%s — unterminated metadata fence"
                                  % entry.where)
                entry.fields = split_fields(meta_lines, path, start, errors)
                break
            if RE_FENCE.match(lines[index]):
                # Some other fenced block before the metadata — skip it.
                index = skip_fence(lines, index)
                continue
            index += 1

        if not entry.has_metadata:
            errors.append("%s — no metadata block" % entry.where)
            entries.append(entry)
            continue

        # Body: everything to the next heading, fenced blocks kept whole and unread —
        # a `###` inside an example would otherwise mint a phantom record.
        body = []
        while index < total:
            if RE_FENCE.match(lines[index]):
                opener = index
                index = skip_fence(lines, index)
                body.extend(lines[opener:index])
                continue
            if RE_ANY_HEADING.match(lines[index]):
                break
            body.append(lines[index])
            index += 1
        entry.body = body

        entries.append(entry)

    return entries


# implements: IF-SPEC-030
# The head of a decision, which three tools read and none of them owns: the
# number names the record, the status and the related requirements stand
# either in a front matter or as a bullet under the heading. The shape is
# here, as every record shape is (ADR-0019); what the field's text means —
# which identifiers are well-formed, which of them exist — is the caller's.
RE_DECISION_HEADING = re.compile(r"^# (ADR-\d{4}) — (.+?)\s*$")
RE_DECISION_STATUS = re.compile(r"^- \*\*Status:\*\* (.+?)\s*$")
RE_DECISION_RELATED = re.compile(r"^- \*\*Related requirements:\*\* (.+?)\s*$")
DECISION_HEAD_LINES = 11


def decision_head(lines):
    """The head of one decision as {id, title, status, related}, or None where the lines are
    no decision — no `# ADR-NNNN — <title>` heading, which is what an index and a template
    under `adr/` are. A front matter may stand before the heading and carry the two fields as
    its `status` and `related_requirements` keys; a bullet among the lines after the heading
    carries them otherwise, and wins where a file has both. `status` and `related` are None
    where the record states neither, and are returned as written."""
    front = {}
    body = lines
    if lines and lines[0].strip() == "---":
        for index, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                body = lines[index + 1:]
                break
            key, colon, value = line.partition(":")
            if colon and key.strip():
                front[key.strip().lower()] = value.strip()
    first = next((index for index, line in enumerate(body) if line.strip()), None)
    if first is None:
        return None
    heading = RE_DECISION_HEADING.match(body[first])
    if not heading:
        return None
    head = {"id": heading.group(1), "title": heading.group(2),
            "status": front.get("status") or None,
            "related": front.get("related_requirements") or None}
    for line in body[first + 1:first + 1 + DECISION_HEAD_LINES]:
        status = RE_DECISION_STATUS.match(line)
        if status:
            head["status"] = status.group(1)
        related = RE_DECISION_RELATED.match(line)
        if related:
            head["related"] = related.group(1)
    return head
# srs-end: IF-SPEC-030
