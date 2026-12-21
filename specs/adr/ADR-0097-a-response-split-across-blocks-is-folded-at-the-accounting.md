# ADR-0097 — A response split across content blocks is folded at the accounting, not in the trace

- **Status:** accepted
- **Date:** 2026-11-03
- **Related requirements:** FR-SKILL-310, FR-SKILL-500

## Context and problem statement

`FR-SKILL-310` reports what a run burned over all its turns, each turn re-reading the context before it.
The client prints one `assistant` event per content block of a response, and every one of them carries that whole response's usage, so a response of three blocks arrives as three identical records.
The accounting kept one record per event and charged the response once per block: between 1.84 and 2.45 times over on the traces on disk, by a factor that is each run's own, which leaves two runs incomparable in the one number the requirement exists to produce.

## Considered options

1. Fold as the trace is built, in `trace_of`.
2. Fold at the accounting, in `account`, leaving the trace as the client printed it.
3. Key the fold on the response's own identifier out of the stream.

## Decision outcome

The second, folding a record that equals its predecessor in all four usage numbers.

The duplicates are inside the traces already saved, and only a fold at the accounting reaches them; one in `trace_of` would correct new runs and leave every measurement already taken unusable, which is the opposite of what the requirement keeps traces for.
The identifier would be exact rather than inferred, and it is in no trace on disk and in nothing the runner records, so it buys nothing for what exists while costing a change to the trace format — and the trace still keeps its duplicates, so it can be written later on top of this.

### How it works

The records are read in the order the client printed them.
A record equal to the one before it in input, cache-write, cache-read and output tokens is a further block of the same response and is dropped; what survives is the requests the run made.
The floor, the end, what the run added, what it burned and the turns it reports are all read off that folded list, so that the burn is the turns times the context by construction.

Equality against the immediate predecessor only: a run whose context did not grow between two requests still made two, and nothing outside that neighbourhood is compared.
It stops working where two genuine requests report identical counts in all four numbers, which needs a context that did not grow between them — a run that read anything does not have one.

### Consequences

The turns a run reports are the requests it made rather than the client's own count of loop steps; the two differ by more than a little, 33 against 23 on one run measured here, and the client's count stays in the JSON row as `client_turns`.

Every token figure any earlier run printed is high by that run's own factor, and so is anything computed from them.
A run is re-accounted from its saved trace and needs no second measurement.
