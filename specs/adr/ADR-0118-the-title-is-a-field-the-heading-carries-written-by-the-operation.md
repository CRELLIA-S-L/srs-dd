# ADR-0118 — The title is a field the heading carries, written by the operation that writes fields

- **Status:** accepted
- **Date:** 2026-11-20
- **Related requirements:** FR-SPEC-080

## Context and problem statement

Every reading of this specification treats a record's title as a field: the published model carries `title` beside `status` and `created`, a reading prints it when asked for `--fields title`, and the comparison between two revisions compares it along with every key of the block.
Nothing wrote it.
The operation that writes a field by identifier was worded to the block it writes into, so the one field an agent could not set was the one a record is read by — the heading had to be opened and edited by hand, which is the kind of write this engine exists to remove.
It was done by hand twice in one day, on this repository's own records.

## Considered options

1. **Declare the title a field the heading carries**, and let the operation that writes a field write it there.
2. **Declare it a part of a record's prose**, beside the statement and the rationale, written by the operation that replaces a part of what a record says.
3. **Move the title into the metadata block**, as a key like any other.

## Decision outcome

Option 1, which the maintainer chose.

**One address for every field.** Whoever knows how to set a status knows how to set a title, and the refusal that lists what the format declares lists them together.
Option 2 would have cost the same one word in a declaration and left the title readable as a field and writable as prose, which is the inconsistency this decision exists to end rather than rename.

**The declaration says where the field lives, and the block's own rules do not change.** The keys a block may carry are declared as they were, so a `title` key written inside a block is still reported as unknown; the name the heading carries is declared beside them, which is what the write and the printed vocabulary both read.

**Option 3 is the one that would have cost a migration**, and it buys nothing.
It would rewrite every record of every kind, change a heading shape that the citation form, the checker's rules and the readability of a diff all stand on, and leave the identifier alone on its line.
The title is already in a fixed place in every record; what was missing was saying so.

**What a write keeps.** The heading is rebuilt from where its own title starts, so the hashes, the spacing and the dash the record was written with are the ones it keeps, and a project writing its headings off a plain dash is not quietly normalised.
A heading carrying no separator at all is given the one the format shows, because there is nothing there to keep.

**What the format now refuses**, in the checker's own voice and before the file is opened: a name of no words, and a name carrying a line break, which would end the record where it stands.

## Consequences

The standard says it in two places — the shape of a record, and the field tables of both kinds that have a heading with a name.
The printed vocabulary names twelve fields where it named eleven, and the suite that holds that list to the standard's table reads the new row.

A record of the architecture layer and a decision still have their names written by hand: neither is addressable by this operation, which is the next thing the move takes away from the agent and not this record's business.
