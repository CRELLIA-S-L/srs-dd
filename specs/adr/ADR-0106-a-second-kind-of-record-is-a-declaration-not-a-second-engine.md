# ADR-0106 — A second kind of record is a declaration beside the first, not a second engine

- **Status:** accepted
- **Date:** 2026-11-16
- **Related requirements:** IF-SPEC-070, FR-CHK-360, FR-SPEC-080

## Context and problem statement

An open question was prose under a heading: written by hand, read by opening the file, and reachable by no operation.
Giving it a shape the engine can write, read and check means the specification holds two kinds of record where it held one, and every object the engine is made of was written for the one — the parser that reads a record out of a file, the object that says what a field may hold, the operation that writes a field, the reading that prints a record.

The maintainer set the constraint the options are judged against: the record's structure is to be as close to a requirement's as it can be, so that one engine serves both rather than a mechanism per kind of record.

## Considered options

1. A question keeps its own everything: a parser, a checker and the operations it needs, beside the ones a requirement has.
2. A question is a requirement — the same fields, the same statuses — written in another file.
3. A question is a record of the same shape, and the differences between the two kinds are declared in one place that the existing objects read.

## Decision outcome

The third.

The first is the mechanism the constraint forbids, and the cost is not the writing but the drift: two parsers disagree about a fenced block in an example the first week somebody changes one of them.
The second is cheaper still and false — a question has no verification method, no code and no tests, and `status: implemented` on a question is a sentence nobody can read — so the fields a requirement requires would be carried as ceremony and the checker would report their absence as an error.

## How it works

A kind is a thing with a name, the sets its values come out of, the keys it must carry, the keys it knows and which of its fields hold a list.
Two of them are declared beside each other where the format is declared, and every object that was written for a requirement takes the kind it is asked about: the object that says what a field may hold is asked for a question's fields against a question's sets, the operation that writes a field finds the record among the requirements and then among the questions and spells a list field as that kind declares it, and the one parser reads both, parameterised by the heading a kind is found by.

What is genuinely the second kind's own is the checker's reading of it — the rules about `settled_by` and about the records a question's links name — and that is a reading over the parsed records rather than a parser of its own.

### Consequences

A third kind of record is a declaration and a reading, which is the whole of what this buys.
The one parser now has a heading pattern passed in rather than built into it, so a caller that forgets it reads a file for the wrong kind of record and finds nothing — a silence rather than an error, which is the price of the parameter.
Two kinds share the field names they have in common, so a field that means one thing on a requirement and another on a question would be a mistake this makes easy to write and nothing catches.
