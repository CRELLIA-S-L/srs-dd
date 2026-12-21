# ADR-0105 — A file the system will not open is refused where the call is answered, not in each operation that writes

- **Status:** accepted
- **Date:** 2026-11-16
- **Related requirements:** INV-SPEC-220, IF-DB-010

## Context and problem statement

Six operations write a file of the specification, and every one of their writes was unguarded: a document whose permissions forbid writing gave the file system's own error with a traceback, where the command owes a refusal.
One of the six guarded something — the baseline reads its log inside a guard — which is the shape of the answer owed, and five of six not having it is what made this a decision rather than a copy.

## Considered options

1. A guard in each of the six operations, each composing its own refusal.
2. A thing the operations ask before writing — whether this file can be written — consulted by each of them.
3. One guard where the call is answered, turning the failure into the refusal the command publishes.

## Decision outcome

The third.

The failure is the same wherever it happens and so is the answer owed for it, so a guard written six times is one that will be written five times after the next operation is added.
The second option is the same code in one place with six call sites, and it buys what the third does not: a refusal before the first write rather than at it.
That is worth nothing here, because a write opens its file before it truncates anything — so a file the system will not open is a file nothing has touched — and the one operation that writes in more than one step needs the one directory above all three of its writes, so the first of them is where the failure arrives and the two after it never run.
Asking a second time what the open is about to answer is a question whose answer can change in between, and the answer would still have to be caught.

## How it works

The call is answered in one place, and that place now answers an `OSError` from any operation as a refusal: the operation's own name, the file the error carries, and the reason the system gave, with the exit code `IF-DB-010` publishes for a call that could not run at all.
An error raised over no particular file carries no name, and the refusal then says a file this call had to open rather than the word `None`.
The refusal is an answer like any other, so the machine-readable form carries it in the same field every other refusal uses.

It reaches further than the writes: a reading that cannot open a file it was asked for is refused the same way, which `INV-SPEC-220` does not oblige and does not forbid.

### Consequences

The prefix a refusal opens with is now composed in two places — where an operation refuses a call of its own, and here — and `tests/unwritable.sh` reads it in both, which is what keeps the two from drifting; the alternative was for the command to import the operations' own voice, which runs against the direction that package is written to be imported in.
A failure arriving after a file has been opened is not reached: a disk with no room leaves that file truncated, because that is the point at which a write stops being an open.
An `OSError` a defect raises, rather than a file the system refused, now reads as a refusal instead of a traceback, which is harder to recognise as a bug.
