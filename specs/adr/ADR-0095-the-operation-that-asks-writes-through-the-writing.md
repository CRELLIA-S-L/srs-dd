# ADR-0095 — The one operation that asks writes through the writing, and nothing is published for it

- **Status:** accepted
- **Date:** 2026-10-30
- **Related requirements:** FR-INIT-130, FR-INIT-440, FR-DB-050

## Context and problem statement

Every operation of this engine answers with a value, and one file writes.
One operation cannot work that way: `FR-INIT-130` asks the upgrade to show the version transition, the notes and the file list and then ask whether to go on, and the question decides the answer it would be waiting for.

The rule that one file writes was made so that the way this engine writes can be changed in one place, rather than hunted for across the modules.
It was read here as a stronger rule — that an operation may not know what writes — and that reading is what this decision reverses.

## Considered options

1. The upgrade prints and reads at the process's streams itself.
2. The upgrade uses the writing directly: it constructs it and calls the line and the question on it.
3. The writing is handed to every operation as a parameter of its call.
4. A line and a question are published on the surface, answering nothing where nobody is listening, inside a window the command opens for the length of a run it writes.

## Decision outcome

The second.

The first ends the rule the other three keep: a `print` elsewhere in the engine stops being an error and becomes a matter of taste, and the lint rule that enforces it is lifted for one file.
The third changes the published call of all twenty operations so that one of them can ask a question, and hands the other nineteen something they must not use.

The fourth was built and is what this decision removes. It cost a published type, a process-wide attribute holding whoever writes the run, two calls that answer nothing outside the window, a window the command opens around every call, and the obligation — which no reading of the code states — that the window is closed again.
Against that it bought one property: a caller asking only for an answer could not be written to or asked anything. The upgrade is the operation that fetches over the network, runs an installer and hands it the terminal, so that property was never true of it; the window guarded a question while the child process wrote freely past it.
What is left is five lines in the one plugin that converses.

### Consequences

The reach is two ordinary calls on the writing, so it is read where it is used and nowhere else, and a reader of the surface meets the operation and its answer and nothing else.
An operation other than the upgrade can now write, with nothing in the way but review: the engine has no mechanism that refuses it, and the rule that one file writes is carried by the lint rule and by this record.
A caller that hands the command another writing does not capture the upgrade's two lines, which go to the process's own streams, as the installer's output already did.
