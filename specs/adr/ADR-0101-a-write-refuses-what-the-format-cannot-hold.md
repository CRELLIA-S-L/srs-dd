# ADR-0101 — A write refuses what the format cannot hold, by the format's own rules

- **Status:** accepted
- **Date:** 2026-11-09
- **Related requirements:** FR-SPEC-130, FR-SPEC-140, FR-CHK-340, FR-CHK-350

## Context and problem statement

The two operations that write a requirement validate the shape of the call and nothing about the record it produces.
`FR-SPEC-080` checks that the field has a name the format declares and writes whatever value came with it; `FR-SPEC-090` checks that the block exists and writes it whatever it holds.
So `status=`, `status=banana`, `verification=Q`, `created=not-a-date` and `superseded_by=FR-NOPE-999` each landed in a target's specification, and a block with no status was written and answered with an identifier.
The first thing to say so is the next `check` — one round trip later, and the authoring procedure ends at the written requirement, so what reads that file next may be a commit.

## Considered options

1. Leave it to the checker, which is where every such rule lives today.
2. Give each write its own table of what a field may hold.
3. Ask the format's own vocabulary at the write, and refuse what it does not define.
4. Run the checker over the record the write would produce and refuse whatever it would report.

## Decision outcome

The third.
The second is the one to beat and loses on drift: two lists of the statuses are two lists, and the one in the write would be the one nobody updates — the reason `INV-SPEC-110` exists.
The fourth refuses too much: the checker answers from the repository as well as from the format, so a link written before its target and a path written before its file — an ordinary order of work — would be refused, and a write would cost a full read of the specification.

### How it works

What a key may hold is declared once where the checker reads it — the set the format gives `status` and the one it gives `verification`, the form it states for `created`, and the keys it requires of every record — and the refusal asks two questions of it in the order a record is built.
Is the value one the format defines for that field — the six statuses, the four methods, a date of the form the standard's table states, an identifier whose area the configuration declares: `FR-SPEC-130`, which an empty value fails wherever the format says what the field holds.
Does the record about to be written carry every field the format requires: `FR-SPEC-140`, after whatever the operation supplies itself, which is why the date the caller left out is still filled rather than refused.
It stops working where the format states a form the declaration does not carry, and a field added to the format without a line there is permitted whatever it is given. The date was that case until this decision: the standard stated the form and nothing read it, so a refusal only at the write would have let a record written by hand pass the check — `FR-CHK-350` is that rule at the read, and `FR-CHK-340` is the number the sets have carried unwritten since the first checker.

### Consequences

A vocabulary that grows is refused at the write with neither requirement touched, and the write stays one read of one file.
A field is no longer cleared by writing it empty, since an empty scalar is a value the format does not define; a list field keeps the empty list, which `FR-SPEC-080` writes on purpose.
Two refusals rather than one: a value that is there and wrong, and a field that is not there, so an empty required field is refused as a value and never as an absence.
