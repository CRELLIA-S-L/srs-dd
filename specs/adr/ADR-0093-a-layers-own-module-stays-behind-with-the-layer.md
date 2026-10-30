# ADR-0093 — A layer's own module of the engine stays behind with the layer

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-INIT-420, FR-GND-280, FR-ARCH-120, FR-INIT-320

## Context and problem statement

`ADR-0088` settled what a project that declined an optional layer carries: the engine's package travels whole, less that layer's own plugin, and the fact of which plugin belongs to which layer lives in the installer's tuples of that layer's tools.
It was decided when a layer's plugin was a dozen lines over a tool beside the package, and its words are "the shared library travelling whole and a layer's own plugin staying behind".

`ADR-0090` then moved each tool's library half into the engine as a module of it, and the register's checker is the first such module that belongs to an optional layer rather than to the core: 2 271 lines of `srs_cli/grounds.py`, which only the `grounds` operation and the architecture layer read.
Neither of the two decisions says what becomes of it on the way into a project that keeps no register.

## Considered options

1. It stays behind with the layer: the installer's `GROUNDS_TOOLS` names it beside the operation, and a project declining the register carries neither.
2. It travels with the rest of the package, and the operation refuses by looking for the layer's own directory.
3. A layer's library half stays a tool beside the package, and `ADR-0090` is read as a rule about the core's tools only.

## Decision outcome

The first, and it is a reading of `FR-INIT-420` rather than a change to it: the module a layer's operation performs its reading through is part of what performs that operation, so the exception already written into that statement reaches it.

The second contradicts `FR-GND-280` and `FR-ARCH-120`, which say that declining a layer installs nothing of it — the same contradiction `ADR-0088` resolved in the layer's favour, in a larger size: the plugin was twelve lines and the checker is two thousand.
The third keeps the register's reading out of the lint rules the engine is held to and leaves `computed` as the only way its own operation reaches it, which is what `ADR-0090` was taken to end.

### How it works

`GROUNDS_TOOLS` names `srs_cli/grounds.py` beside `srs_cli/ops/grounds.py`, and the walk that copies the package leaves out every path those tuples name for a layer the project declined — the mechanism `ADR-0088` built, with one more path in it.
The library the operations share is unaffected: the record shape, the specification's checker, the model, the terminal and the page are the engine's own and travel whole, whatever the project keeps.

## Consequences

Where it helps: a project that declined the register carries nothing of it, as its own requirement promises, and the rule holds for the architecture layer's checker when that one moves the same way.
What it costs: the engine's directory is no longer uniform — two of its modules travel conditionally, and a reader of `srs_cli/` cannot tell which without the installer's tuples, which is where `ADR-0088` put that fact.
What to watch: the refusal a declined layer's operation answers with still keys on the tool beside the package. The day those tools are deleted it has to key on the module instead, and that is the same question in a smaller place.
