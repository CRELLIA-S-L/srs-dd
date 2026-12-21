# ADR-0126 — A measurement the table was never for is refused at the write, reported where it stands and taken out by a verb of its own

- **Status:** accepted
- **Date:** 2026-12-03
- **Related requirements:** FR-SPEC-320, FR-SPEC-330, FR-CHK-370

## Context

`SRS-DD-ART-050` divides the four verification methods: a requirement with `verification: T` is asserted by the suite its `tests` field names, and verification by `D`, `I` or `A` is carried out as the verification document describes. The table `FR-SPEC-310` writes into is that description's table, and the standard narrows it in so many words — the measurements recorded for a requirement verified by demonstration, inspection or analysis.

Nothing held anybody to it. The operation resolved the requirement a call named and never read its method, no checker opened that document at all, and three rows of this repository's own table stood through two releases carrying the figures that settled the width of a pool — a requirement verified by test, measured as if the row were its conformance. The maintainer's reading is that such a figure belongs in the decision it settled, and that the engine should refuse it rather than leave it to whoever reads the file next.

The hard part is what the engine may judge. What a measurement says is the caller's sentence, which nothing here composes or inspects, so a rule over the content of a row is a rule only a person can apply. One thing is not the content: which requirement the row is recorded against, and what that requirement's method is. Three choices followed.

## Options

1. **Read the row.** Refuse or report a sentence that reads like a figure about a design rather than evidence. Needs a judgement of prose, which is the one thing this engine does not do.
2. **Read the method.** Refuse at the write, report where a row already stands, and give the row a way out — the pairing is wrong whatever the sentence reads, and the pairing is two fields.
3. **Leave it to the standard.** The sentence is written; a project that breaks it is a project that did not read it.

For the way out, three more: a flag on the operation that writes a row; a mode of the verb that deletes a record; a verb of its own.

## Outcome

**The method, in three places, and a verb of its own for the way out.** The write refuses and names where a figure that settled a design is recorded instead, which is what makes the refusal a route rather than a wall; a rule reports a requirement a suite asserts that the table holds rows for, which is the table's second reader and the only one that reaches a row written by hand or written before the refusal shipped; and one operation takes every row of such a requirement out.

The removal is a verb and not a flag. The write composes a row out of what the caller said and the removal addresses a set of rows by the requirement alone, so the two share no argument; and the verb that deletes a record is addressed by the record it deletes, where here the record stays and what goes is written about it.

Where the table is found is one fact in one place — the shape of a row of three columns, in the module every reading of the specification is written against. Three readings ask for it, and a second spelling of it is a reading that stops finding the table on the day the other two still do.

## Consequences

The remainder is named rather than closed: a figure that settled a design recorded against a requirement verified by `D`, `I` or `A` is not detectable, because there a measurement is the right kind of content for that file and only the sentence differs. That one stays a person's to see.

The rule arrives at the price `FR-CHK-370` states and for the reason it gives, so no project's gate reddens on the upgrade that brings it.

The table stops being append-only for one kind of row. For every row that is evidence it still is, and the sentence under the table says why; what may now go is a row of a requirement whose conformance rests on a suite, which is a row that was evidence of nothing.
