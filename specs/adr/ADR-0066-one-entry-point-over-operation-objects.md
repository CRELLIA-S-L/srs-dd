# ADR-0066 — The tooling is reached through one command, and its operations are objects

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** FR-DB-010, FR-DB-020, FR-DB-030, IF-DB-010, IF-DB-020, NFR-DB-010

## Context and problem statement

The tooling is seventeen files invoked by path, and answering "which of them answers this question" costs more than guessing.
Measured over five weeks of sessions in six projects installed from this framework: 60% of the lookup chains of three calls or more began with a file read, a bare identifier or a search, and the funnel the procedures prescribe began 3.2% of them; 1 819 windowed reads of specification files went through the shell against 113 calls of the mode that answers the same question.
An instruction has been in `.claude/skills/srs/SKILL.md` all along and lost sixteen to one, so the entry has to become the cheapest thing available rather than the best advised.

## Considered options

1. Keep the scripts and add flags to each — the call stays a guess among seventeen files.
2. One entry point dispatching to functions — the surface is single, and every obligation about it (the exit code, the machine-readable form, the listing) is implemented once per function.
3. One entry point over operation objects of a published abstract type.

## Decision outcome

Option 3. The surface is what callers name, so it has to be one; and the four obligations the surface carries — the operation named by the first argument, the exit codes, the machine-readable answer, the printed list of operations — are properties of a type rather than habits of seventeen functions.

### How it works

An operation is an object of the abstract type the command publishes (`IF-DB-030`), with the operation's name, the arguments it accepts and the call that produces its answer.
The call produces an answer object, which renders itself as text or as JSON (`IF-DB-020`) and carries the severity the exit code is computed from (`IF-DB-010`).
The registry holds the operations by name and prints the list on an empty or unknown first argument (`FR-DB-030`).
So each obligation has one place: the listing is the registry's, the JSON is the answer's, the exit code is the answer's severity read once, and coverage (`FR-DB-020`) is an assertion about the registry rather than a tour of seventeen files.

### Consequences

Easier: an operation added anywhere gets the exit codes, the JSON and the listing without writing any of them.
Harder: the shipped scripts become internals and every path named in a document, a procedure or a `code` field moves with them, which is a migration and not a rename — 270 of this repository's 491 requirements name a tool in `code` or `tests`.
Accepted knowingly: during the migration the command and the old scripts both exist, and the acceptance for every operation moved is differential — the same answer obtainable, with byte-for-byte sameness required only where a generated file is compared with what git holds.
