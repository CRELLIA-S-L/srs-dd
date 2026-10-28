# ADR-0080 — The layer's readings are split, because they do not interact

- **Status:** accepted
- **Date:** 2026-10-28
- **Related requirements:** FR-DB-020, FR-ARCH-100, IF-ARCH-020

## Context and problem statement

ADR-0079 kept the viewer's one dispatch and named eleven calls that fill the arguments it reads, because the viewer's readings interact and the order its branches are read in is behaviour two requirements are written about.

The layer's checker is the other shape. Its six readings — the check, the plan, the draft, the price, the drivers, the citation — each returned out of the dispatch without touching another, and each was already a function of its own; what they share is the five files loaded before any of them and the refusal each of those can produce.

## Considered options

1. Fill the arguments this tool reads, as ADR-0079 does for the viewer.
2. Split the dispatch: the loading becomes one call, each reading becomes a function of what it needs, and the flags choose between them in `main`.

## Decision outcome

The second, because here it is not a change to behaviour: a reading that returned out of the dispatch and a reading called by name run the same statements in the same order, which thirteen comparisons against this tool's own command line confirm, and the fourteenth is the write the check performs.

The first option would have worked and would have left this tool parsing its own `sys.argv` by string membership behind the call — the one thing a caller inside the repository has no business being asked for.
The difference between the two tools is the branches, not the preference: ADR-0079's first option is right here and wrong there.

### How it works

`read_layer` is the prologue — the configuration, the model, the edges, the facts and the declarations, with the optional layer's absence refused once — and answers with what it read or with the code the refusal exited with.
Each reading takes it, computes, and returns the code it always returned; `main` parses the flags as it did and chooses between them in the order the dispatch read them in, so a call naming two readings answers with the same one as before.
The sink is the viewer's (ADR-0079), with one addition: the one reading written against a stream is handed the sink wearing a stream's face rather than rewritten.

### Consequences

Six readings of the layer are callable, and the operation performs the one the call asked for rather than spelling flags for the tool to parse again.
Every tool that computes an answer is now callable: seven of the nine, with the gate and the upgrade left, and `delegate` and `switches` have one user each, which is the gate.
The gate's own reason for being a child was that its text is three words and its reports are written by the checkers it runs — and all three of those are callable now, which is a reason that has gone (ADR-0077).
