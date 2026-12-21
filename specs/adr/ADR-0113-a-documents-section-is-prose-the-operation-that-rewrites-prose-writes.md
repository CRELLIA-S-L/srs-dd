# ADR-0113 — A document's section is prose the operation that rewrites prose writes

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-SPEC-290

## Context and problem statement

The introduction and the overview are the documents that say what the system is, and they were the last prose of the specification an agent could only write by opening the file. What was needed was a write; what was open was where it belongs and how a section is addressed.

## Considered options

1. A noun of its own — `spec prose <DOCUMENT> --section <HEADING>` — beside the twelve other writes.
2. The operation that already replaces a part of a record's prose, with a document in place of a record.
3. A section named from a list the operation carries — `purpose`, `scope`, `audience` — as the parts of a record are named.

## Decision outcome

The second with the heading taken as the document spells it, and not the third.

One verb for replacing prose, two kinds of subject: a record addressed by its identifier and a document addressed by its name. What tells them apart is the grammar of an identifier, read where it is declared, so a word that is neither is refused by naming the documents this specification has.

The third is what the parts of a record are, and it does not carry over: the parts of a record are the format's and the same in every project, while the headings of these documents are the project's own. This repository writes `## Purpose` where the starter a target receives writes `## 1.1 Purpose`, and a project writing its specification in another language writes its own word. A list in the operation would have been a fourth spelling of something no standard fixes. The refusal answers with the headings the document carries, so a caller that guessed is told the spelling rather than left to open the file.

### How a body is bounded

A section's body runs to the next heading at its own depth or above, so a heading inside a fenced block is not a heading and a subsection belongs to the body of the section above it.

Three bodies are refused rather than replaced, because each is written by something else: a section that holds other sections, where replacing the body would take them with it — which is every document's top heading; a section whose body holds a table, which the operation that writes its rows writes; and one whose body holds a record in its own metadata block, which is rewritten by its identifier. The constitution's articles and the verification document's table of suites are what those two guard.

### Consequences

Which files are the prose documents is declared once, beside the rest of what the format knows about its own files, and the reading that says which a project lacks reads it from there instead of listing them a second time.

The sections of these documents are still a person's: a heading the document does not carry is refused rather than opened, because the set of sections is the document's structure.

The landing page and the documents under `docs/` are not in this: they are not the specification, and in a project that installed this framework the landing page is that project's own. A write for them is a requirement of its own, and nothing here reaches outside `specs/`.
