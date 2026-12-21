# ADR-0071 — The module holding the published surface is named for the surface, not for the operation

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** IF-DB-030, FR-ARCH-950

## Context and problem statement

The engine publishes one module for an operation's author to import, and it held the type `Operation`, the decorator `operation`, the `Answer` and `delegate`.

**The decorator went on 2026-10-29** (`ADR-0086`): an operation inherits the published type, so the collision this record is about cannot happen again. The module keeps the name — `surface` is what it holds — and the reasoning below is why it is not called `operation.py`.
It was called `operation.py`, after the thing it publishes — and so was the decorator.

The architecture checker reads an import as an entry into a form, keying it by the last segment of the module path (`FR-ARCH-980`), and matches that key against the symbols a form names, on the bare name.
`S-200` names `Operation` and `operation`.
So `from srs_cli.operation import Answer` read as an entry into `S-200` by the name `Answer` — the module was mistaken for the decorator, and `FR-ARCH-950` reported a crossing of a boundary nobody crossed.
Five such reports waited for the day `E-140` turns `built`, one of them naming `Answer`, which belongs to `S-210` and not to `S-200` at all.

## Considered options

1. Add the imported names to `S-200`'s `shape` — the reports stop, and the record then claims `Answer` is a way into the operation.
2. Rename the decorator — the collision goes with it, and the published word an author writes above a class changes.
3. Price `shape-bypassed` down to a note in `arch/arch-config.json` — the rule stops failing the gate here and everywhere else in this repository.
4. Rename the module.

## Decision outcome

Option 4.
Option 1 buys silence with a false record, which is the one cost this layer cannot carry: a form is read by people deciding what may enter it.
Option 2 moves the cost onto every module anybody writes, to spare one file its name.
Option 3 turns off a rule over the whole repository to fix one file in it, and the rule is right — a form entered by a name it does not publish is worth knowing about.

The module is `srs_cli/surface.py`, and nothing in the engine is named `surface`, so no import out of it keys to a symbol any form names.
Its own docstring says why, so that a later reader restoring the obvious name learns what it costs before the checker tells them.

### Consequences

Easier: the layer will say what it means on the day `E-140` is built.
The same move settled the one real report beside these five: the loader held the operations package as a class attribute, a case read it as `Loader.PACKAGE`, and `S-230` publishes `discover` and nothing else — so the name moved to the module constants it belongs with, beside the directory, and only the directory stayed an attribute, because that is the one anybody points elsewhere.
With the records flipped in a copy, the checker now reports nothing at all.
Harder: the name of the module no longer says what is inside it, and an author looking for the operation looks in a file named after the surface.
Accepted knowingly: the collision is a limit of matching on a bare name, and this decision works around it in one repository rather than fixing it in the checker — a module one of its own symbols is named after is legal Python, and the next project to write one gets the same reports.
