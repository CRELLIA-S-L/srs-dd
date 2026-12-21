# ADR-0068 — The engine ships as a package rather than as flat modules

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** FR-DB-010, FR-DB-040, NFR-DB-010

## Context and problem statement

Every tool of this framework is a flat `srs_*.py` beside the others, and `ADR-0047` chose three flat modules over a package when the viewer was cut.
The engine is not one tool: it is the surface the other seventeen move behind, it already holds three modules and a directory of operations, and the operations still to be written are a module each.
A flat layout spells that as `srs_cli_surface.py`, `srs_cli_registry.py` and a prefix on everything added later, with the operations directory beside the modules rather than inside the thing it belongs to.

## Considered options

1. Flat `srs_cli_*.py` modules beside the other tools, as `ADR-0047` has it — consistent with every tool shipped today, and a prefix in place of a namespace.
2. A package `srs-dd/tools/srs_cli/`, with the operations directory inside it.

## Decision outcome

Option 2, decided while the files were three days old and uncommitted, because the same move after the migration would carry seventeen tools' worth of callers with it.
`ADR-0047` is not overturned: the viewer is one tool cut into three files, and this is the layer those tools are becoming part of.

### How it works

`srs-dd/tools/srs_cli/` holds `surface.py` — the whole surface an operation's author writes against — `registry.py`, `command.py`, `output.py`, `tools.py`, and `ops/` with one module per operation.
The package's `__init__` exports the command and nothing else, so the cut inside it can move without a caller following, and `srs_cli.surface` is the one name a module in `ops/` imports.
Nothing is installed: the executable puts `srs-dd/tools` on the path and the package is imported from there (`NFR-DB-010`).

### Consequences

Easier: an operation is a file in one directory, and the engine's own parts have a namespace rather than a prefix.
Harder, and owed: the installer copies the payload file by file, stripping this framework's annotations as it goes (`FR-INIT-180`) and stamping each tool with its version (`FR-INIT-190`), and the upgrade refreshes the tooling by the same list (`FR-INIT-270`). A package is a new case for all three, and so is an executable with no `.py` suffix. Those are requirements of the `INIT` area, authored before they are built, and until they exist the engine lives in this repository alone.
