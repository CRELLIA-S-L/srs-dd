# ADR-0088 — An operation of an optional layer travels with the layer, and the library travels whole

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-INIT-420, FR-GND-280, FR-ARCH-120, FR-DB-030

## Context and problem statement

`ADR-0082` puts a command's code inside its plugin. Three of the commands still to move are a layer's — the architecture checker, its document and the grounds register, 5 453 lines between them — and the installer ships the layers' tools by name, only where the project keeps the layer, while it ships the engine by walking it.

So a layer's plugin arrives everywhere. That was already true of the three thin plugins before any of their code moved, and it contradicted two implemented statements: `FR-GND-280` and `FR-ARCH-120` both say that declining a layer installs nothing of it.

Measured on 2026-10-29, on a target installed with both layers declined: it carried `ops/grounds.py`, `ops/arch.py` and `ops/arch_doc.py`, and — the half that matters more — `srs-dd/spec` listed `grounds`, `arch` and `arch-doc` among the operations it performs. `FR-DB-030` makes that list the command's answer to being asked what it can do, and the reader it exists for is an agent. Each of the three refuses with the file it has not got, which is correct and is not the point: the project was told it had them.

## Considered options

1. Everything ships. The project carries the code of layers it declined, and each operation refuses by looking for its layer's checker.
2. The engine's walk leaves out a layer's operations where the project declined the layer.
3. A layer's commands keep their code as tools beside the package, and `ADR-0082` is read as a rule about the core.

## Decision outcome

The second, on the maintainer's decision: the shared library travels whole, a layer's own plugin does not, and what the tooling says about itself stays true — an agent is not told about a command it cannot run.

The first was the only one of the three that could not be taken back quietly, since the files would be in those repositories after the next upgrade. The third would have left the three layer commands in an idiom the rest of the engine has left.

### How it works

Which module belongs to which layer is a fact that already lived in the installer's tuples of that layer's tools, so those tuples carry the plugin paths too and the engine's walk reads them. No second place for it, and nothing in the installer is edited when an operation of the core is added.

A layer taken later brings its operation with it, by the same loop that brings its checker — asserted on the upgrade that adds a register to a project that declined one, down to the operation answering in that project afterwards.

The command's own list needs nothing: it is the register, and the register is what discovery found in the directory. A plugin that is not installed is not listed.

The library the operations share travels whole, because it is the engine's and not a layer's: a project declining both layers holds every module of `ops/base`, and that was asserted too.

`FR-INIT-420` gains the exception in words, and its rationale records that the two statements had contradicted each other and which way it was settled.

### Consequences

Nothing has to be removed from anybody's repository: the release carrying these plugins has not shipped.

What is left of this is the guide. The region the framework writes into a target's `AGENTS.md` names the two layers' operations with a hedge — "where the project keeps `grounds/`" — which is weaker than not naming them, and the same reasoning applies to it: a description an agent reads is part of what the tooling says about itself. That is its own change, and it is recorded as the next step rather than done here.
