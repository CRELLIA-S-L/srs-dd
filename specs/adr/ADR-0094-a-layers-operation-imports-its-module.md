# ADR-0094 — A layer's operation imports its module, and a half install is the loader's report

- **Status:** accepted
- **Date:** 2026-10-30
- **Related requirements:** FR-DB-020, FR-DB-050, FR-DB-060, IF-DB-010, FR-CI-010, FR-INIT-420

## Context and problem statement

`ADR-0093` left one thing to watch: the refusal a declined layer's operation answers with keyed on the tool beside the engine's package, and the day those tools were deleted it would have to key on the module instead.
That day is this one — `srs_grounds.py`, `srs_arch.py` and `srs_arch_doc.py` are gone and every answer is computed in the package — so `Shipped.has`, the finder that resolved a tool's name against one directory, and the three manners an operation reached a tool in have no caller left.

Two callers asked the question those names answered, and they are not the same caller.
A layer's own operation asked it to compose a refusal, and a project that declined the layer carries neither that operation nor the module behind it (`ADR-0088`, `ADR-0093`), so the refusal it composed was reachable only in a half install.
The gate asked it to decide whether to run a layer's checker at all, and the gate is a plugin every project has, including one that carries no layer.

## Considered options

1. The layer's operation imports its module at the top, as the core's operations do, and a half install is the loader's own report of a module that would not load. The gate, which cannot import what may not be there, asks for the module by name.
2. Every plugin keeps a refusal of its own, keyed on the module's path instead of the tool's: today's shape with one string changed.
3. The loader learns which plugins belong to a layer and leaves out the ones whose module is absent, so a half install offers fewer operations instead of reporting one.

## Decision outcome

The first.
A plugin that cannot work without a module says so by importing it: that is what every operation of the core already does, and the loader has caught a module that would not load since it was written — per module, out loud, and without taking the rest of the directory down (`FR-DB-050`, `FR-DB-060`), at the exit code the command publishes for a call that could not run.
The second keeps a sentence of its own for a state no supported install produces, and keeps three plugins carrying a conditional that the import expresses in one line.
The third hides a broken install: an operation missing from the listing reads as a layer the project declined, which is the one thing a half install is not.

### How it works

`ops/grounds.py`, `ops/arch.py` and `ops/arch_doc.py` import `srs_cli.grounds`, `srs_cli.arch` and `srs_cli.arch_doc` at the top and call the reading on the object.
What was the far end of reaching a tool by name is now one published function, `reported`, which makes an answer of the triple every checker and every projection returns — the text, what belongs beside it, and the number the run ends on — and the five plugins that answer that way share it.

The gate is the one caller that asks rather than imports, through `Shipped.layer`, which is keyed on the module's own path under the package before anything is imported and answers with nothing where the file is not there.
That is the same shape the gate already had and the same sentence it already said: the configuration says this project keeps the layer and its checker is not installed, so refresh the tooling.

What is left of `srs_cli/tools.py` is where this installation sits — the project a path is named relative to — that lookup, and the one window that keeps an import from leaving bytecode in somebody's repository.

### Consequences

What becomes easier: nothing in the engine spells a command line or a tool's name, so a reading is reached the way any module is reached, and the equivalence suites that compared a call against the flags that used to spell it have nothing left to compare.
What becomes harder: a half install is reported in the loader's words rather than in a sentence written for it, so a person who refreshed the tooling badly reads "grounds.py was not loaded" and has to know that the module travels with the layer.
Knowingly accepted: an installer that writes a layer's plugin and not its module produces three such lines rather than one, because the three plugins are read independently.
