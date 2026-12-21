# ADR-0073 — The creation date is a required field, written by whoever writes the requirement

- **Status:** accepted
- **Date:** 2026-10-27
- **Related requirements:** INV-SPEC-170, FR-SKILL-960, FR-SPEC-020, IF-SPEC-010

## Context and problem statement

`created` has been an optional key since the format was written, with one obligation attached to it anywhere: `FR-SPEC-020`, the command that dates a whole specification from its own history.
The authoring procedure never mentioned the field, so nothing wrote it at the moment a requirement was written, and nothing called the command either — it is run by a person, on purpose, and AGENTS.md says never by a gate.

The result was measured on 2026-10-27: nineteen of this project's own 498 requirements carried no date, the whole of one area among them, and the register's quarterly table set sixteen of those aside as falling in no period.
A recovery cannot close this, because the only date in the history is the one the commit landed on: a requirement written on a Saturday and merged a week later is dated the Monday, and no later reader can tell.

## Considered options

1. Leave the field optional and oblige only the authoring procedure to write it.
2. Make it required, and let the recovery command be the migration for every specification written before the rule.
3. Make it required only for requirements written after this release — the checker would have to tell those apart, and the thing that would tell it is the date.
4. Report a missing date as a rule a project prices in its configuration, rather than as a missing required key.
5. Add the dates of approval and of withdrawal in the same change, so the lifecycle is dated and not only its beginning.

## Decision outcome

Option 2, with the field written by the author and the command kept for what it was written for.

Option 1 is the state this decision is replacing: it leaves a specification able to carry undated requirements for as long as nobody looks, which is what happened here.
Option 3 cannot be expressed — the question it asks is answered by the field it is excusing.
Option 4 buys a quiet migration with a rule that can be turned off, and a field whose absence is excusable is the optional field again under another name.
Option 5 was put to the maintainer and declined for now: the beginning of the lifecycle is dated, and the other two dates wait until something needs them.

### Consequences

Easier: every requirement has a date, so anything counted by period — the register's quarterly table of what arrived unclaimed, and whatever is written next that reads a date — counts all of them rather than all but a handful.

Harder, and this is the debt: promoting an optional key to a required one is not a compatible change to the format, and CONTRIBUTING lists only renaming and withdrawing a key as incompatible.
A project that upgrades gets an error on every requirement that carries no date, and the way out is one command — `python3 srs-dd/tools/srs_dates.py` — which needs the project's own history and nothing else.
That instruction belongs in the release's upgrade notes, where the installer prints it; this commit does not write them, because the changelog's section for a release is drafted when the release is cut.

The installer's placeholder requirement is dated with the day of the install, because `FR-INIT-020` promises a fresh install the checker accepts and an undated placeholder would now be refused on the first run.
