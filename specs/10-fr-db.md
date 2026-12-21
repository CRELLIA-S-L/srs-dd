# Functional requirements — engine

The specification engine: one entry point and the operations behind it — reading, writing and checking — with the markdown files as its storage.

### FR-DB-010 — One command, and the first argument names the operation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/spec, srs-dd/tools/srs_cli/__init__.py, srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/base/tools.py]
tests: [tests/cli-smoke.sh, tests/engine/test_command.py]
created: 2026-10-26
```

The framework **shall** provide one command that performs the operation its first argument names.

**Rationale.** The right entry has to be the cheapest one.
Over five weeks of measured sessions the entry to a lookup chain was a guess — a file read, a bare identifier or a search — in 60% of the long chains, while the funnel the procedures prescribe was the entry to 3.2% of them, because answering "which of eight scripts answers this" costs more than guessing a window in a file.
One command with the operation as its first argument makes the set of operations enumerable at the point of use.
It is also the surface the tooling is replaced behind: the callers name one command, so the interior can be redesigned a module at a time without touching them.

### FR-DB-020 — The command reaches every operation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/arch_doc.py, srs-dd/tools/srs_cli/ops/archive.py, srs-dd/tools/srs_cli/ops/areas.py, srs-dd/tools/srs_cli/ops/article.py, srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/base/filters.py, srs-dd/tools/srs_cli/ops/baseline.py, srs-dd/tools/srs_cli/ops/check.py, srs-dd/tools/srs_cli/ops/cite.py, srs-dd/tools/srs_cli/ops/coverage.py, srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/decide.py, srs-dd/tools/srs_cli/ops/decisions.py, srs-dd/tools/srs_cli/ops/define.py, srs-dd/tools/srs_cli/ops/diff.py, srs-dd/tools/srs_cli/ops/drop.py, srs-dd/tools/srs_cli/ops/gate.py, srs-dd/tools/srs_cli/ops/graph.py, srs-dd/tools/srs_cli/ops/grounds.py, srs-dd/tools/srs_cli/ops/list.py, srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/ops/model.py, srs-dd/tools/srs_cli/ops/new.py, srs-dd/tools/srs_cli/ops/page.py, srs-dd/tools/srs_cli/ops/questions.py, srs-dd/tools/srs_cli/ops/renumber.py, srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/ops/setting.py, srs-dd/tools/srs_cli/ops/show.py, srs-dd/tools/srs_cli/ops/suite.py, srs-dd/tools/srs_cli/ops/summary.py, srs-dd/tools/srs_cli/ops/upgrade.py, srs-dd/tools/srs_cli/ops/vocabulary.py, srs-dd/tools/srs_cli/ops/checks.py, srs-dd/tools/srs_cli/ops/unmeasured.py]
tests: [tests/cli-smoke.sh, tests/engine/test_reading.py, tests/engine/test_rendering.py, tests/engine/test_checking.py, tests/engine/test_acts.py]
created: 2026-10-26
```

The command **shall** perform every operation the shipped tooling offers.

**Rationale.** An entry point that reaches half the operations leaves the other half to be found by guessing, which is the cost it exists to remove.
An operation here is an answer obtainable, not a flag: the flags of the tooling as it stands are the shape of the interface being replaced, and holding the command to them would forbid merging two of them into one verb with an option and would make the removal of a bad mode turn this requirement red.
What the statement forbids is loss — a question the tooling answers today and the command cannot.
What it does not claim is that the answer comes back in the same bytes: the terminal output is reformatted on purpose, and byte-for-byte sameness stays where it already lives, in the gate's comparison of a generated file with what git holds.
The statement quantifies over a set, so the set is named in the `code` field file by file, as NFR-SPEC-010 was corrected to do: a coverage claim whose field names half the files is green forever and reports nothing while the other half drifts.
The questions themselves are recorded in the fixtures of the suite rather than in this prose, where they would be a copy of a list the tools define — INV-SPEC-110 governs such a copy, and names the flags a tool accepts in its usage as one.
The framework's own tools under `tools/` stay outside the set: the installer, the release cutter and the evaluations are not present in a target at all.

### FR-DB-030 — The command names its operations

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/base/registry.py]
tests: [tests/cli-smoke.sh, tests/engine/test_command.py, tests/engine/test_registry.py]
created: 2026-10-26
```

Where no operation is named, or the name given is not one of its own, the command **shall** print the operations it performs.

**Rationale.** The entry has to be discoverable at the point of use, or the guess stays cheaper than the right call: over five weeks of measured sessions 60% of the long lookup chains began with a file read, a bare identifier or a search, and the funnel the procedures prescribe began 3.2% of them.
A list printed where the caller already is replaces a procedure they have to have read.

### FR-DB-040 — An operation arrives as a module in the operations directory

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/registry.py, srs-dd/tools/srs_cli/ops/__init__.py, srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/arch_doc.py, srs-dd/tools/srs_cli/ops/archive.py, srs-dd/tools/srs_cli/ops/areas.py, srs-dd/tools/srs_cli/ops/article.py, srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/baseline.py, srs-dd/tools/srs_cli/ops/check.py, srs-dd/tools/srs_cli/ops/cite.py, srs-dd/tools/srs_cli/ops/coverage.py, srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/decide.py, srs-dd/tools/srs_cli/ops/decisions.py, srs-dd/tools/srs_cli/ops/define.py, srs-dd/tools/srs_cli/ops/diff.py, srs-dd/tools/srs_cli/ops/drop.py, srs-dd/tools/srs_cli/ops/gate.py, srs-dd/tools/srs_cli/ops/graph.py, srs-dd/tools/srs_cli/ops/grounds.py, srs-dd/tools/srs_cli/ops/list.py, srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/ops/model.py, srs-dd/tools/srs_cli/ops/new.py, srs-dd/tools/srs_cli/ops/page.py, srs-dd/tools/srs_cli/ops/questions.py, srs-dd/tools/srs_cli/ops/renumber.py, srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/ops/setting.py, srs-dd/tools/srs_cli/ops/show.py, srs-dd/tools/srs_cli/ops/suite.py, srs-dd/tools/srs_cli/ops/summary.py, srs-dd/tools/srs_cli/ops/upgrade.py, srs-dd/tools/srs_cli/ops/vocabulary.py, srs-dd/tools/srs_cli/ops/checks.py, srs-dd/tools/srs_cli/ops/unmeasured.py]
tests: [tests/cli-smoke.sh, tests/engine/test_discovery.py]
created: 2026-10-26
```

The command **shall** perform every operation declared by a module in its operations directory.

**Rationale.** The set of operations is written in one place or in two, and in two it drifts: a central list edited by hand beside the modules that implement them is the shape `INV-SPEC-110` exists to catch, and the way not to need that rule is not to keep the copy.
A module placed in the directory is also what makes the operations still to be written cost nothing in the command itself.
The directory is the payload's own and nothing outside it is scanned: a project's own operations would mean that cloning somebody's repository and running the command executes its code.
A module put into the shipped directory itself is reported rather than removed — `FR-INIT-380` names every path under `srs-dd/` the installer did not write and leaves each where it is — so what this rule buys is one place where the set is written down, not a promise about what a stranger's checkout holds.

### FR-DB-050 — A module that yields no operation is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/registry.py, srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/base/output.py]
tests: [tests/cli-smoke.sh, tests/engine/test_discovery.py]
created: 2026-10-26
```

Where a module in the operations directory yields no operation the command can perform, the command **shall** report it by name with the reason.

**Rationale.** One condition covers both ways a module fails — it did not import, or it imported and contributed nothing of the published type — because the two are the same event for whoever was running something else.
Reported and survived are separate obligations, which is why `FR-DB-060` is a requirement of its own: a command that dies quietly and one that dies loudly are both failures, and only the pair is the behaviour wanted.

### FR-DB-060 — A module that failed takes no other operation with it

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/registry.py]
tests: [tests/cli-smoke.sh, tests/engine/test_discovery.py]
created: 2026-10-26
```

Where a module in the operations directory yields no operation the command can perform, the command **shall** still perform the operations of the modules that did.

**Rationale.** Discovery by directory buys a cost: any module can break the import of the whole set, and the operation somebody is running has nothing to do with the one that broke.

### FR-DB-070 — The command leaves no bytecode behind

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/spec, srs-dd/tools/srs_cli/base/tools.py, srs-dd/tools/srs_cli/base/registry.py]
tests: [tests/cli-smoke.sh]
created: 2026-10-26
```

The command **shall** leave no bytecode in the repository it was run in.

**Rationale.** Discovery imports every module in the operations directory, and an import writes `__pycache__` beside the file unless it is told not to, which is a write into somebody's repository by a command they ran to read something.
The rule is already twice worth a requirement here — `FR-VIEW-080` for the viewer and `FR-CI-160` for the suites — and the command will run in other people's repositories more often than either.
The executable switches bytecode off before it imports anything, which covers a run through it; a caller that imports the package instead has already written the package's own by the time any of this executes, so what the engine keeps is everything it imports afterwards — the operations and the older tools — and it keeps it by switching for the window of each import rather than for the process, which is not a library's to decide.

### FR-DB-080 — A name two modules claim is refused

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/registry.py]
tests: [tests/cli-smoke.sh, tests/engine/test_registry.py]
created: 2026-10-26
```

Where two modules in the operations directory declare an operation of the same name, the command **shall** refuse the second and name both modules.

**Rationale.** Discovery by directory makes the name the only thing that identifies an operation, and nothing else notices a collision: the registry is filled as a side effect of import, so the loser would be whichever module was read second and the caller would get an operation they did not write.
Refusing rather than taking the first keeps the failure where it can be fixed, and naming both modules is the whole content of the report — which of the two is wrong is not the command's to decide.

### FR-DB-100 — A class that is not an operation is refused where it is written

```yaml
status: implemented
verification: T
derives_from: [IF-DB-030]
depends_on: [FR-DB-040, FR-DB-050]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/surface.py]
tests: [tests/engine/test_operation.py, tests/engine/test_discovery.py, tests/cli-smoke.sh]
created: 2026-10-29
```

Where a module in the operations directory declares a class of the published type that does not carry the members that type requires, the command **shall** refuse that class as the module is read and name the class and what it does not carry.

**Rationale.** This is what inheriting the type is for, and `IF-DB-030` records that for three releases nothing did it: the published type was reached by a decorator that registered a plain class as a virtual subclass, and a virtual subclass is exempt from every check `abc` makes — the abstract member is enforced at construction and at no other moment, and a virtual one is never constructed through the type.
The decorator checked the three members itself, so the behaviour was right and the reason given for it was not.
With a real ancestor the check belongs to `__init_subclass__`, which runs as the subclass is made — and every subclass of the type is made by the declaration a module writes above its class, so the refusal arrives at the module's import, the first moment anything reads the file, and names the class and the member rather than the operation somebody was trying to run.
It reads the members and not the abstract set, because the metaclass computes `__abstractmethods__` after `__init_subclass__` has returned and it is empty while it would be read — measured on 2026-10-29.
A module whose import raises is already reported by name with the reason and takes no other operation down (`FR-DB-050`, `FR-DB-060`), so the refusal reaches a person as the module's own failure and the rest of the command still answers.
