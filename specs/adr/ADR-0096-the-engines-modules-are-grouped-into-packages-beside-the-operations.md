# ADR-0096 — The engine's modules are grouped into packages beside the operations

- **Status:** accepted
- **Date:** 2026-11-02
- **Related requirements:** INV-DB-020, FR-DB-010, FR-DB-040, IF-DB-030

## Context and problem statement

Thirteen modules sat directly in `srs_cli/` with the operations in a directory below them, so every plugin reached up into the package it sits in: 41 import statements in 22 of the 24 files under `ops/`, `srs_cli/ops/base/` among them — the package `ADR-0087` put there so that a plugin would not import upward reached two levels up itself, for the tooling and for the published type.

The shape was never decided. It is what the migration of the seventeen tools left behind: `ADR-0090` put a tool's library half in the package because a plugin is not something another module imports, `ADR-0087` put what the plugins share below them, and neither asked where the library halves then sit relative to the plugins that read them.
The maintainer's reason for deciding it now is the direction itself.

## Considered options

1. Leave it — the imports are legal Python and the architecture layer already states the dependencies between the parts.
2. Move what only the operations use into `srs_cli/ops/base/` and the rest into `srs_cli/base/`, by who imports what.
3. Group the modules into packages beside `ops/` by what they are — the command in `base/`, the readings in `read/` — leaving `srs_cli/` with nothing a module could import.

## Decision outcome

The third, on the maintainer's instruction.

The first keeps a direction nobody chose, and leaves the one package written to stop upward imports making them.
The second was measured against the graph and does not partition anything: of the thirteen modules only `view.py` and `arch_doc.py` are imported by operations alone, and both are readings — `view.py` is the terminal projection of `view_model.py`, which `arch.py` and `grounds.py` also read, and the installer imports `check.py` and `parse.py` in its own process (`ADR-0090`). Sorting by use would have put two parts of the readings inside the operations' shared package and left the other six above them.

### How it works

`srs_cli/` holds `__init__.py` and three packages: `base/` is the command — the published surface, the register, the call, the writing, and where this installation sits; `read/` is what a specification, a register and an architecture layer are read as; `ops/` is unchanged, one module per operation with `base/` below it for what they share.
Every import is then sideways or downward, which is `INV-DB-020`, and `srs_cli/` holds no module an import could name.

Three things are computed off a module's own location and moved a door with it: the tooling's directory in `base/tools.py`, the operations directory in `base/registry.py`, and the project root the three checkers read. A layer's own module is keyed on `read/` now, which is where the installer copies it.

What does not change: the loader still reads `ops/*.py` and nothing else, so `FR-DB-040` is untouched; `srs_cli` still publishes `Command` and nothing deeper; and the published type is still named by every operation — it is a sibling now rather than a parent, and that is the whole of what this changes for a plugin.

### Consequences

Harder: the depth of three path computations is now part of the layout, and a module moved between the packages moves them again. `read/` holds three to eight modules depending on the layers a project kept, which it did before.
Knowingly accepted: thirteen paths changed, so every `code` field, every carrier of the layer, the installer's own tuples and probes, the release cutter, the lint configuration and sixteen suites were rewritten in the same change, and an upgrade has to delete the modules at the old paths rather than leave two copies of each reading in a target (`FR-INIT-450`), which no released version put there and a project installed from this branch mid-cycle has.
