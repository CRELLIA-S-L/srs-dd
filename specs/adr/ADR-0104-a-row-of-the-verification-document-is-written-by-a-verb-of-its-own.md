# ADR-0104 — A row of the verification document is written by a verb of its own, into the table its own rows identify

- **Status:** accepted
- **Date:** 2026-11-16
- **Related requirements:** FR-SPEC-190, INV-SPEC-210

## Context and problem statement

The verification document pairs every file of a project's checks with what it covers, and `FR-CI-130` holds that table to the directory.
Nothing wrote a row, so a suite that gained a case meant the document edited by hand, and the check that exists reads whether a file is named and whether its cell holds anything — never whether the sentence beside it is still true.
Two things had to be settled before a row could be written: where the operation goes on the command, and how it finds the table in a document whose prose belongs to the project.

## Considered options

For the surface: a verb of its own; a write flag on a reading of the table, as the declaration of an area rides on the reading of them.

For finding the table: match the words of the heading above it; match the words of its header row; take the table whose rows name files under the project's own test roots.

## Decision outcome

A verb of its own, and the table identified by its rows.

There is no reading of this table to hang a write on. One would be a second way to read a document the rendered page already links, so the flag would sit on nothing, and the noun a person reaches for here is the file of checks they have just extended — which is what the call names first.

The table is found by what its rows hold because the document is the project's and so are its words.
A heading or a header row matched by its English would find the table in this repository and in no project writing its specification in another language, which the lexicon makes an ordinary case rather than an exotic one.
A path under a declared test root cannot stand in the first cell of any other table of that document: the methods table holds a method there and the measurements table a requirement.

### How it works

A row of the table is a line beginning with the table's own character whose first cell, with its backticks taken off, is a path under one of the project's declared test roots.
A root is a directory, and the separator is taken off the end of each before the prefix is read, because the rest of the engine joins a path onto a root and so cannot tell `tests` from `tests/`.
A path cannot hold that character, so the first cell ends at the second bar and nothing here has to know how the sentence beside it escaped its own.
Where one of those rows names the file the call carried, that line is replaced; otherwise the row is written after the last of them, which is where the table ends.
A pipe inside the sentence is escaped on the way in, so the row a reader parses has two cells however the sentence was written.
Every part of the call is judged before the document is opened for writing: a path under no test root, a path that is no file of the project, a sentence that is empty or only spaces, a sentence breaking across two lines — which a cell of a table cannot hold, and which that project's own gate would go on passing, since it reads whether the cell holds anything — and a document holding no such table are each refused with nothing written — a row naming a file the project does not keep is a document that project's own gate refuses afterwards, which costs more than the refusal.
It stops working where a document keeps those rows in more than one table.

### Consequences

A project whose document keeps rows a reader expects last — a note, a file marked as not a suite — gets the new row after them, because the operation reads no meaning in the order of the table.
What this repository does about it is keep those two rows first instead, which costs nothing and leaves the end of the table always among the suites; ordering the whole table by path was the alternative, and it would have scattered the groups the table stands in — the installer beside adoption, the engine beside its floor, the three of the layer, the three of the standards.
A table that holds no row yet is still opened by hand: the heading over it is a sentence in the project's own words, and `FR-SPEC-180` settled for the first file of an area that the engine copies such words rather than inventing them, which here there is nothing to copy from.
That leaves one more act for the engine to take over, and `INV-SPEC-210` is where the whole of that work is stated.
