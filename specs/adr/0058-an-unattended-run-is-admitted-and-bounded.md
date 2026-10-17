# ADR-0058 — An unattended run is admitted, and what it may not decide is enumerated

- **Status:** accepted
- **Date:** 2026-10-17
- **Related requirements:** FR-SKILL-820, FR-SKILL-830, FR-SKILL-840, FR-SKILL-850, FR-SKILL-860

## Context and problem statement

The maintainer asked for a mode this framework had no procedure for: build everything that can be built
without them, decide what has to be decided and check yourself, and where a decision is genuinely theirs,
switch to another item rather than stop — until nothing takeable is left.

Three articles of the method stand against the obvious reading of that instruction.
`SRS-DD-ART-010` leaves the decisions to the maintainer; `SRS-DD-ART-020` makes a status the record of their
approval; `SRS-DD-ART-030` reserves every build, test and run for their explicit confirmation, each time.
An unattended run has nobody to confirm anything and nobody to decide, so either the articles are read as
forbidding the mode, or the mode is run with the articles quietly suspended.
Neither is what the maintainer asked for: the first refuses an instruction they are entitled to give, and
the second produces a night of work nobody can audit or reverse.

## Considered options

1. **Refuse the mode**, on the ground that the articles reserve too much. Rejected: the articles reserve the
   decisions, not the work, and the maintainer may authorise a run as they may authorise anything else.
2. **Run it with the articles suspended for the duration.** Rejected: a suspension nobody wrote down is
   indistinguishable afterwards from an instance that ignored them, and the authorisation would be read by
   the party it benefits.
3. **One standing authorisation, stated in the maintainer's words, with the decisions still theirs**
   — chosen.
4. **Ask per item, in a queue the maintainer answers when they return.** Rejected as the mode: it is the
   ordinary way of working, and it is what the instruction asked not to do. Kept as the fallback for an item
   that blocks.
5. **Let the run decide everything and report at the end.** Rejected: the irreversible acts — a withdrawal,
   a release version, a tag, a push, anything outward-facing — are exactly the ones a report cannot undo.

## Decision outcome

A procedure, `srs-drive`, that works the backlog while the maintainer is away, on a standing authorisation it
states in their own words, and that treats a decision the method reserves as a block rather than as a
judgement call.

### How it works

`FR-SKILL-820` has the procedure quote the authorisation and name what those words do not cover, which is
what gives `SRS-DD-ART-030` its one confirmation for the whole run; what is not covered is not run.
`FR-SKILL-830` enumerates what stays the maintainer's — approving a requirement, withdrawing or superseding
one, the version of a release or a baseline, and any irreversible or outward-facing act — rather than leaving
it to judgement, because a rule that says "nothing important" is applied by whoever wants to continue.
`FR-SKILL-840` has every decision taken alone recorded with the alternative it beat, in `specs/adr/` where it
has consequences and in the report where it has none: the maintainer reads the run once, and what they must
be able to do in that read is reverse a decision.
`FR-SKILL-850` has a blocked item put down with its loop closed — `partial` where it is half built — and the
block written into `specs/91-open-issues.md`, before the next item is taken, with one item open at a time.

The queue comes from the project's own backlog, which the tools already compute: approved and unbuilt
requirements, a part still designed and not built, a ground refuted or expired under a requirement, and the
questions in `specs/91-open-issues.md`.
An item no requirement describes starts at `srs-new`, whose dialog has one voice in this mode, and the report
says so.

### The commit

The maintainer settled this one after the first four requirements were written: the run commits what it
finished unless they said otherwise. `FR-SKILL-860` is that, and three readings were available.

**Stop at the prepared message**, as `FR-SKILL-630` has the commit procedure itself do. Rejected for this
mode: the run would finish its items into one working tree holding all of them at once, with no history to
say which edit belonged to which item and nothing to revert but the whole night's work — the state the rule
against two open items exists to prevent, reached from the other end.
**Commit only where the authorisation names the commit.** Rejected: it makes the common instruction — carry
on without me — mean less than it says, and the maintainer who did not think to mention the step every
change ends at comes back to the pile described above.
**Commit unless the authorisation withheld it** — chosen. The withholding is one sentence, and the party
who has to write that sentence is the one who knows they want the work left uncommitted.

`FR-SKILL-630` does not change: the commit procedure still prepares and stops, and what commits is its
caller — a maintainer at their client, or, here, a run holding their word for it. A push and a tag stay
outside, named in what the authorisation does not cover (`FR-SKILL-820`), because a commit on a branch is
reversible by whoever reads the run afterwards and a push is not.

### Consequences

The mode is admitted without touching an article: every one of them still holds, and the procedure is where
the standing authorisation and its edge are written down.
A run of this kind is auditable exactly to the extent that its decisions were recorded, which is why the
report puts the decisions and the blocks first.

The act is claimed as contested, so `FR-SKILL-770` now owes it a scenario that names no procedure, and the
set has four contested acts rather than three; the alternative was to leave the claim of precedence out of
the description and the set at three, which would have made the claim unmeasurable.
The guide's region gained a line for the procedure and this repository's guide now stands at 2 480 words of
the 2 500 a guide is allowed, raised with its reason rather than paid for by cutting an instruction
(`INV-SKILL-020`).

What is not settled here: whether a run of this kind produces work the maintainer keeps. That is measurable
and nobody has measured it, and the hypothesis belongs to whoever answers for the measurement.
