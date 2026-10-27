# ADR-0072 — A part partly built is a fifth status, read as built but for the symbols a form names

- **Status:** accepted
- **Date:** 2026-10-27
- **Related requirements:** FR-ARCH-315, FR-ARCH-935, FR-ARCH-330, FR-ARCH-960

## Context and problem statement

`ADR-0042` gave `proposed` its meaning and left a part two states: designed, owning nothing and exempt from the warning about a path nobody has, or built, owning its files with every obligation closed.
`srs-dd/arch.md` named the state between them in so many words — "a part whose files exist while its obligations are unbuilt is being built rather than built" — and gave it no status to be recorded in.

The engine made the gap concrete. `E-140` had every file written and twelve obligations, eleven of them realized; recorded as a design it produced twenty-three warnings about files carried by no element, one per file of a part whose code was finished, and `tests/arch-check.sh` was red for as long as that record stood.
Recorded as built it would have claimed an obligation nothing had met, which is the one cost this layer cannot carry.

## Considered options

1. Leave it: the part stays `proposed` until the last obligation closes, and the gate is red for that whole time.
2. Record it as `built` and accept that one obligation it claims is unbuilt.
3. A key beside `status` — a flag saying the files are there — so the vocabulary keeps four words.
4. A fifth status under a word of its own, `building`, so that `partial` means one thing in the repository.
5. A fifth status, `partial`, on an element and on a form alike.

## Decision outcome

Option 5.
Option 1 prices a true record at a red gate and teaches a reader to skim the one report this layer exists to produce.
Option 2 buys silence with a false record.
Option 3 makes two fields answer one question, which `ADR-0042` refused for the same reason: the first project to set them inconsistently would be right to ask which wins.
Option 4 is the one real alternative, and it was turned down because this specification already says `partial` for a requirement that is partly there; a second word for the same idea at the grain above is a second thing to learn, and the only place the two meet is `FR-ARCH-330`'s statement, which now says "realized" rather than naming the requirement statuses.
The form takes the status too: a part may be partly built and so may the form inside it, the grains are independent (`ADR-0053`), and a vocabulary that differed between them would have to say why.

### How it works

`partial` sits outside both sets the checker reads a status through — the cancelled and the designed — so every rule treats such a part as a built one: it owns the paths it carries, each of them has to exist, and it answers for the obligations it names.
That is `FR-ARCH-315`, and it is held in three places rather than one: the set of carriers a realized requirement is checked against, the live owners a path is resolved through, and the files whose code is read for dependencies.
Two rules read the status itself. `element-built` and `shape-built` now fire for a record that is `proposed` or `partial`, because both reach built through the same day — the one on which the last obligation closes or the last symbol lands — and `shape-built` names the status it found, since it no longer has only one to report.
The single reading in which `partial` is not `built` is one grain down: the comparison that holds a built form to every symbol it names is not made for a partly built one, because a name nothing declares yet is what partly built means (`FR-ARCH-935`).

### Consequences

Easier: a part whose code is finished and whose last obligation is open can be recorded as what it is, and the layer's gate stays usable during exactly the work it watches.
Harder: a fifth word in a vocabulary every project that keeps this layer reads, and one more status for the rules above to be read against.
Accepted knowingly: a checker of an earlier version treats a status it does not know as an error, so a project writing `partial` upgrades first; and `partial` now means two things one grain apart — a requirement partly implemented and a part partly built — which is paid for once, in the statement of `FR-ARCH-330`.
