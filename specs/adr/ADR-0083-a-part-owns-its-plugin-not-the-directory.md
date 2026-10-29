# ADR-0083 — A part owns its plugin, not the directory the plugin sits in

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-ARCH-010, FR-ARCH-640, FR-DB-040

## Context and problem statement

`ADR-0082` puts a command's code inside its plugin, and every plugin is a file in one directory — the operations directory, which the command's part claimed whole.
Read that way, a tool's code changes part the moment it moves: the first three took their requirements to the command with them, recorded as `M-010` and `M-020`.

Carried to the end, that reading empties five parts and dissolves them: the architecture document has exactly one file, and the checker, the viewer, the register and the layer lose the file each of them is mostly made of.
What would be left is one part holding the whole engine, and four numbers that have to stay dead so that an old review still leads somewhere.

## Considered options

1. Let the parts empty as their code moves, and dissolve each one as it does.
2. A part keeps the plugin that carries its responsibility, wherever the file sits; the command's part carries its own surface and the operations that hold no command's code.

## Decision outcome

The second, on the maintainer's decision: a part of this layer describes a responsibility, and reading the specification is still the checker's whether the code sits beside it or in a directory the command discovers.

The first reading is the directory's, not the design's. It would also lose the thing the layer is read for: the part that answers for the register, the layer or the page would stop existing while the responsibility is still there, and `arch/90-map.md` would answer "the command" to every question about who answers for what.

### How it works

The command's part carries `srs-dd/spec`, the five modules of the engine, the module that reaches a tool, and each operation that is only a surface over something else.
An operation that holds a command's code is carried by the part that answers for that command, and the requirements stay where they were.
So `FR-ARCH-640` — a path two parts claim belongs to neither — is what keeps this honest: the operations directory is no longer named whole by anybody, and every plugin in it is named once.

`M-010` and `M-020` are `abandoned`: the redraw they recorded is not happening.
`S-260` and `S-270` are `withdrawn` with them — they were written because the command's part was carrying obligations no form of it answered for, and that part does not carry them.
A form describing what a plugin is made of inside is worth writing when the part holding it is described as a whole, which is a separate act.

### Consequences

Nothing moves between parts for the rest of the migration: eleven more plugins will be carried by the parts that answer for them, and the one new path per move is the only edit the layer needs.

The command's part lists its operations one by one rather than claiming their directory, so a plugin added to the engine asks whose it is on the day it is written — which is the question this decision is about.
