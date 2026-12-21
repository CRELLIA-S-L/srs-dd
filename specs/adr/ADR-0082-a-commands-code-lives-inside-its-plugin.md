# ADR-0082 — A command's code lives inside its plugin

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-DB-020, FR-DB-040, FR-SPEC-010, FR-SPEC-020

## Context and problem statement

ADR-0078 and ADR-0079 made each tool callable and then carried the first of them into the engine's package, as a module beside the operations, with the operation calling it.
Read by the maintainer, that shape is two files where there should be one: the operation is the plugin, and a plugin that hands its work to a module next to it has only moved the question of where the code lives.

## Considered options

1. The implementation beside the plugins, as a module of the package the operation calls.
2. The implementation inside the plugin, with the shared parts factored out after every command has moved.
3. Shared libraries designed first, and each command's plugin written against them as it moves.

## Decision outcome

The second, on the maintainer's instruction: the code of a command is the plugin's, and what several of them turn out to share is lifted out once they are all here — not guessed at while eleven of them are still outside.

The first leaves every command in two files for no reader's benefit, and it was never agreed: it was chosen to avoid a redraw of the architecture layer, which is not a reason to shape the code.
The third designs the shared parts from the one or two commands already moved, which is the smallest sample this migration will ever have.

### How it works

A plugin holds the types its command is made of and answers with an `Answer` of its own: there is no second contract between the operation and the code behind it, so the text, what belongs beside it and the exit code stop being a triple handed across a boundary.

A tool that has not moved yet is reached through `srs_cli.tools` by name — at the moment it is used rather than when the module is discovered, because discovery imports every plugin and a plugin that imports its tools at the top makes every run pay for all of them.

A module no operation owns stays beside the package: the record shape, the specification's model and the page have no command of their own, and they are where the shared libraries will be when there is something to put in them.

### Consequences

Two responsibilities left `E-040` for `E-140` with their code (`M-010`), and that part is the release command now; the two plugins answer for what they carry through the forms `S-260` and `S-270`.

The annotations naming requirements over the whole population of tools — `NFR-SPEC-010` and `CON-SPEC-030` — did not travel with the code: a plugin is a module of the engine, as the other seventeen are, and the engine is held to the floor and the lint rather than enumerated in those two fields.
What the extraction of the shared libraries has to answer is whether the engine's modules are named there at all.

`computed` loses a caller with every command that moves, and with it the last reason `srs_cli.tools` exists.
