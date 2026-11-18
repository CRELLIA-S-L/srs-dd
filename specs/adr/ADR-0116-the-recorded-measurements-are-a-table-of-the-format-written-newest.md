# ADR-0116 — The recorded measurements are a table of the format, written newest first

- **Status:** accepted
- **Date:** 2026-11-18
- **Related requirements:** FR-SPEC-310, FR-SPEC-190

## Context and problem statement

`SRS-DD-ART-050` has verification by `D`, `I` or `A` carried out as the verification document describes rather than by assertion. The framework shipped nowhere to put that: the starter a target receives carried the table of methods and nothing to record a measurement in, so the one project keeping such a table was the one that wrote the article, and its rows were written by opening the file.

## Considered options

1. The format declares the section: the starter carries it, and an operation writes its rows.
2. An operation that writes into the table a project happened to make, and refuses where there is none.
3. Leave the rows to a hand.

## Decision outcome

The first.

The second leaves the obligation standing with nowhere to meet it: a project told to record its evidence, and no row to write it in until somebody drafts a table by hand. The third is what was there.

The section is the starter's from here, with the heading, the three columns and the row that shows the shape of a row. What it says under the table — newest first, and a measurement retaken is not a correction — is the starter's sentence and the project's to reword.

### How the table is found, and where a row goes

By the separator of three columns, which is what only this table has in that document: the methods and the suites each hold two. The words above it are the project's own sentence, as they are for the glossary (`FR-SPEC-220`), so a document written in another language is written into as readily as this one.

A row goes above the rows already there. The baseline log reads newest first and so does this, and the reading is the one that matters: the row below is what the measurement is a change from. This is where the register's own append differs — `FR-GND-590` puts a measurement under the last one, because a hypothesis's evidence is read forward from the day it was staked.

The row that shows the shape of a row is what the first measurement takes the place of, and only while nothing else stands there: afterwards a row of that shape is somebody's own entry. That is `FR-SPEC-220`'s rule, kept rather than restated.

### Consequences

A verb of its own, `measured`, rather than a flag on the operation that writes the suites table: the two write into one document and share nothing else — one finds its rows by a path under a declared test root, the other by the shape of a row — and the noun a person reaches for is the measurement they have just taken.

What was measured is the caller's sentence. The operation writes the day beside it and composes nothing, because a number with no account of how it was taken is what the table exists to prevent.

The suites table is not in this, and the starter still carries none: `srs-dd/spec suite` refuses in a freshly installed project, saying the document holds no table of what a file of checks covers. That is `FR-SPEC-190`'s to close, and it is left standing here rather than fixed in passing.
