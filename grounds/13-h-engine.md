# Hypotheses — the engine

What the work of looking a specification up is expected to cost in calls, once the calls are counted rather than assumed.

### H-050 — The lookups a run makes are largely redundant

```yaml
status: assumed
class: II
population: runs of a fresh agent instance through the scenarios shipped in tests/eval/scenarios of this repository, under the tooling as shipped at the release being measured
refuted_if: proportion < 0.10 at n >= 12
expires: 2027-04-30
owner: @crellia_admin
impact: the share of every session that specification lookup consumes in the projects the framework is installed in — the half of "fewer tokens, more control" that a budget on the procedures' own words does not reach
```

At least a third of the specification lookups a run makes are redundant — answerable without loss by one call in place of several, or by a call the same run has already made.

**Rationale.** The five weeks from 2026-09-21 give the magnitude: of 3 137 lookup calls that sat in chains of three or more, 901 — 29% — collapse if each kind of lookup is taken once per chain; 34.6% of one week's 13 536 calls sat in runs of two or more identical consecutive calls; and 271 calls over the period asked for one more identifier while another was already on the line.
Those readings come from one maintainer's own sessions, which is why the population here is the shipped scenarios instead: a number anybody can obtain on their own account, with no trace of anyone's machine in the repository.
A third rather than a half, because 29% is what was measured and a magnitude above the measurement is a claim nobody made.
The threshold sits below it so that a result between the two says the claim survived and its size was wrong, and twelve runs is three per scenario, as H-040 has it.
Class II rather than I: the number does not arrive on its own — somebody runs the scenarios twice over, once under the tooling as it stands and once under the engine, and the share is read off the two traces.
No frame refuses the claim: this register holds no frames, so the step is walked and finds nothing to walk against.
