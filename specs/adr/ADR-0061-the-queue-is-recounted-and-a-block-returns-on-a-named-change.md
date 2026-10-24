# ADR-0061 — The unattended queue is recounted after every item, and a put-down item returns only on a named change

- **Status:** accepted
- **Date:** 2026-10-18
- **Related requirements:** FR-SKILL-890, FR-SKILL-900

## Context and problem statement

The maintainer ran `srs-drive` and it stopped after a few items saying nothing was left to take; started again on
the same repository, it found work. `ADR-0058` admitted the mode with a queue computed from the project's
backlog before the first item, and nothing in the procedure or in `FR-SKILL-820`…`FR-SKILL-860` asked for that
count to be taken again. The run changes what the count is a count of — it builds dependencies other items
wait on, it writes blocks where the project keeps its open questions, and it authors requirements — so the
written list runs out before the work does.

## Considered options

1. **Recount before the run concludes that nothing is left.** Rejected as the whole fix: an item parked for an
   unbuilt dependency stays unavailable for the rest of a run that counts only at the end, and the parked item
   is the common case.
2. **Recount after every item, finished or put down** — chosen.
3. **Recount and let the run judge each block again.** Rejected: see below.
4. **Recount and take a put-down item up only where the change that makes it takeable can be named** — chosen
   alongside option 2.

## Decision outcome

`FR-SKILL-890` recounts after every item. `FR-SKILL-900` says what the recount may do with an item already put
down: look for what changed, not judge the block again.

The two readings of a revisited block are not equally safe. A block exists because the decision in the way is
of a kind `FR-SKILL-830` reserves, and a kind does not change by being read a second time; a run free to judge
it again is a run that re-opens reserved decisions until one reading lets it continue, which is what the
bounded list in `ADR-0058` was written to prevent. Naming the change keeps the second reading honest and
cheap: a dependency now built, a decision now recorded, a question the project has since answered.

One thing the second reading may reconsider, and it is not the decision: whether the item was blocked at all.
A decision of a kind nothing reserves was the run's to take when it put the item down, and taking it now is an
ordinary decision recorded with the alternative it beat. A block put down out of caution is the one kind a
second reading resolves.

The review procedure was weighed for this and not used. What transfers from it is its rule — a second look
reaches what the first did not only by coming at it another way — and not the procedure, which judges a
finished change; a block is a question rather than a change.

### Consequences

A run costs four read-only commands per item more than it did, and they are the same four the first count used.
The stop condition is now the recount adding nothing rather than the written list running out, and the report
says which of the four stop conditions ended the run, because a list that ran out and work that ran out read
the same in a report and are not the same thing.
A run can still end with items it never took: a block nobody can name a change for stays down, and the budget
and the twice-met block stop the run whatever the recount says.
