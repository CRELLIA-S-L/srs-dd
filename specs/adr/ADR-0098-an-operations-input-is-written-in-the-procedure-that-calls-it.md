# ADR-0098 — The contract of an operation's input is written in the procedure that calls it

- **Status:** accepted
- **Date:** 2026-11-07
- **Related requirements:** FR-SKILL-965, FR-SPEC-090, FR-SPEC-100

## Context and problem statement

`FR-SPEC-090` and `FR-SPEC-100` write a requirement from text given to the operation, and nothing says how that text arrives or what it holds.
Measured over six runs of the scenario that writes a requirement: `srs-dd/spec new --help` was called once in every one of them, and in every one the engine's own source was read as well — `ls srs-dd/tools/srs_cli/`, a search for `stdin`, then `ops/new.py`. Two to three calls per run went on reading the implementation of a write the procedure had just asked for, and the help those runs did read names the flags and says nothing about the input.
`srs-dd/standard.md` holds no occurrence of `standard input` or of `stdin`. It describes the record as it lies in a file, which is a different thing from the contract of an operation.

## Considered options

1. The operation's own `--help`.
2. The reading that prints the vocabulary of a block.
3. The agent guide the framework ships.
4. The procedure that calls the operation.
5. A separate file describing every command, referenced from the guide and the procedures.

## Decision outcome

The fourth: the authoring procedure carries the call and the input, which is `FR-SKILL-965`.

The first and the second are each a call, and a call is the cost this removes. The vocabulary of a block is a lexicon of words; an operation's input is a contract, and an output already asked for in every run is the wrong place to join the two subjects.

The third is the near miss. The guide is in the context of a session without any call, and it reaches an agent that invokes no procedure at all — but it has fourteen words of room against its budget, 2 786 of 2 800, and the region goes into both guides word for word, so every word there is paid twice. Raising that ceiling is what `INV-SKILL-020` is for and is the maintainer's to do; what it would buy is reach for a contract with exactly one reader, since one operation reads the standard input and one act calls it.

The fifth was the maintainer's own proposal and the traces answer it: across those six runs the help was asked once each and always for the same operation, and no run looked up a flag of `list`, `show`, `grounds` or `check` — the flags are in the guide's one-line entries and they were enough. A manual of every command would answer a question no run asked. It is also not free in the way it looks: a file referenced from everywhere is either fetched, which is a call, or imported like the guide, which is the same context under another budget line. Where it earns its place is taking over the guide's long operation entries rather than adding to them, and that is a larger change than this one.

### Consequences

The procedure carries both forms of the call — the one that takes an area and a type, and the one that writes beside an existing requirement — and what the block holds in the order it holds it.

`srs-drive` and `srs-harvest` reach it by pointing at `srs-new`, which is how they already reach the rest of that dialog.

An agent that writes a record while invoking no procedure still has only the guide's single line, and that is accepted rather than overlooked: the measurement is of agents that do invoke it, and the guide's ceiling is a decision of its own.
