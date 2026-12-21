# ADR-0076 — The viewer is split by answer, and every other tool is one verb

- **Status:** accepted
- **Date:** 2026-10-28
- **Related requirements:** FR-DB-020, FR-DB-030, FR-DB-040

## Context and problem statement

`FR-DB-020` asks the command for every answer the shipped tooling offers, and `ADR-0075` cut the first three of them without settling the rest.
The tooling is not uniform in the way that matters here: the viewer answers eleven different questions behind twenty-six flags, while each of the other eight shipped commands answers one question and uses its flags to say how — whether to write what it regenerates, what a warning is worth, which form the page takes.

## Considered options

1. One verb per tool, the viewer included — nine verbs, and the viewer's one verb carrying twenty-six flags.
2. One verb per answer everywhere — a checker that writes and a checker that does not become two operations.
3. The viewer split by the answer wanted; every other tool one verb carrying its own switches.

## Decision outcome

Option 3, as nineteen operations: `show`, `list`, `diff`, `cite`, `vocabulary`, `summary`, `areas`, `coverage`, `page`, `model` and `graph` out of the viewer, and `check`, `gate`, `dates`, `baseline`, `upgrade`, `grounds`, `arch` and `arch-doc` for the rest.

Option 1 keeps the trade the command exists to remove: a caller who knows what they want to read has to know which of eleven readings the viewer spells which way, which is the lookup `FR-DB-010`'s rationale measured.
Option 2 splits what nobody asks for separately — nothing in the record of five weeks of sessions shows anybody wanting a checker that writes as a different question from one that does not — and it would turn every switch a tool gains into a new verb.

The line between the two halves is not the tool but what a flag does: a flag that names a different answer is a verb, and a flag that says how the answer is produced is a switch. `--areas` and `--coverage` name different answers; `--no-write` and `--strict` do not.

### Consequences

Nineteen operations, not the fourteen `ADR-0075` counted: the viewer's page, model, drawing and summary are four answers rather than the two that record anticipated.

A tool's switches pass through under their own names, so a switch added to a tool is a line in one operation and nothing else; `switches` on the published surface is that line.

A verb with a hyphen in it is a module with an underscore — `arch-doc` is `arch_doc.py` — because a module is imported by its name and a hyphen is not part of one. `tests/engine/test_discovery.py` asserts that mapping for every operation in the directory.

An element and a record of the grounds register are still cited through their own tools, `arch --cite` and `grounds --cite`, while `cite` is the viewer's.
Routing one `cite` by the kind of identifier it is given is a change of behaviour rather than a move of one, and it is not made here.

The command now leans on nine parts of this project, where it leaned on three.
That is what an entry point is, and it is the reason `E-140` was cut as a part of its own rather than added to the viewer.
