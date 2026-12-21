# ADR-0077 — Two tools are run as children of the command

- **Status:** accepted
- **Date:** 2026-10-28
- **Related requirements:** FR-DB-020, IF-DB-010, IF-DB-020

## Context and problem statement

An operation reaches a tool that still computes its answer by `delegate`, which runs that tool's own `main` in this process with both streams held, so that everything it printed becomes the answer and its exit code becomes the severity.
Two of the shipped tools do not answer that way.

The gate's own text is three words long: the reports a reader needs are written by the checkers it runs as child processes, which inherit the terminal rather than this process's `sys.stdout`.
Delegated, it answers with its own two lines and the checkers' reports appear beside the answer, in neither of the two forms `IF-DB-020` promises.

The upgrade prints the version transition, the upgrade notes and the file list and then asks whether to go on.
Delegated, the question is written into a buffer nobody is reading, and the run hangs with an empty screen.

## Considered options

1. Delegate both, and accept half an answer from one and an invisible question from the other.
2. Require `--yes` through the command and refuse the conversation, delegating the rest.
3. Run those two as child processes of their own: captured for the gate, holding the terminal for the upgrade.

## Decision outcome

Option 3, as `spawn` beside `delegate` on the published surface, with one switch — whether the tool converses.

Option 1 loses an answer the tooling gives today, which is the one thing `FR-DB-020` forbids.
Option 2 loses the answer that matters most about an upgrade: what would change, read before anything is written, which is what the tool is built around.

### Consequences

The gate costs one interpreter start more than a delegated tool, and answers with everything it and its children printed.

The upgrade's answer carries no text: the person already has it. Its machine-readable form is the tool, the severity and the fact that it was written to the terminal — which is the availability `IF-DB-020` promises rather than a shape it fixes, and the number `IF-DB-010`'s rationale says a caller branches on.

A third tool that converses, or that writes its answer through programs of its own, is one line: `spawn` rather than `delegate`.
Nothing about the operation changes, because what an operation returns is an `Answer` either way.

**Note, 2026-10-28.** Half of this decision has since been reversed: the gate's reason was that its reports are written by the checkers it ran as children, and those checkers answer with their reports now, so the gate is called (ADR-0081).
The upgrade's reason stands, and `spawn` stays for it.

