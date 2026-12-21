# ADR-0090 — A tool's library half becomes a module of the engine as its command moves

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-DB-020, FR-CHK-090, FR-CHK-100, IF-CI-020, FR-INIT-030, FR-INIT-410

## Context and problem statement

`ADR-0082` puts a command's code inside its plugin and leaves the shared parts to be lifted out once every command has moved.
Four of the tools left are a command and a library at once, and the library half has callers: `srs_check.py` is the `check` command and also what `srs_view.py`, `srs_view_model.py` and `srs_view_page.py` are written against — `ROOT`, the vocabularies, the record's parse, the annotation reading and a dozen more — and three plugins reach it by name.
Taken literally, the instruction says that file cannot move at all until the three viewer tools have: the half that belongs in `ops/check.py` is six lines, and the rest is what five other files read a specification through.

## Considered options

1. The library becomes a module of the package beside the record shape — `srs_cli/check.py` — and the plugin holds what belongs to the call.
2. The four stay where they are until the single-command tools have moved, and the split is one pass over all four at the end.
3. The readings are moved one plugin at a time, each taking the code only it uses, and what is left over is the library.

## Decision outcome

The first, on the maintainer's instruction.
A plugin is not something another module imports: the loader discovers the operations directory and a module reaching into it would make every reading of a specification depend on the command's own discovery. The reading is the engine's, as the record shape already is.

The second leaves the most-depended-on file of the tooling outside the package it is read from for three more moves.
The third was measured as the costlier shape of the same thing: the viewer's eleven readings share the reading they are projections of, so each plugin would take a copy of it or reach into its neighbour.

### How it works

The judgement travels with the reading: the rules, the mirror of the annotations, the baselines, the decisions and the matrix are all in `srs_cli/check.py`, and `ops/check.py` declares the two switches and calls `Checker`. The gate and the baseline writer call that same object rather than a tool by name, and `Shipped.checker` has no caller left.

Three things the file could not have as a module of the engine:

- **The project is a parameter.** `Project` is where a reading is about — its root, its `specs/`, its configuration, its matrix, its decisions — and a `Checker` takes one. The installer's adoption validates somebody else's specification before it writes anything into that repository (`FR-INIT-030`, `FR-INIT-410`), and it used to do that by copying the checker into the target under a temporary name and running it there, because a root computed from the file's own location is ours. It now reads the target in the installer's own process and writes nothing at all, so the one documented exception to the byte-identical guarantee is gone.
- **What it reads git through is given to it.** A specification's checker has no business starting a process, and the one rule that needs the repository — a baseline tag the log has no row for — asks for the tags through a protocol the module publishes. The plugins that call it have a `Repository` already.
- **Nothing is read at import.** The configuration was loaded and validated as the old tool was imported, which exited the process on a bad one. Discovery imports every plugin, so a configuration error would have become "there is no `check` operation" rather than the exit code `IF-CI-020` publishes. It is read when a run starts, and the three remaining tools ask for it as they are imported, as they always did.

The version line keeps the name of the checker — `(srs_check X.Y.Z)` — which `docs/upgrade.md` documents and a reader matches two runs on.

### Consequences

Every `code` field naming the old path names the new one, and the two fields that enumerate the whole tooling — `NFR-SPEC-010` and `CON-SPEC-030` — still name it, because `tests/code-field-sets.sh` reads a module of the package as one of the tools it always was.

A project that upgrades keeps `srs-dd/tools/srs_check.py` where its old install put it: the installer reports a file under the framework's directory that this run did not write (`FR-INIT-380`) and deletes nothing, which is what every tool moved in this release did. The upgrade note says it may go.

What is left of this is the three viewer tools and the two layers' checkers. The forms inside `E-010` were rewritten with the code; the plugin's own class is described by no form, as every other plugin's is.
