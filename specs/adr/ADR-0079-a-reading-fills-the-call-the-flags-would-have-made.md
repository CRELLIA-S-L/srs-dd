# ADR-0079 — A reading of the viewer fills the call its flags would have made

- **Status:** accepted
- **Date:** 2026-10-28
- **Related requirements:** FR-DB-020, IF-DB-020, FR-VIEW-010

## Context and problem statement

ADR-0078 gives a tool a call that returns its report, and five tools took it with one or three calls apiece.
The viewer answers eleven of the nineteen operations, and it answers them from one dispatch over one set of parsed arguments: the readings interact — a comparison travels inside a page, a listing's filters narrow an image, a path with a line in it answers from annotations where a path alone answers from three sources — and the order the branches are read in is itself behaviour, with two requirements written about that order.

## Considered options

1. Split the dispatch into eleven functions, each taking only what its own reading needs.
2. Name eleven calls that set the fields their reading uses and leave the rest at what this tool's own parser defaults them to, over the one dispatch unchanged.
3. Pass a list of flags to a function instead of to a process, which is `delegate` with the capture removed.

## Decision outcome

The second.

The first is the shape the code would have been written in had it been written this way, and it is not reachable in one step: splitting the dispatch moves the branch order into eleven places, where the two requirements about that order have nothing to hold, and every interaction between the readings becomes a thing to re-derive rather than a thing to leave alone.
That is a change to behaviour wearing the clothes of a refactor, and it is the one thing this migration promised not to be.

The third keeps the flags, which is what ADR-0078 is about removing: a caller spelling `--statements` is a caller that can misspell it, and the exit code would again be the only thing the call says.

### How it works

`_called(**fields)` asks this tool's own parser for the call it makes of an empty command line, sets the fields it was given on it, and performs the one dispatch with the sink collecting.
So a reading and the command line that used to spell it are the same arguments through the same branches, and the fields a reading takes are the flags' own names.

The sink is three functions — one line of the answer, part of it exactly as given, and a line that belongs beside it — and while nothing is collecting they write where this tool has always written, so `main` is unchanged for whoever runs the file.
The window is the whole call rather than the import inside it, because the renderer is imported lazily, deep inside a page.
An exit the dispatch raises is caught and becomes the code, as `delegate` catches it.

### Consequences

Eleven operations stop spelling flags, and every one of them answers byte for byte what the command line answered: thirty-one readings were compared against the tool's own process, and one case in the engine compares a call with the flags that spelled it, which is the only form of that comparison that can fail.
That case goes when the last tool stops having a command line.

The readings' fields are this tool's flag names, so renaming a flag renames a field; the names are published through `IF-DB-020` either way, and the engine's own parser is what a caller sees.
Splitting the dispatch stays available, and is now a change with nothing riding on it.
