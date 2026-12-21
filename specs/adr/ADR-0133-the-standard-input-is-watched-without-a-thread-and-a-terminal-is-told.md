# ADR-0133 — The standard input is watched without a thread, and a terminal is told instead

- **Status:** accepted
- **Date:** 2026-12-08
- **Related requirements:** IF-DB-040, IF-DB-050, IF-DB-060, FR-CI-280, FR-DOC-230

## Context and problem statement

`Q-250` recorded that every write taking a record on the standard input reads it before it resolves anything, and that a stream nobody closes is waited on for as long as it stays open.
It left four ways out and the measurement to choose between them had not been taken.

## Considered options

1. Resolve what can be resolved before reading. Leaves a call whose identifier does resolve — the ordinary one — waiting.
2. Refuse a standard input that is a terminal. Measured: a shell started by an agent's tool call has no terminal, `[ -t 0 ]` and `sys.stdin.isatty()` both say so, and neither has a check under a runner. The stream that stood for nineteen hours was a pipe, so this answer never fires where the problem is.
3. Hand every check a standard input already at its end. Two clauses, and it ends the loss inside a run whatever the checks do — but it says nothing to anybody calling an operation by hand. Kept, as `FR-CI-280`.
4. A limit on the wait itself. The only answer that reaches a pipe, which is what the callers of this project's operations actually hand over.

A limit can be taken two ways, and the difference is not a matter of taste.
A reader in a daemon thread, joined with a timeout, aborts the process: twenty runs of twenty died with `Fatal Python error: _enter_buffered_busy: could not acquire lock for <_io.BufferedReader name='<stdin>'> at interpreter shutdown, possibly due to daemon threads`, exit code −6, and twenty-four such runs left twenty-four crash reports and twenty-four system dialogs on the machine they were measured on.
`os._exit` after the refusal silences it, twenty of twenty, at the price of leaving the process without the command's own answer path.

## Decision outcome

The stream is watched with `select` and read by the main thread that always read it.
Nothing is started, so nothing is torn down and there is no abnormal exit to explain to the person: twenty refusals of twenty left code 2 in 0.35s, no `Fatal` on the error stream and no new crash report.

The same reading answers two failures that cost a traceback before it (`IF-DB-060`), and it asks nothing about what the stream holds, which a reader of the stream itself cannot avoid: a two-byte letter arriving in two writes, the second of them after the limit, is a false refusal for a reader asking for one character and no refusal at all for a watch that asks only whether anything can be read.

What the limit cannot cover is a writer that writes one character and stops; that call still waits.
A second limit, on the silence between characters, would answer it and was rejected: it adds a number nobody can derive and a second kind of false refusal, for a case nobody has met.

### How it works

`select` is asked whether the stream has anything to read, for the number of seconds `IF-DB-040` names.
Nothing readable at the end of it is the refusal.
Readable means a writer has written or has gone — which of the two is the read's business — and from there the record is read to its end with no limit at all, because a writer that exists is one whose pace is its own.

Where the stream cannot be watched the read is the one it always was, which is Windows and is why `FR-DOC-230` exists.
A terminal is not watched either, and is told what is being read from it instead (`IF-DB-050`).

### Consequences

A call that forgot its heredoc answers in ten seconds instead of standing until somebody notices.
A check that reads its own standard input fails in milliseconds under either runner.
The limit is one number in the engine and an environment variable a lab sets, so no project declares anything and no configuration grows a key.
On Windows nothing changes, which the installation document now says.
The engine gains a platform difference it did not have, and that is the debt taken knowingly.
