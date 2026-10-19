# ADR-0062 — The unattended run keeps no state of its own; what it reads on resuming is the repository

- **Status:** accepted
- **Date:** 2026-10-19
- **Related requirements:** FR-SKILL-920, FR-SKILL-940, FR-SKILL-950, INV-SPEC-140

## Context and problem statement

`ADR-0061` had the queue recounted after every item, and the maintainer reported that the mode still stopped on
questions that read as excuses. Three unattended runs of the procedure in other projects were read on
2026-10-19. There is no limit of the client in them: no response ended for want of output tokens, no usage or
rate limit was reported, and no request failed. What there is is the end of the context window — four of the
five reports that announced a stop stand fourteen records before a boundary whose first line says the session
ran out of context, with no instruction from the maintainer between the report and the boundary — and one
stop with no such pressure at all, over a single number in a configuration file.

Everything the procedure asks a run to carry lived in the conversation: the queue, the budget, the log of
items, the items put down. A conversation is summarised when it runs out of room, and what the summary keeps is
chosen by the party writing it. The segment after one of those boundaries rebuilt the queue from one source of
the four and reported no work left while seventy-seven approved and unbuilt requirements stood in that
project's specification.

## Considered options

1. **A file of the run's own, at a path the procedure names, kept out of version control.** Rejected: it holds
   what four requirements already make durable, and it asks every project the framework is installed into for a
   line in its own ignore list.
2. **The project's open questions as the journal.** Rejected: `specs/91-open-issues.md` holds questions that
   outlive the run and are read by people; a queue rewritten after every item would churn a tracked, reviewed
   file with one night's bookkeeping.
3. **One shared directory for all the framework's local output, ignoring itself.** Rejected on two grounds the
   maintainer named: a name short enough to be convenient — `.srs` — is general enough to collide with
   something in a live project, and the clean end state moves `.srs-site/`, a default path released long ago.
   What survives from this option is the mechanism, which became `INV-SPEC-140`.
4. **No artifact of the run's own: the repository is the state** — chosen.

## Decision

A resumed run reads what it already did from the repository and recomputes the queue before it takes anything
(`FR-SKILL-920`). Each source was already obliged, and none of them is the conversation: the commits are the
items it finished (`FR-SKILL-860`), the decisions are in `specs/adr/` (`FR-SKILL-840`), what blocks an item and
the options are where the project keeps its open questions (`FR-SKILL-850`), and the queue is computed from the
project's backlog rather than stored at all (`FR-SKILL-910`).

The authorisation is deliberately not carried across. `SRS-DD-ART-030` gives one confirmation for one run, and
a run that resumes on an authorisation nobody repeated is worse than one that stops and asks for it; a state
file would have carried it through exactly the boundary at which asking again is right. The budget goes the
same way and costs nothing, because the procedure states what the run is worth before the first item and a
resumed run states it again.

Two obligations settled in the same discussion stand beside it: `FR-SKILL-940` makes a run that stops for want
of work report what each source of the queue returned at the last recount, which is what turns "the recount
adds nothing" into a sentence the maintainer can check, and `FR-SKILL-950` makes a put-down item name which
reserved kind of `FR-SKILL-830` its block belongs to, and an item whose block names none of them takeable.

## Consequences

The requirement that held option 1 is reworded rather than kept: `FR-SKILL-920` now states the resume, and the
second number that option needed was taken out of the file. Neither had been committed, and neither had ever
left this machine, so no dead identifier is left behind — the rule that a number stays dead holds for numbers
somebody else may have read.

`INV-SPEC-140` is written and `implemented`: the page tool has written a self-ignoring `.gitignore` into the
directory it chose since the page existed, nothing in the specification obliged it, and the measurement tool
now does the same, so `.srs-eval/` left this repository's own ignore list. The rule binds whatever writes local
output next, which is the tool that would otherwise ask for the second line.

What this does not settle is the limit under all of it: these statements oblige what the procedure says, and
whether a run obeys them is measurable only by running agents — `tools/srs_proc_eval.py` with a scenario that
writes, which does not exist and costs money each time it runs.

The three requirements of the unattended procedure are `deferred`: the behaviour is not built, and the
procedure still carries the escape `FR-SKILL-850` does not allow it — a block recorded "into the report where
it belongs to this run alone" — which is where a block stops being durable.
