# ADR-0099 — A record is printed in one form, and a reading chooses which of its fields

- **Status:** accepted
- **Date:** 2026-11-08
- **Related requirements:** FR-VIEW-450, FR-VIEW-460, FR-VIEW-470

## Context and problem statement

Thirteen readings print a record and each printed it in a shape of its own: the listing in four columns, the record in labelled lines with its links arrowed, the derivation in box drawing, the place in numbered source, the citation in one line of prose.
An agent that has read one of them has learned nothing about the next. Measured over eight sets of bench traces, 836 tool calls: 87 of them opened a requirement's file by hand, and the listing hands out the path that makes it possible.
The shapes also disagree where they describe the same thing: the record reading omits an empty link field and the listing prints it, the words `derived by` in one reading are the word `derived` in another, the box drawing repeats a node the graph reaches twice.

## Considered options

1. Leave each reading its own shape, and write the shapes down.
2. One form for a record, which every reading widens or narrows.
3. One reading taking a mode.
4. The machine-readable model for every reading.

## Decision outcome

The second. A record is the identifier and its fields, one to a line and indented under it, in a fixed order, and a reading differs from its neighbour by which of those fields it prints and by nothing else.

The first is what there was. The third is `ADR-0075`'s rejected option and nothing here reopens it: the verbs stay, and what becomes a parameter is the projection, not the operation.
The fourth was measured and costs more than it saves — the fields of one record as JSON are longer than the fields as lines, and every reading would pay the quoting for the one caller that parses.

### What a record carries nothing for

A field the record carries nothing for is printed with one sign, `N/A`, rather than left out.
Of the three ways of asking where an unrealized requirement is realized, the first answered with a sentence of prose, the second with a bare identifier and nothing under it, and the third with the field missing from the card, and none of the three can be read as *nothing* rather than as an answer that stopped early.

Two signs were weighed against it. The empty of each kind — `[]` for a field holding identifiers, nothing after the colon for a word — has to be read against which kind of field it is, and `status` and `created` have no empty of their own.
The word `none` is one sign for every kind, as this is, and a record's own text could hold it; the abbreviation appears in no statement, title or path.

Measured over the forty-seven requirements of the VIEW area: a card carries 10.6 of the twenty fields it prints, so the answer grew from 1 641 lines to 2 084 and from 76 377 characters to 84 567, a tenth more. The listing did not grow at all, since every record carries its status and its title, and neither did the listing with the statements.

### Consequences

The derivation is a selection and no longer a shape: what the walk reaches is printed as a flat set of blocks, each identifier once, which is also the only form that is honest about a graph with diamonds in it.

Six readings described their own projection — the listing's line, the statements under it, the bare record, the linked records, the place and the source — and each of the six is kept, as the name of a set of fields rather than a shape: `--bare`, `--statements` and `--linked` are the defaults a caller reaches for most, `--where` and `--source` are the fields `where` and `source`, and a call that wants anything else names it. Two of the statements were reworded where they described the old shape rather than the obligation — the statement printed "beneath the line" of a listing, and the notice about a region with no end marker printed "in the line that names" it — and `FR-VIEW-320` lost the file it printed.

Measured on this specification: one full record grows by 3%, a listing of 105 records by 25%, and the saving is every call an agent makes to learn a shape it could have assumed.
