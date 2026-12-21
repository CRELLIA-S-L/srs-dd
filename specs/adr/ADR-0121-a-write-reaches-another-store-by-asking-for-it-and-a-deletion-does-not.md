# ADR-0121 — A write reaches another store by asking for it, and a deletion does not

- **Status:** accepted
- **Date:** 2026-11-23
- **Related requirements:** FR-ARCH-1025, FR-ARCH-1015, FR-ARCH-1035, FR-SPEC-240, FR-SPEC-250

## Context and problem statement

A record of the architecture layer was the last the engine could not write: its field and its prose were reached by opening `arch/00-elements.md`.
What the two writes needed was already built — `set` writes a field into the place a format keeps it, `rewrite` replaces a part of a record's prose, and both find the record by its identifier through one object that answers which kind it is and where it stands.

That object is shared. Five operations ask it: the two that write, the two that move a record between files, and the one that records a measurement.
So teaching it the layer's records would have taught all five at once, and two of them are written about the specification's records alone: `FR-SPEC-240` deletes a record whole and `FR-SPEC-250` gives it another number, each on the condition that the record's own format keeps it in a file among other records — which an element record does.
Nothing obliges either of them to reach a part, and neither was written about one.

## Considered options

1. **Widen the address where the caller asks for it**, and leave every other caller on the specification alone.
2. **Widen it for everybody and guard the two deletions**, each refusing a record of a layer by its kind.
3. **Give the layer an address of its own**, and have each of the two writes try the specification first and then the layer.

## Decision outcome

Option 1.

**The widening is a question the operation answers about itself.** A write of a field is obliged for every record whose format declares fields, and a deletion is obliged for the records of one store; asking the address for the wider reading is how an operation says which of the two it is. Option 2 reaches the same behaviour and arrives at it backwards: the operation is given a power it was never written for, and a guard somewhere else takes it away. A guard is read by whoever happens to open that file, and the power is read by everybody.

**The layer is asked for rather than imported.** The module that reads it ships only where a project keeps the layer, and these operations ship everywhere, so the address asks the engine's own seam for it and is told nothing is there — which is how the gate reaches a layer's checker (ADR-0094), and the one sentence option 3 would also have had to carry, twice.

**Option 3 was the near miss.** It keeps the deletions out of reach by construction, which is this decision's whole aim, and it pays for it with the lookup written twice: two operations would each try the specification and then the layer, and the next write of a record would copy whichever it read first. That is the drift `ADR-0106` was written against, and it was the reason the address became one object in the first place.

## Consequences

**A later operation that should reach a layer's records says so in one word**, and one that should not says nothing and cannot.

**What a record of the layer declares is the layer's.** The keys of each kind, which of them hold a list, the statuses it takes and the two parts of its prose are declared where that layer's checker reads them, and the write builds its own reading of a kind from those — so a key added to the format is added once.

**No field of a layer's record is held to the specification's identifier grammar.** A part leans on a part and a form sits inside one, so those names are the layer's to resolve and its checker reports them; the declaration of a kind gained one entry naming the fields whose value is an identifier of the specification, and a layer's kinds name none.

**The deletion reached the layer in the one word this decision left for it**, and it waited for the requirement that obliges it: `FR-ARCH-1035` was written first and `drop` asks for the wider reading now. What the word bought is visible in what came with it — the history is read over the store the record came out of rather than over the specification, because an identifier of the layer standing in a decision of the specification is not that record; a guard taking the power back would have had nowhere to put that.

**`renumber` still answers `no record` for a record of the layer**, which is what it said before and what no requirement asks it to change: `FR-SPEC-250` numbers a record by its type and area, and the layer numbers by kind. That is an open gap rather than a decision, and it would need a requirement first.
