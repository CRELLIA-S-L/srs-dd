# ADR-0127 — A kind of record is reached by the reading that prints one, and what it prints is asked of that kind

- **Status:** accepted
- **Date:** 2026-12-03
- **Related requirements:** FR-VIEW-530

## Context

`FR-VIEW-530` obliges one reading over every kind of record the project holds.
Two of the kinds were already reachable — a requirement, and an open question by `FR-VIEW-500` — and three were not: a decision of the log, an article of the constitution, and a record of the architecture layer.
`ADR-0106` had already settled the mechanism in general: a kind is a declaration and a reading, not a second engine.
What it did not settle is where the reading of each kind stands, nor how a reading learns what a kind declares when that kind is declared in a module the reading must not import.

## Options

Each kind registers its records with the reading, the way an operation registers itself.
Rejected: the engine's registry finds operations by scanning the operations directory, and the readings are not registered at all, so this would be new machinery for three callers.

The reading holds a list of every kind's fields.
Rejected: the architecture layer declares its own, and a second spelling of them here is the copy that drifts — which `ADR-0106` names as the cost it was avoiding.

The reading asks each kind for what it declares, and asks the layer's module for its records.
Taken.

## Outcome

The third.

What a record is printed with is asked of the kind: the layer's own declaration of each kind's keys, and for the two kinds the specification declares, a tuple of their own fields beside the one order every reading keeps.
The order a card is printed in is resolved in one place by the kind of the record, rather than by a single list held in the reading — the reading's own list drops every field of a kind it does not declare, which is what it did, and taking the order from the caller instead lets a listing that declares its two fields the other way round print them that way.

The architecture layer is reached through the same helper the operation that writes a field of one of its records uses, which answers with nothing where the project keeps no layer.
So the reading gains no import of an optional module, and a project without the layer resolves such an identifier in nothing and is refused in the layer's own word.

A decision's field is printed under the name the format writes it by and the operation that writes a field is given, `related_requirements`, while the published model keys the same fact as `requirements`.
The model's key is a contract for whoever reads that JSON and is left as it stands; the disagreement is named here rather than silently carried.
What is not printed is where a record is kept: that is the store's business, as it is for a requirement.

Which of a layer's lists hold identifiers and which hold paths is read off the value rather than declared, because the layer declares which keys are lists and not what their items are.
An item carrying a path separator or a suffix makes the list a list of paths.

Two components moved out of the operations into the readings, because a reading is what the operations are built on and not the other way round: the pattern an article's heading is found by, and the component that says where a record's prose is cut.
Neither was copied.

The word the layer refuses in is re-typed in the reading rather than read out of the layer, because the refusal is composed where the project may keep no layer at all.
The suites of both read that word, so a rename cannot leave the two disagreeing.

## Consequences

A fourth kind of record costs a declaration of its fields and a branch in the one place that resolves a kind, and no change to the form.
Two were added on the same terms after the first three: the records of the grounds register, whose fields are the keys that register requires of each kind.

A field a card prints can now be asked for by name even where this module does not declare it, which is a second thing the kind is asked about at every call.

The two optional layers number their records with the same shape — one capital letter, a dash and a number — so which letters belong to which is read here rather than asked of either module, because a refusal is composed where the project may keep neither.
A letter belonging to neither is read as a requirement's, which is the answer a project with no layers had before.

Where a layer record's list holds an item that is neither a path nor an identifier, the form is decided by whether it carries a separator or a dot, and a symbol name with a dot in it would be printed as a path.
Nothing either layer declares today is of that shape.
