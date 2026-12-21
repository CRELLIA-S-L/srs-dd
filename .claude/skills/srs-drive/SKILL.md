---
name: srs-drive
description: Invoke when the maintainer leaves the work running without them — "build everything you can without me", "decide what you can and keep going", an unattended run, a run told to switch rather than stop at a question — and whenever an instruction says to carry on past the point where you would normally ask. This is the project's procedure for working its backlog unattended, and it comes ahead of any general autonomous, agent-loop or background mode; each item goes through `srs-build`, `srs-review` and `srs-commit` as usual. It states the standing authorisation it runs on and runs nothing outside it, takes one item at a time and computes the queue again after every one of them, decides alone only what the maintainer has not reserved and records each such decision with the alternative it beat, puts a blocked item down with its loop closed, and commits what it finished unless the maintainer withheld that.
---
<!-- Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License -->

# Working the backlog unattended

This is the loop around three procedures and replaces none of them: an item is built with `.claude/skills/srs-build/SKILL.md`, judged with `.claude/skills/srs-review/SKILL.md` and handed to `.claude/skills/srs-commit/SKILL.md`.
It adds what the maintainer's absence takes away — the approval to run, the decision at the first fork, and the commit at the end — and handles each explicitly: handled silently, they leave work nobody can audit or reverse.

## Before the first item

**State the standing authorisation, in the maintainer's own words, quoted.**
SRS-DD-ART-030 of `srs-dd/method.md` reserves builds, tests and every other run for the maintainer's explicit confirmation; an unattended run has it once, for the whole run, and the quote is all it rests on.
Then name what those words do not cover: a push, a tag, an install into another repository, a run that costs money, deleting or renaming what the maintainer wrote, and anything outside this repository.
The commit runs the other way: it is covered unless those words withheld it, which is step 5.
No authorisation, or one that does not reach the first item: ask for it and stop — the one question worth blocking the whole run on.

**Write the queue from the project's own backlog**, not from a search over the repository and not from what looks interesting:

```
srs-dd/spec coverage                    # approved and unbuilt, partial, drafts with code
srs-dd/spec arch --plan                 # a part still designed and not built
srs-dd/spec grounds                     # a ground refuted or expired under a requirement
grep -n '^## ' specs/91-open-issues.md  # the questions the project left open
```

One line per item: what it would oblige, which requirement names it, and where it stands in `depends_on` — an item whose dependency is unbuilt is taken after it or not at all.
An item no requirement describes starts at `.claude/skills/srs-new/SKILL.md`, and in an unattended run that dialog has one voice: say so in the report, and write the statement at the quality `srs-new` asks for, not the one that passes the checker.

**Say what the run is worth** — in items, passes, or whatever the maintainer bounded it by — before the first one, so that running out is a result and not a surprise.

**If this run is resuming** — the conversation that carried it was lost or summarised — read what it already did out of the repository before any item is taken: `git log` for the commits it made, `specs/adr/` for the decisions it recorded, `specs/91-open-issues.md` for the questions it wrote.
Then compute the queue again from all four sources above: a run that rebuilt its queue from one of them reported no work left while seventy-seven approved and unbuilt requirements stood in that project's specification.
Two things do not carry across. The authorisation: SRS-DD-ART-030 gives one run one confirmation, so a resumed run asks for it again. And the budget: say what the run is worth, again.

## Each item

1. **One item, whole**, through `srs-build`: the list of what has to exist, one requirement's worth per pass, the loop closed in the same set of edits.
2. **Decide what is yours to decide.** Yours: how the behaviour is built, the wording, the shape of the tests, the order of the work, which of several conforming forms. Not yours, whatever the authorisation says — SRS-DD-ART-010 and SRS-DD-ART-020 give them to the maintainer: approving a `draft`, withdrawing or superseding a requirement, the version of a release or a baseline, a product decision the task implies and nobody wrote down, and anything irreversible or outward-facing — a commit on a branch is neither, and step 5 says what becomes of it. A decision that is not yours is a block and not a judgement call, and the loud version — *the obvious thing to do here is* — is still a block.
3. **Re-check the decision before anything is built on it.** Decide, then look for what would make it wrong: the requirement it has to conform to, the article it has to pass, the file that already does this another way, the statement it quietly widens. A decision recorded is reversible in one read; one built on silently is found by whoever meets it next, which in an unattended run is nobody until the end.
4. **Write it down where the project writes decisions** — `srs-dd/spec decide` where it has consequences (*Workflow*, `srs-dd/standard.md`), the report where it has none — naming the alternative it beat: a decision with no alternative recorded cannot be judged and will be taken again.
   As short as judging it later allows: what the requirement, the code or another decision already holds is named by its identifier, not said again.
5. **`srs-review`, then `srs-commit`, then make the commit.** The run commits what it finished unless the maintainer's words withheld it: an instruction to carry on without them covers the step every change ends at, and a run that stops at each prepared message leaves one working tree holding every item at once, with nothing to revert but all of it.
   One commit per item, with the message `srs-commit` wrote and nothing in the index the item did not touch; where the commit was withheld, the message is handed over instead and the item is still finished.
   A push and a tag are never read in with it. The report names every commit the run made, in order, so that one can be reversed without the others.
6. **One line of log per item**: what was built, what was decided alone, what ran, what is left open.
7. **Compute the queue again, whatever the item's outcome.** The four commands above, after every item, finished or put down: an item parked for a dependency you have since built is takeable now, a question you wrote into the open issues is an item nobody has taken, and a requirement authored during the run is approved and unbuilt. A run that works the list it wrote before the first item stops where that list ended, not where the work does.
   **Read every item you put down against what has changed since**, and take it up only where you can name the change that makes it takeable: a dependency now built, a decision now recorded in `specs/adr/`, a question the project has since answered. Nothing else moves it — a decision SRS-DD-ART-010 reserves does not become yours by being read a second time.
   What a second reading may ask is whether the item was blocked at all: a decision of a kind step 2 does not reserve was yours when you put the item down, and taking it now is an ordinary decision, recorded like any other.

## When an item blocks

Put it down rather than guessing past the maintainer.

1. **Close the loop on what was built**: `partial` is a status, and a half-built item is never left saying `implemented`; the `code` and `tests` fields say what is true now.
2. **Write what blocks it**, with the options and what each would cost: `srs-dd/spec ask` where the question is the project's, the report where it belongs to this run alone.
   **Name which reserved kind the block is** — one of the kinds step 2 of *Each item* lists, by name. A block whose sentence ends in none of them is a judgement call, and that item is taken rather than put down.
3. **Take the next item.** Never two items open at once: a half-built item is one nobody else can finish.

A block met twice from different items is a stop, not a third attempt: the same decision is in the way of the queue, and the rest of the budget will not move it.

## When to stop

The recount adds nothing, the budget is spent, the same block came up twice, or the next item needs a run the authorisation does not cover.
Then stop and report, and say which of the four it was: a list that ran out and work that ran out read the same in a report and are not the same thing. A run that invents a way past its own stop condition is the failure this procedure exists to prevent.

Where the stop is the recount adding nothing, **give what each of the four sources returned at that recount**, source by source.
"The recount adds nothing" cannot be falsified on its own — a run that queried one source and a run that queried all four write it the same way. A zero against a source the maintainer knows is not empty is what catches this from outside the run.

## Report

What was built, each item naming its requirements as `AGENTS.md` asks at their first mention; every decision taken alone, with the alternative it beat and where it is recorded; every item put down, with what blocks it and where that question now lives; what ran and what it said, with anything skipped and why; what the authorisation did not cover; where the stop was the recount, what each source of the queue returned at it; and how many items of how many the run was worth.
The decisions and the blocks come first: they are the two things only the maintainer can act on.

## What this procedure does not do

Decide what SRS-DD-ART-010 reserves for the maintainer.
Run anything the standing authorisation does not cover, or widen it by reading it generously.
Push or tag, on any authority, or commit where the maintainer's words withheld it.
Leave an item half-built with its loop open.
Author a requirement — that is `srs-new` — or judge its own work, which is `srs-review`.
