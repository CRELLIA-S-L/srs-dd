# ADR-0059 — TDD and BDD are not adopted, and one observation is taken from TDD

- **Status:** accepted
- **Date:** 2026-10-18
- **Related requirements:** FR-SKILL-870

## Context and problem statement

The maintainer asked whether the framework should add TDD or BDD.
Both are specification-adjacent disciplines a reader may reasonably expect of a method that puts the
requirement before the code, and the framework says nothing about either, so the question returns every time
somebody new reads the method.
`ADR-0045` answered a narrow part of it already — the fix phase of a published architecture skill, TDD cycles
included, was refused as the business of whatever loop is building — but it answered it about those skills
rather than about the disciplines, and nothing records what was weighed.

## Considered options

1. **Adopt BDD**: scenarios as a shipped artefact, in the Gherkin form or another, authored per requirement
   and executed by a runner.
2. **Adopt the TDD cycle**: the build procedure holds each pass to red-green-refactor, with the test written
   before the code and a run per edit.
3. **Adopt neither, and say so** in a decision record, leaving the method as it stands.
4. **Adopt neither discipline, and take the one obligation from TDD that the framework does not already
   have** — chosen.

## Decision outcome

Neither discipline is adopted. One obligation is taken from TDD and written as `FR-SKILL-870`: a test a pass
added is recorded against the change it was observed to fail on, before the pass closes.

**BDD was refused because the framework already has its ground.** The `How to phrase` patterns of
`srs-dd/standard.md` are the trigger, state and condition forms Gherkin spells as Given/When/Then, and a
statement in those forms is what the `tests` field already answers for.
What BDD would add beyond them is a second description of the behaviour, held in agreement with the
statements by hand and with nothing to say which side is right where they differ — the ground `ADR-0023`
refused an external architecture model on, unchanged here.
Its runners are also language-bound, and a project under this framework may be documents.

**The TDD cycle was refused on the ground `ADR-0045` already gave**: an order of writing, a compilation gate
per edit and a checkpoint per fix are how a change is carried out, and that belongs to whatever loop is
building rather than to the framework. `SRS-DD-ART-050` asks the test in the same set of edits and the gate
asks the rest; an order is not verifiable by any of them.

**What was taken is the red step, as evidence rather than as a step.** `FR-SKILL-160` already makes a
reddening change the condition for counting a test as proof, and it binds the audit alone — which runs
nothing, so it names the change rather than seeing it. The build runs; it is the one moment where the
observation is free and the reconstruction is not yet necessary. That asymmetry is the whole finding, and the
requirement closes it.

### Consequences

The build procedure gained the obligation and three literal tokens in its list, and stands at 1 096 words of
its 1 850.
A pass whose runs were not authorised cannot meet the requirement, and stops at the step it could not carry
out rather than falling back to the weaker standard — the fallback was considered and rejected in the
requirement's own rationale.
The agent guides are unchanged: no requirement asks them to carry a procedure's steps, and the region here
stands at 2 490 words of 2 500, so a line would have displaced one.

What is not settled: whether an observed red catches tests that a named reddening change does not. The claim
is measurable, the population would be the passes of real builds, and no hypothesis in `grounds/` carries it;
writing one commits whoever answers for the measurement, so it is left as an observation.
