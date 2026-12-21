# ADR-0065 — A decision is resolved by its identifier, never by the name of its file

- **Status:** accepted
- **Date:** 2026-10-24
- **Related requirements:** IF-VIEW-020, FR-VIEW-425, FR-ARCH-870, FR-ARCH-370, FR-ARCH-420

## Context and problem statement

`IF-SPEC-030` says a decision's identity is the `ADR-NNNN` of its heading and that the name of its file is a convention.
The architecture layer said otherwise in code: it resolved `decisions` and a move's `adr` against the model's list of documents by matching the file name, and `srs-dd/arch.md` told an author to name a decision "by the numbers `specs/adr/` spells".

Measured on 2026-10-23 over the six projects installed from this framework: 378 decision records, 252 of them in three projects named with no identifier in the file name at all.
In those three the rule resolved nothing, and one project had written bare numbers into its own layer to make the names match — values no other tool of this framework accepts.

## Considered options

1. Resolve by the identifier the record's own head carries, published in the model.
2. Keep resolving by the file name and add a rule that holds the name to the identifier.
3. Accept both the identifier and the bare number in the layer's fields.

## Decision outcome

The first. The second is a rule that would fire on 252 records in the field on the day they upgrade, and it would be enforcing a convention this framework has twice refused to fix.
The third buys those two values in one project at the price of a second spelling of an identifier for everybody, forever, in fields that are read beside `--cite`, which accepts one.

### How it works

The viewer publishes the index it already computes (`IF-VIEW-020`): the identifier from the head, the title, the path, the status and the requirements the record names.
The layer reads it through `--json`, as it reads the requirements, and resolves a name by looking it up.
No tool opens a file under `adr/` to find out what it is any more, and the file name is left to whoever writes it.

### Consequences

A project whose layer named a decision by its bare number gets an error on the upgrade, naming the identifier to write instead — one installed project, two values, a one-line edit.
This repository renamed the eight records whose files had drifted from its own convention, for a reader greping the directory and not for any tool.
