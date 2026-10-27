# ADR-0070 — The engine's own cases are written for pytest, and the shell suites stay

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** FR-CI-220

## Context and problem statement

The engine is 450 lines across five modules and will grow by the sixteen operations still to be written.
Its behaviour is objects answering with values, and the only suite covering it starts the executable and greps what it printed.
Three failures during the first pass reported a bare status of 1 and had to be placed by re-running under `bash -x`.

## Considered options

1. Keep everything in the shell suite — no dependency, and every assertion about an object goes through printed text.
2. `unittest`, in the standard library — no dependency at all, test names and assertion methods, and `python3 -m unittest discover` to run it.
3. `pytest` as a development dependency.

## Decision outcome

Option 3, the maintainer's decision, with option 2 recorded here because it is the one that costs nothing: `unittest` would have given names and messages without `ART-040` being touched at all.
What pytest buys over it is assertion rewriting — the failing expression and its parts printed without a method for each kind of comparison — parametrisation, and `tmp_path`, which the cases for the writer and the operations directory will want.
What it costs is a dependency of development, pinned in the pipeline, and tests written as plain functions, which do not move back to `unittest` without being rewritten one by one.

### How it works

`tests/engine/` holds the cases and a `conftest.py` that puts `srs-dd/tools` on the path, since the package is not installed and never will be (`NFR-SPEC-010`).
`tests/engine.sh` runs them, so the suite is a file in `tests/` like every other: one step of the pipeline (`FR-CI-120`), one row in the verification document (`FR-CI-130`).
Nothing is cached and no bytecode is written — `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` — because the gate refuses a suite that leaves either behind (`FR-CI-160`).
The linter does not govern `tests/`, so the cases are written in the plain style pytest asks for rather than under the engine's own rules.

### Consequences

Easier: a case about an object is a function with a name, and a failure says which expression failed and what its parts were.
Harder: a third optional dependency of development beside the linter and the floor interpreter, and two places where the engine's behaviour is asserted until the shell suite is trimmed to what only a shell can see.
Accepted knowingly: the shell suite and these cases overlap today, and the overlap is cheaper than losing coverage while moving it.
