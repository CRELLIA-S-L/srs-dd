# ADR-0078 — An operation asks a tool for its report as a value, and the files move later

- **Status:** accepted
- **Date:** 2026-10-28
- **Related requirements:** FR-DB-020, IF-DB-010, FR-DB-070

## Context and problem statement

Nineteen operations answer through nine tools, and every one of them is reached by standing in for this process's arguments and holding both streams for the length of the call (`delegate`, and `spawn` for the two that write through children of their own).
The maintainer asked for the step that ends this: the tools' code in the plugins, and `delegate`, `spawn`, `switches` and the argument substitution gone.

Two things are tangled in that step, and they have different prices: a tool's code becoming callable, and the file it lives in moving into the package.

## Considered options

1. Move each tool's file into the engine package, then call it from its operation.
2. Give each tool a call that returns its report, and move the files later, as one act of their own.
3. Keep delegating, and publish the machine-readable form some other way.

## Decision outcome

The second. It removes, per tool, the whole of what the step exists to remove, in a change whose observable output is identical and whose blast radius is one tool and one operation.

The first pays first and gains later: a file that moves takes with it every `code` field naming it, its annotation regions, the installer's own tuples, the field of `FR-INIT-280`, and the labs of the thirteen suites that copy tools into a directory of their own — and not one line of the machinery is gone until the call is callable, which is the whole content of the second option.
So the second is also the first step of the first, and nothing done here is undone by the move.

The third leaves two argument parsers in front of every operation and the exit code decided by reading text somebody captured.

### How it works

A tool grows a call that returns what it would have printed and the number it would have exited with — `report(...)` for the dating command — and its `main` becomes the same call written to the stream that number picks.
The text returned is what the capture produced, line for line, so the suites that assert the tool's own output are held to the same bytes and are the check on the move.

`computed(name, function, **arguments)` in `srs_cli.surface` is the operation's side: the tool is named rather than imported for the reason `srs_cli.tools` gives, the call on it is named too, bytecode stays off for the call as well as for the import that found the tool, and a tool this project does not have is refused exactly as `delegate` refuses it.

### Consequences

Each tool gains a boundary it did not have, and a caller inside the repository can read an answer without capturing a stream.
`delegate` and the argument substitution stay until the ninth tool is ported, and the two children stay until the gate and the upgrade are; the file is honest about being what the migration is left of.
A ported operation's machine-readable form is still its text in a list: a tool that returns structure is a later change, and `IF-DB-020` already allows it.
The files' move into the package is now a separate act with one question in it that is not an engineer's — whether a project's own `python3 srs-dd/tools/srs_*.py` keeps working afterwards — and it is written where the project keeps such questions.
