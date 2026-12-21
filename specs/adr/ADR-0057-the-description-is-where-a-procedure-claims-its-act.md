# ADR-0057 — The description is where a procedure claims its act

- **Status:** accepted
- **Date:** 2026-10-16
- **Related requirements:** FR-SKILL-730, FR-SKILL-740, FR-SKILL-750, FR-SKILL-760, FR-SKILL-770, FR-SKILL-780, FR-SKILL-790, FR-INIT-400, FR-SKILL-800

## Context and problem statement

`ADR-0056` put the preference into the guide and ended with a sentence it believed: "this layer's only instrument is the text an agent reads in every session".
The sentence is right and the instrument was named too narrowly.
An agent's client chooses a procedure by its description, and a description is read in every session too — it is the one text that is read *before* the choice rather than after it.

Rule 12 was in force in both guides from 2026-10-14. What happened next was measured twice.

Over the session logs of two projects, read on 2026-10-15: the three procedures were invoked twice between them, both times after the maintainer asked why they had not been, and `srs-commit` never.
In the one session that ran after the upgrade that brought them, an instance authored five requirements through the project's procedures, was told to build the first, read the file it was about to edit and invoked nothing; asked why, it answered that it had not named the build procedure.

Then by asking fresh instances in this repository, three runs per act, on 2026-10-16, with every procedure of the project and the maintainer's general ones all in reach and the prompt naming none:

| act | what the instance invoked |
|---|---|
| build two requirements the specification carries | `srs` three times of three |
| go over a finished change before a commit | nothing, three times of three |
| write the message for what is in the tree | `srs-commit` three times of three |

Two things in that table were not what the first measurement predicted.
The competitor for the build act is not a general procedure of the maintainer's machine but `srs`, the project's own single-pass procedure, whose description says to invoke it always before a code change and said nothing of the procedure for work that takes more than one pass.
And none of the nine runs invoked `build-loop`, `review-loop` or `commit-prep`, although a fresh instance here lists all three: the substitution those 135 invocations recorded belongs to long sessions, where the act arrives in the middle of work, not to a prompt that puts the act by itself.

## Considered options

1. Nothing beyond rule 12 — the guide prescribes, and an agent that reads it will comply.
2. The description claims the act: the moment first, the precedence stated, and a procedure whose act is
   part of another's naming that other.
3. A refusal in the client's configuration — a hook that reads the session and stops an edit until the
   procedure for the act has been invoked.
4. Narrowing the maintainer's own general procedures, on their machine, to stand aside in a project of ours.
5. Leaving the commit procedure's words alone, since the measurement says they already win.

## Decision outcome

Option 2, with option 5 refused.

Option 1 is what was in force while both measurements were taken.
Option 3 is refused for `ADR-0056`'s reasons, which have not moved — a refusal argues with an instruction the maintainer gave, and the names it would have to refuse exist on one machine — and the maintainer refused it again on 2026-10-16 when it was put as a choice of scope.
Option 4 is outside this repository, reaches no project the installer touches, and would make the framework depend on how one machine is configured.

Option 5 is the one that cost something to refuse.
`srs-commit`'s description won three of three, and rewriting it risks the only number in the table that was already where it should be.
It was rewritten anyway, because `FR-SKILL-730` and `FR-SKILL-740` are about a kind and not about three files: a procedure that keeps its old form because it happens to be winning is a rule with an exception nobody can state, and the next description written for a new act would have two patterns to copy.
What makes the risk bearable is that it is now visible — the scenario of `FR-SKILL-770` is run before and after, and a regression on that act shows up as a number rather than as a session nobody measured.

### How it works

Four texts, each the one a different reader meets first.

The **description** of each of the three opens with the moment the act begins, states that it comes ahead of any general procedure of the same kind, and keeps the summary of what the procedure does after both.
A **narrower procedure names the wider one** whose act contains it: `srs` names `srs-build`, which it is one pass of, and `srs-check` names `srs-review`, whose passes include it. Two pairs today; the rule is about the kind, and the suite holds what has been found.
The **guide's rule 12** gained the moment — the first step of the work, the report that calls work done, the message of a commit — and **rule 13** says that a step the procedure asks for and nobody carried out stops it, which is the failure the maintainer reported from a session where the omission was named and the act done in the same message.
The **per-agent entry file** names the procedure for each act a session performs by reflex, in the imperative the `srs` line already used; it is the project's file after the install, so the shipped one reaches a new project and the installer's report reaches the rest.

What holds each: literal phrases of the descriptions in `tests/skill-instructions/`, of the rules in `tests/guide-parity/AGENTS.txt` and of the per-agent lines in `tests/guide-parity/CLAUDE.txt`, and for the report a staged target whose own file lost a line.

The moment is the start of the work and not the point at which the work is known to be long.
A trigger that asks whether a change will take more than one pass asks for a prediction an instance does not make — it believes one pass will do until the second begins — and that trigger is exactly what `srs-build` carried while it was never invoked.

### Consequences

The guide's budget rose from 2 340 to 2 440 for ninety-five words, raised rather than paid for by cutting an instruction (`INV-SKILL-020`).

A description is now a place where a rule can be broken, and nothing in the repository reads one as prose.
The suites hold the phrases, and whether the moment named is the right moment stays a reading.

The framework now says in four places that its procedure comes first, and refuses nothing, which is `ADR-0056`'s position unchanged: an instance that reads none of the four is not stopped.
What changed is that the choice is addressed where the client makes it, and that the number which says whether any of this worked is taken the same way before and after.

Taken that way on 2026-10-16, three runs per act, before and after: three of nine became nine of nine, and every run after invoked the project's procedure for its act as its first move.
Nine runs cannot tell which of the four texts did it — all four were rewritten between the two measurements, and three of them are read by a fresh instance in this repository whether or not it invokes anything. What the pair establishes is the direction and the size of the step; attributing it would need the texts changed one at a time, which is a measurement nobody has asked for yet.
