# ADR-0117 — The landing page carries twelve sections, and the fifth is what the framework costs in tokens

- **Status:** accepted
- **Date:** 2026-11-20
- **Related requirements:** FR-DOC-010, FR-DOC-065, FR-DOC-140

## Context and problem statement

ADR-0027 cut the page into eleven sections and said that a section added in passing is a change to that record made without opening it.
This is that record opened.

The page already claims a saving: the first entry of *What you get back* says that the work becomes proportional to the neighbourhood of a change rather than to the size of the project, and that this is where the tokens of every fix, every review and every "why is this here" go.
Until now it carried that claim with no number behind it, on a page read by somebody deciding whether to spend an afternoon.

On 2026-11-20 the number was taken.
Nine tasks a maintainer gives an agent, each put to a fresh instance three times under the procedures of the release, and the same nine against the same code in a clone with the specification, the layers, the procedures and the framework's own documents removed and the prompts rewritten to ask the same question without naming a procedure: twenty-seven runs a side, read off the client's own usage records.
The framework's documents cost about ten thousand four hundred tokens of context on every request, the run they guide adds twenty-two thousand fewer, and the same work costs 29% more in weighted tokens without them.

## Considered options

1. **A twelfth section, *What it costs in tokens*, between *What you get back* and *Why the thing exists, not only what it does*.**
2. **The numbers in the opening**, which `FR-DOC-030` already obliges to say what the framework costs.
3. **The numbers nowhere on the page** — a row in the verification document and the hypotheses in the register, where claims about cost already live.

## Decision outcome

Option 1.

**The place is where the question arises.** ADR-0027's order is the reader's path, each section answering what the one before it raised, and a reader who has just read what they get back asks what it costs; the section goes there and nowhere else in the path.

**Option 2 confuses two costs and buys a worse opening.** What the opening says about cost is the constraints a project takes on — the Python version, the standard library alone, plain markdown, no service — and a table of token figures among them reads as the same kind of claim while being the opposite kind: measured, dated and perishable.
It would also push the picture and the example down the page, which is the one bend ADR-0027 made toward the adopter.

**Option 3 keeps the record honest and loses the reader.** The verification document and the register are where a measurement is kept and judged; they are not read by anybody deciding whether to adopt, and a number kept only where it is judged is a number nobody weighs.
The section does not replace either: what the series says about the hypothesis in the register that bounds a procedure's cost is the register's own act, taken separately.

**What ADR-0027 got right stands, and is not restated here**: the order is the reader's rather than the repository's, the sections are named by heading because that is what a test holds and a reader scans, and each one carries a requirement saying what it owes.
This record replaces it only in the count, the twelfth section and its place.

**The section rests on no hypothesis anybody wrote down, and that is recorded rather than filled in.** ADR-0027 asks for a section to be added by a bet on a hypothesis about readers, and the register holds none — nothing in it claims what a reader of this page does when shown a number.
A hypothesis written for the occasion would commit an owner nobody asked and would make the page's own cut look measured when it is not.

## Consequences

`FR-DOC-010` names twelve sections, `FR-DOC-065` says what the new one owes its reader, and the heading list the gate holds the page to moves with the decision rather than against it.

The figures go stale by construction.
They are one release's, on one repository, through one client, and a release that changes the procedures changes them; the day in the section is what tells a reader whether they are current, and the instrument that produced them ships in this repository so that anybody can retake them on their own account.

The section states what the measurement does not establish, which is unusual for a landing page and is the point: the outcome was scored on one side only, because the scenario checks are written against the procedures.
A page that claims a saving and hides the hole in the claim is worth less than one that claims nothing.
