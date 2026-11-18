# ADR-0115 — An article is written by its own operation, in the shape the project's file already keeps

- **Status:** accepted
- **Date:** 2026-11-18
- **Related requirements:** FR-SPEC-300, FR-SPEC-290

## Context and problem statement

`SRS-DD-ART-130` has a project's own principles stand in `specs/constitution.md` under `ART-NNN`, numbered by the project alone, and the file change only by a commit that raises its version, states the reason and is ratified by the maintainer. The framework ships no such file, so everything about its layout — the depth of an article's heading, the separator after the identifier, the label a journal line opens with, the step between numbers — is a project's own.

Until now the operation that replaces a section of a prose document accepted the constitution among its documents, so an article's body was replaced as prose: no number was taken, no version raised and nothing recorded, and `ADR-0114` left that hole open rather than claiming it closed.

## Considered options

1. A verb of its own that takes the article and records the amendment in the same call.
2. A part of the operation that rewrites prose, with the amendment left to whoever runs it.
3. A verb of its own for the article, and a second one for the amendment.

## Decision outcome

The first.

The second is what was there: a write that changes an article and records nothing is how the file came to be in breach of itself, and the operation that replaces prose has no business raising a version. The third splits one act in two, and a constitution carrying a new article and no amendment is not a smaller result but a damaged file.

The constitution leaves the set of prose documents that operation accepts, and that set is where the exclusion lives rather than in a pattern matched against a body. Two readers of the set gain by it at once: a call naming an article is refused because the constitution is not a document of the set, and the reading that says which documents a project lacks stops naming a file the framework ships none of — a project owes a constitution only where it has principles of its own.

### What is read off the file rather than carried here

Four facts, each the project's: the next number, which is the highest an article of that file carries plus the step the requirements keep; the heading, written in the depth and with the separator the last article stands under, and in the method's own spelling where the file carries none; the version, found as a list item ending in three numbers and nothing else, which no line recording what happened under a version is read as; and the journal line, written under the label the file's newest dated line carries, in the place that line holds.

The place was chosen over writing under the version line: a journal is ordered, and the newest line is where the next one belongs. A journal of one line is a ratification with nothing amended yet, so the amendment goes under it instead — above it the file would record an amendment before the day it was ratified.

What the operation does spell itself is the tail of that line — the day, the version and the reason, with the reason the caller's words. A project that wants another tail has one line of its own to correct, against a file nobody could write at all before.

### Consequences

The version is raised a minor step and no call says otherwise, because adding an article is the one change this operation makes and `SRS-DD-ART-130` prices that change as minor. Removing, reversing or relaxing an article is a major one and is nobody's to do by an operation: the number of a dropped article stays dead, and what replaces it is a decision before it is a write.

The ratification stays the maintainer's, which is the commit the file changes in.
