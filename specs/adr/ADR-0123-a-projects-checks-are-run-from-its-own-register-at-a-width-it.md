# ADR-0123 — A project's checks are run from its own register, at a width it declares, each in a place it is handed

- **Status:** accepted
- **Date:** 2026-11-27
- **Related requirements:** FR-CI-240, IF-CI-030

## Context

The whole set of this repository's checks measured 7 min 01 s of wall clock at 94% of one core on a fourteen-core machine; the longest single check is 57 s, so the cost is the serialisation and not any check in it. Four things had to be chosen before the operation could be written, and each had a neighbour worth naming.

## Options

**What is run.** The files the declared test roots hold, or the files the verification document names. The two agree in this repository — 59 rows against 59 files — and they will not agree in a project whose test roots also hold fixtures, helpers and data.

**How many at a time.** A flag on the call, a count the project declares, or as many as the machine can run at once. A flag would make the statement read "as many as the caller asked", which is not what a project declares once and lives with. Between the other two the first decision was a declared count defaulting to one, so that concurrency was opted into and a stranger's colliding checks were never run beside each other on the strength of an upgrade. It was taken back on two grounds: no machine in service has fewer than four processors, so a default of one is slow everywhere rather than safe anywhere in particular, and a run whose share of a processor is smaller than the machine it stands on is a container, where the number is given in the launch parameters. A count the project declares survives as a value rather than as the default.

**Where a check works.** Each check finds its own place, or each is handed one. A check that derives a place from its process or the clock leaves a name nobody can clean up and nobody can find after a failure.

**What the answer carries.** Every check named as it runs, or only the ones that failed.

## Outcome

The verification document is the register, because it is the one list of its own checks every project keeps and a row of it is already written by an operation. The width is a declared setting, `checks_at_once`, written as a count or as `auto` for as many as the machine can run at once, which is what a project declaring nothing is read as declaring; `1` is how a project whose checks cannot run beside each other asks for one at a time. The place is handed down, made fresh under one root per run and named in the environment, which is what the interface fixes. The answer names the failures alone, with the code each ended on and the end of what it said, and the width it ran at.

The word is resolved where the configuration is read rather than by whoever asks for the number, so that nothing downstream has to know a word was written and what the project wrote is still what prints back. Three readings, narrowest first — the processors this process may use, which the interpreter reports from Python 3.13 on; the affinity mask, where the operating system keeps one; the processors the machine holds — and one where a machine answers none of them, because a width is not worth a traceback.

The rule that finds a row of that table moved into the operations' shared base, so the operation that writes a row and the operation that runs what the rows name read the table through one piece of code rather than two spellings of the same rule.

## Consequences

**What the width buys, measured on 2026-11-27 over the 60 checks this repository then registered.** The set takes 2 min 13 s of wall clock run 8 at a time against 7 min 03 s one after another — 477% of a core against 94% on a fourteen-core machine, and 636 s of processor time against 402 s — so the gain is 3.2x and not the 7x the core count suggests. At 12 at a time the set takes 2 min 07 s, so the width plateaus near 8 and the word costs nothing above it: at `auto`, which that machine reads as 14, the same set took 2 min 11.66 s against 7 min 06 s, at 482% of a core and 634 s of processor time. Measured again on the day the work was reviewed, with every lab and bytecode cache thrown away first, it took 2 min 19.56 s at `auto` against 7 min 25.28 s — 465% of a core, and 649 s of processor time against 418 s — for the same 3.2x. That third run was taken because the two before it named the serial run differently, 7 min 03 s and 7 min 06 s, and neither figure could be traced to the run that produced it.

A project that registers no check is told so rather than passing on an empty set, and a row naming a file that is not there refuses the whole call with nothing run.

A project whose checks write where each other write meets that on its first call of this operation rather than when it opts in. That is the price of the default, and two things pay it down: the answer says the width it ran at, so a failure that is really a collision can be read as one, and `1` restores the behaviour the first decision made the default. The 40 checks of this repository were all of that kind until the place was handed down, so the case is the ordinary one rather than the imagined one.

None of the three readings sees a container's share of a processor — a quota of half a processor is reported as the whole host it runs on — so a run under one declares the number instead of leaving the word.

The root of the places is removed where every check passed and kept where one failed, with the answer saying where it is: what a check left is of interest only when it failed, and a failing check's working tree is what somebody then reads. No requirement obliges that, and no check holds it.

The pipeline stays one step per check. A single step calling this operation would be faster on paper and would cost the thing those steps exist for — a failure that carries the name of the check that failed.

The local gate's three per-check guards — the index compared around each check, the bytecode left under the tooling, and the last line having to begin with the check's own name — stay in this repository's own runner for now. They are not yet the operation's, because two of the three are conventions of this framework and shipping them would hold a stranger's checks to rules nobody agreed to; which of them belongs in the operation is the question the adoption of this operation by the local gate has to answer.
