# ADR-0122 — A record of the architecture layer keeps the number it was given

- **Status:** accepted
- **Date:** 2026-11-26
- **Related requirements:** FR-ARCH-1005, FR-SPEC-250

## Context and problem statement

`ADR-0121` left one operation out of the layer: `renumber` answers `no record` for a part, a move or a form, which it named an open gap wanting a requirement first.
Writing that requirement began, and the lookup it starts with asked what the operation would be for.

For the specification, `FR-SPEC-250`'s rationale names the three mistakes renumbering an unpublished record fixes: a requirement authored into the wrong area, a number taken in a sitting that wrote more records, and a record given the next free number when it belonged beside another.
The layer keeps no areas, and the kind of a record stands in its identifier, which renumbering does not change, so the first two cannot happen here and only the third survives.

What the layer holds answers the third.
Of its 46 records — 14 parts, 2 moves, 30 forms — every number is a multiple of ten: no number between tens has been written since the layer was opened.
Every reading orders records by the number rather than by the file, so where a record stands in its file is invisible to all of them: the map prints `E-080` after `E-070` while the file holds it after `E-120`.
What the numbers do carry is the run a group of forms occupies — `S-090` to `S-190` inside `E-010`, `S-010` to `S-080` inside `E-110`, `S-200` to `S-280` inside `E-140` — and that run has broken twice, each time a form was added to a group whose numbers were used up and took the next free number of the whole layer: `S-290` and `S-300`.

## Considered options

1. **Build neither**, and let a record of the layer keep the number it was given.
2. **Build the renumbering**: a requirement of the layer's own beside the three already written, the shared address widened for `renumber`, and the taken numbers counted by kind rather than by type and area.
3. **Build the neighbour instead**: `srs-dd/spec arch --add <KIND> --beside <ID>`, as `FR-SPEC-100` writes a requirement beside an existing one, so that a record is born in the place it belongs and nothing needs moving afterwards.

## Decision outcome

Option 1.

**What the two breaks cost is cosmetic.** The document of the layer groups the forms under the part they are inside, so a number out of its run is read only in the flat list of the map and in the file itself; no reading resolves a record by its neighbours, and no check is about the order.

**The room stays where it is.** A number costs nothing, and the gap the step of ten leaves is what either of the other two options would need on the day a break stops being cosmetic; nothing is taken out of the format by deciding not to use it yet.

**Option 3 is the one to build on that day, not option 2.** A record born in its place needs no second operation over it, and the layer has no file for a number to move between: the kind names the file and the kind does not change, so renumbering here moves nothing and only rewrites a heading. Giving the specification's renumbering a second shape to be read against is the cost option 2 adds on top of that.

**The gap is answered rather than left open.** `ADR-0121` recorded it as wanting a requirement; this says no requirement is wanted yet, so the next reader finds a decision where they would otherwise find work nobody could judge.

## Consequences

**`srs-dd/spec renumber` answers `no record` for a record of the layer**, and that answer is now what this project decided rather than what no operation reached.

**A record of the layer whose number reads badly is left where it is**, or, while no commit of the project carries it, taken out whole by `srs-dd/spec drop` and written again — the two calls `FR-ARCH-1005` and `FR-ARCH-1035` oblige, with the text written rather than held in a hand between them.

**The layer's standard promises room and not an operation.** Its *Identifier* section numbers in steps of ten "so there is room to insert a neighbour", and until the day above nothing inserts one; the room is what the sentence is about.

**What would reopen this**: a group of forms whose run breaks often enough for the map's flat list to mislead a reader, or a reading that orders the layer's records by the file they stand in rather than by their number.
