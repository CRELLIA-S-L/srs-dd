# Elements

The parts this framework is made of.
The format is `srs-dd/arch.md`; the map is generated into `90-map.md`.

### E-010 — The specification checker

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/parse.py, specs/90-traceability.md]
requirements: [CON-SPEC-010, CON-SPEC-030, FR-CHK-010, FR-CHK-020, FR-CHK-030, FR-CHK-040, FR-CHK-050, FR-CHK-055, FR-CHK-060, FR-CHK-070, FR-CHK-075, FR-CHK-080, FR-CHK-090, FR-CHK-100, FR-CHK-110, FR-CHK-120, FR-CHK-130, FR-CHK-140, FR-CHK-150, FR-CHK-160, FR-CHK-170, FR-CHK-180, FR-CHK-190, FR-CHK-200, FR-CHK-210, FR-CHK-220, FR-CHK-230, FR-CHK-240, FR-CHK-250, FR-CHK-260, IF-CI-020, IF-SPEC-010, IF-SPEC-020, INV-SPEC-010, INV-SPEC-020, INV-SPEC-050, INV-SPEC-080, INV-SPEC-090, NFR-CHK-010, NFR-SPEC-010, FR-CHK-270, FR-CHK-280, FR-CHK-290, IF-SPEC-040, FR-CHK-300, FR-CHK-310, IF-SPEC-030, INV-SPEC-170, FR-CHK-320, FR-CHK-330, FR-CHK-340, FR-CHK-350, FR-CHK-360, IF-SPEC-060, IF-SPEC-070, FR-SPEC-170, INV-SPEC-200, FR-SPEC-290, FR-SPEC-300, FR-SPEC-320, FR-SPEC-330, FR-CHK-370]
protects: [CON-SPEC-010, NFR-CHK-010]
depends_on: []
interface: the reading one call of `srs-dd/spec check` is made of — a `Checker` over a `Project`, answering with the text of its report, what belongs beside it and one of the exit codes `IF-CI-020` publishes, and writing `specs/90-traceability.md`; the record shape in the engine's package, imported by every other tool that reads a record — both layers, the dating command, the installer, the viewer and the citation measurement; and the rest of the module `srs_cli.read.check` — its grammar, its vocabulary, its configuration and its readers of a file — imported by the viewer, which projects what it parses, by the dating command, which edits the blocks it finds, and by the installer, for the identifier grammar and for the validation that stands before an adoption
decisions: [ADR-0019, ADR-0064]
```

Reads the specification, validates every rule the standard states, and generates the traceability matrix.

**Rationale.** Split from the viewer because the two are used at different moments: this one gates a commit, the other answers a question.
The parser is here rather than beside it because both layers read the same record shape through it (ADR-0019).
The checker is a module of the engine's package rather than the plugin that calls it, because four readings are written against it and a plugin is not something another module imports (ADR-0090).

### E-020 — The viewer

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/view.py]
requirements: [CON-SPEC-030, FR-INIT-280, FR-VIEW-010, FR-VIEW-030, FR-VIEW-040, FR-VIEW-050, FR-VIEW-070, FR-VIEW-080, FR-VIEW-120, FR-VIEW-140, FR-VIEW-240, FR-VIEW-250, FR-VIEW-270, FR-VIEW-280, FR-VIEW-290, FR-VIEW-300, FR-VIEW-320, FR-VIEW-330, FR-VIEW-340, FR-VIEW-350, FR-VIEW-360, FR-VIEW-370, FR-VIEW-510, FR-VIEW-520, FR-VIEW-380, FR-VIEW-400, FR-VIEW-420, FR-VIEW-430, FR-VIEW-440, FR-VIEW-450, FR-VIEW-460, FR-VIEW-470, FR-VIEW-480, FR-VIEW-490, IF-SPEC-040, IF-VIEW-010, INV-SPEC-080, INV-SPEC-090, INV-SPEC-130, INV-SPEC-140, NFR-SPEC-010, FR-VIEW-530, FR-VIEW-540]
protects: [IF-VIEW-010]
depends_on: [E-010, E-110, E-120]
interface: the module `srs_cli.read.view` — the `Writing` an answer is made in, the `Terminal` a reading is projected into for a person, the `Written` it is written out as a file by, and the guard every one of them shares — imported by the eleven operations that perform those readings
decisions: [ADR-0047, ADR-0090]
```

Projects the same specification for reading: one requirement with its links, what describes a file, what the whole is divided into, the coverage gaps, a citation, and a self-contained page.

**Rationale.** Depends on the model for every reading of `specs/`, on the page for the page and the drawing — imported where those two are served, so a terminal answer is owed nothing by the renderer — and on the checker for the parser behind both.
It never writes to `specs/`, which is what lets a reader run it without asking anyone.
The readings are a module of the engine (`ADR-0090`) and the eleven operations project them. The file of flags this part was once reached by is gone: every reading it spelled is an operation, and the two layers read the model by importing it (`ADR-0092`).

### E-030 — The installer

```yaml
status: built
carries: [tools/srs_init.py, srs-dd/tools/srs_cli/ops/upgrade.py]
requirements: [CON-SPEC-020, CON-SPEC-030, FR-ARCH-120, FR-ARCH-130, FR-ARCH-140, FR-ARCH-150, FR-CHK-210, FR-CI-050, FR-GND-280, FR-GND-290, FR-GND-300, FR-GND-320, FR-GND-480, FR-INIT-010, FR-INIT-020, FR-INIT-030, FR-INIT-040, FR-INIT-050, FR-INIT-070, FR-INIT-080, FR-INIT-090, FR-INIT-100, FR-INIT-110, FR-INIT-120, FR-INIT-130, FR-INIT-140, FR-INIT-150, FR-INIT-160, FR-INIT-170, FR-INIT-180, FR-INIT-190, FR-INIT-200, FR-INIT-210, FR-INIT-220, FR-SKILL-060, FR-SKILL-070, FR-SKILL-080, FR-SKILL-100, FR-SKILL-110, IF-CI-010, INV-SPEC-080, NFR-SPEC-010, FR-INIT-260, FR-INIT-270, IF-SPEC-040, FR-INIT-290, FR-INIT-300, FR-INIT-310, FR-INIT-320, FR-INIT-330, FR-INIT-340, FR-INIT-350, FR-INIT-360, FR-INIT-370, FR-INIT-380, FR-INIT-390, FR-INIT-400, FR-INIT-410, FR-INIT-420, FR-INIT-430, FR-INIT-440, FR-INIT-450, FR-INIT-460, FR-INIT-470, FR-SKILL-970, FR-INIT-405]
protects: [CON-SPEC-020]
depends_on: [E-010]
interface: two commands run against a repository — `tools/srs_init.py <target>` from a clone of this framework, `srs-dd/spec upgrade` from inside a project — with the exit codes `IF-CI-010` publishes; the first writes into the target, the second fetches a framework beside it and removes what it fetched
```

Moves the payload into somebody else's repository and refreshes it later, deciding nothing the maintainer should decide.

**Rationale.** The one part that writes outside its own directory, and the only one that runs in a repository this framework does not own.
Upgrade lives with install because the two share the rules about what is precious and what is ours.

### E-040 — The release and baseline commands

```yaml
status: built
carries: [srs-dd/tools/srs_cli/ops/baseline.py, srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/ops/new.py, srs-dd/tools/srs_cli/ops/areas.py, srs-dd/tools/srs_cli/ops/setting.py, srs-dd/tools/srs_cli/ops/suite.py, srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/archive.py, srs-dd/tools/srs_cli/ops/define.py, srs-dd/tools/srs_cli/ops/decide.py, srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/ops/article.py, srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/ops/drop.py, srs-dd/tools/srs_cli/ops/renumber.py, tools/srs_release.py, CHANGELOG.md, srs-dd/tools/srs_cli/ops/unmeasured.py]
requirements: [CON-SPEC-030, FR-CI-070, FR-INIT-110, FR-SPEC-010, FR-SPEC-020, INV-SPEC-030, INV-SPEC-040, NFR-SPEC-010, FR-SPEC-060, FR-CI-140, IF-SPEC-040, FR-SPEC-080, FR-SPEC-090, FR-SPEC-100, FR-SPEC-110, FR-SPEC-120, FR-SPEC-130, FR-SPEC-140, FR-SPEC-150, FR-SPEC-160, FR-SPEC-180, FR-SPEC-190, FR-SPEC-200, FR-SPEC-210, FR-SPEC-220, FR-SPEC-230, FR-SPEC-240, FR-SPEC-250, FR-SPEC-260, FR-SPEC-270, FR-SPEC-280, INV-SPEC-190, FR-SPEC-290, FR-SPEC-300, FR-SPEC-310, FR-ARCH-1025, FR-ARCH-1015, FR-ARCH-1035, FR-SPEC-320, FR-SPEC-330, FR-SPEC-195, FR-SPEC-265]
protects: [INV-SPEC-030, INV-SPEC-040]
depends_on: [E-010, E-110]
decisions: [ADR-0082, ADR-0083]
interface: three commands a maintainer runs by hand — two of them operations of `srs-dd/spec` and one a tool of this repository — each writing files and stopping before the commit (`CON-SPEC-030`); and the changelog's section format, which the installer reads to print a project's upgrade notes
```

Freezes the specification at a milestone, cuts a release of the framework, and dates a specification from its own history.

**Rationale.** Three small commands rather than three parts: each is a step a maintainer takes by hand, each stops before the commit, and none of them is worth a boundary of its own.

Two of the three are plugins of the engine since 2026-10-29, and their code is inside those plugins (`ADR-0082`); they are carried here because what a part of this layer describes is a responsibility and not a directory (`ADR-0083`).

### E-050 — The grounds layer

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/grounds.py, srs-dd/grounds.md, grounds/90-dashboard.md]
requirements: [CON-GND-010, CON-GND-020, CON-GND-030, CON-SPEC-030, FR-GND-010, FR-GND-020, FR-GND-030, FR-GND-040, FR-GND-050, FR-GND-060, FR-GND-070, FR-GND-080, FR-GND-090, FR-GND-100, FR-GND-110, FR-GND-120, FR-GND-130, FR-GND-140, FR-GND-150, FR-GND-160, FR-GND-170, FR-GND-180, FR-GND-190, FR-GND-200, FR-GND-210, FR-GND-220, FR-GND-230, FR-GND-240, FR-GND-250, FR-GND-260, FR-GND-270, FR-GND-310, FR-GND-390, FR-GND-400, FR-GND-410, FR-GND-420, FR-GND-430, FR-GND-450, FR-GND-460, FR-GND-470, FR-GND-490, FR-GND-500, FR-GND-510, FR-GND-520, FR-GND-540, FR-GND-550, FR-SKILL-020, IF-GND-010, IF-GND-020, IF-GND-030, INV-GND-010, INV-GND-020, INV-GND-030, INV-GND-040, INV-SPEC-080, INV-SPEC-090, NFR-SPEC-010, FR-GND-560, FR-GND-580, IF-SPEC-050, INV-SPEC-130, INV-SPEC-180, FR-GND-590, INV-SPEC-230]
protects: [CON-GND-010, CON-GND-030]
depends_on: [E-010, E-020]
interface: the operation `srs-dd/spec grounds [--no-write|--strict|--cite|--blast|--html|--link]`, with the exit codes `IF-GND-020` publishes; the module `srs_cli.read.grounds` — the `Register` a project keeps, the `Records` written in it, the `Rules` it prices its findings by, the `Audit` that judges them, the `Dashboard` the run writes and the three readings `Grounds` answers with — imported by the operation that performs them, by the gate where the project keeps the register, and by the architecture layer where a project keeps both, for the bets and the hypotheses they name; the record format `IF-GND-010` promises to a project writing one; and the rule names `IF-GND-030` keeps
decisions: [ADR-0015]
```

The optional register of what the requirements rest on: hypotheses, bets, measurements and the dashboard computed from them.

**Rationale.** A part rather than a feature of the checker: it has its own standard, its own configuration and its own gate, and a project that declines it loses nothing else (ADR-0015).

### E-060 — The architecture layer

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
requirements: [CON-ARCH-010, CON-ARCH-020, CON-SPEC-030, FR-ARCH-010, FR-ARCH-020, FR-ARCH-030, FR-ARCH-040, FR-ARCH-050, FR-ARCH-060, FR-ARCH-070, FR-ARCH-080, FR-ARCH-090, FR-ARCH-100, FR-ARCH-110, FR-ARCH-200, FR-ARCH-210, FR-ARCH-220, FR-ARCH-230, FR-ARCH-240, FR-ARCH-250, FR-ARCH-260, FR-ARCH-270, FR-ARCH-280, FR-SKILL-020, IF-ARCH-010, IF-ARCH-020, IF-ARCH-030, IF-ARCH-040, INV-ARCH-010, INV-SPEC-080, INV-SPEC-090, NFR-SPEC-010, FR-ARCH-290, FR-ARCH-310, FR-ARCH-320, FR-ARCH-330, FR-ARCH-340, FR-ARCH-350, FR-ARCH-360, FR-ARCH-370, FR-ARCH-380, FR-ARCH-390, FR-ARCH-400, IF-ARCH-050, FR-ARCH-470, FR-ARCH-480, IF-ARCH-060, FR-ARCH-490, FR-ARCH-500, FR-ARCH-550, FR-ARCH-560, FR-ARCH-540, FR-ARCH-570, FR-ARCH-580, FR-ARCH-590, FR-ARCH-600, IF-ARCH-070, FR-ARCH-610, FR-ARCH-620, IF-ARCH-080, INV-ARCH-020, FR-ARCH-630, FR-ARCH-640, FR-ARCH-650, FR-ARCH-680, FR-ARCH-690, IF-ARCH-090, FR-ARCH-700, FR-ARCH-710, FR-ARCH-720, FR-ARCH-730, FR-ARCH-740, FR-ARCH-750, IF-ARCH-100, FR-ARCH-770, IF-ARCH-110, FR-ARCH-780, FR-ARCH-790, FR-ARCH-800, FR-ARCH-810, FR-ARCH-820, FR-ARCH-830, FR-ARCH-840, FR-ARCH-850, FR-ARCH-860, INV-ARCH-030, FR-ARCH-870, FR-ARCH-930, FR-ARCH-940, FR-ARCH-950, FR-ARCH-960, FR-ARCH-970, FR-ARCH-980, FR-ARCH-990, IF-ARCH-120, CON-ARCH-030, CON-ARCH-040, FR-ARCH-995, FR-ARCH-315, FR-ARCH-935, FR-ARCH-035, FR-ARCH-1005, INV-SPEC-180, INV-SPEC-200, INV-SPEC-230]
protects: [CON-ARCH-010, INV-ARCH-010]
depends_on: [E-010, E-020, E-050]
interface: the operation `srs-dd/spec arch [--no-write|--strict|--cite|--drivers|--plan|--draft|--price]`, with the exit codes `IF-ARCH-020` publishes; the record formats `IF-ARCH-010`, `IF-ARCH-050` and `IF-ARCH-110`, the edges file `IF-ARCH-040`, the facts about units `IF-ARCH-100`, the configuration's `layers`, `forbidden_imports` and `only` (`IF-ARCH-070`, `IF-ARCH-080`, `IF-ARCH-090`), and the rule names `IF-ARCH-030` keeps; and the module `srs_cli.read.arch` — the `Layer` a project keeps, the `Records` written in it, the `Configuration` it prices its rules by, the `Code` its files are read as, the four groups of `Rules` an `Audit` runs, the `Map` the run writes, the `Design` the layer is read as against what nobody has written yet — the `Draft` of a cut, the `Plan` of a move, the `Price` of either and the `Drivers` behind them — and the six readings `Arch` answers with — imported by the operation that performs them and by the document for the records it reads, the resolution of a path to a part and the order the project declared
decisions: [ADR-0023, ADR-0052]
```

This layer: which parts the system is made of, what each carries, and the disagreements between that description and the specification.

**Rationale.** Built on the same seam as the grounds layer and for the same reason, decided in ADR-0023.
The document it used to carry left on 2026-10-07 for `E-130`, because the two had a one-way boundary that no rule could hold while they were one part (ADR-0052).

### E-070 — The procedures and the agent guides

```yaml
status: built
carries: [.claude/skills, AGENTS.md, CLAUDE.md, tools/srs_cite_eval.py, tools/srs_proc_eval.py, tools/srs_report_eval.py, tests/eval, tools/srs_eval_lab.py]
requirements: [FR-ARCH-150, FR-ARCH-160, FR-ARCH-240, FR-GND-320, FR-GND-330, FR-GND-340, FR-GND-350, FR-GND-360, FR-GND-380, FR-GND-440, FR-GND-500, FR-GND-530, FR-SKILL-010, FR-SKILL-020, FR-SKILL-030, FR-SKILL-040, FR-SKILL-050, FR-SKILL-060, FR-SKILL-070, FR-SKILL-080, FR-SKILL-090, FR-SKILL-100, FR-SKILL-110, FR-SKILL-120, FR-SKILL-130, FR-SKILL-140, FR-SKILL-150, FR-SKILL-160, FR-SKILL-170, FR-SKILL-175, FR-SKILL-180, FR-SKILL-190, FR-SKILL-200, FR-SKILL-210, FR-SKILL-220, FR-SKILL-230, FR-SKILL-240, FR-SKILL-250, FR-SKILL-260, FR-SKILL-270, FR-SKILL-280, FR-SKILL-290, FR-SKILL-300, FR-SKILL-310, FR-SKILL-320, FR-SKILL-330, FR-SKILL-340, FR-SKILL-350, FR-SKILL-360, IF-SKILL-010, INV-SKILL-010, INV-SPEC-070, INV-SPEC-080, INV-SPEC-140, NFR-SKILL-010, NFR-SKILL-020, FR-SKILL-370, FR-SKILL-380, FR-SKILL-385, FR-SKILL-390, FR-SKILL-400, FR-SKILL-410, FR-SKILL-420, FR-SKILL-430, FR-SKILL-440, FR-SKILL-450, FR-SKILL-460, FR-SKILL-480, FR-SKILL-490, FR-SKILL-500, FR-SKILL-510, FR-SKILL-520, FR-SKILL-530, FR-SKILL-540, FR-SKILL-550, FR-SKILL-560, FR-SKILL-570, FR-SKILL-580, FR-SKILL-590, FR-SKILL-610, FR-SKILL-630, FR-SKILL-635, FR-SKILL-640, FR-SKILL-650, FR-SKILL-660, FR-SKILL-670, FR-SKILL-680, FR-SKILL-690, FR-SKILL-730, FR-SKILL-740, FR-SKILL-760, FR-SKILL-770, FR-SKILL-780, FR-SKILL-800, FR-SKILL-820, FR-SKILL-830, FR-SKILL-840, FR-SKILL-850, FR-SKILL-860, FR-SKILL-870, FR-SKILL-880, FR-SKILL-885, FR-SKILL-890, FR-SKILL-900, FR-SKILL-910, INV-SPEC-150, INV-SPEC-160, FR-SKILL-960, INV-SPEC-180, FR-SKILL-620, FR-SKILL-920, FR-SKILL-940, FR-SKILL-950, INV-SKILL-020, FR-SKILL-980, FR-SKILL-985, FR-SKILL-990, FR-SKILL-215, FR-SKILL-965, FR-SKILL-988, FR-SKILL-1000, FR-SKILL-1010, FR-SKILL-1020, INV-SPEC-210, FR-SKILL-365, FR-SKILL-368, FR-SKILL-755, FR-SKILL-545, FR-SKILL-1023, FR-SKILL-1025, FR-SKILL-1028, FR-SKILL-1050, FR-SKILL-1060, FR-SKILL-1070, FR-SKILL-1080, FR-SKILL-1090, CON-SKILL-010]
protects: [NFR-SKILL-010, NFR-SKILL-020, INV-SKILL-010]
depends_on: [E-010]
interface: a procedure invoked by its name under `.claude/skills/srs-*`, readable as plain markdown by an agent with no skill system (`NFR-SKILL-010`), reached from the entry point `IF-SKILL-010` publishes
```

The procedures an agent follows — the everyday loop, authoring, auditing, harvesting, checking, releasing, one per optional layer — and the guides that send it to them.

**Rationale.** Markdown rather than code, which is why they are a part with no module: what they oblige is what they say, and the checker holds them only through the requirements that name them.

### E-100 — The project's own documentation

```yaml
status: built
carries: [README.md, CONTRIBUTING.md, docs]
requirements: [FR-DOC-010, FR-DOC-020, FR-DOC-030, FR-DOC-040, FR-DOC-050, FR-DOC-060, FR-DOC-065, FR-DOC-070, FR-DOC-080, FR-DOC-090, FR-DOC-100, FR-DOC-110, FR-DOC-120, FR-DOC-130, FR-DOC-140, FR-DOC-150, FR-DOC-160, FR-DOC-170, FR-DOC-180, FR-DOC-190, FR-DOC-200, FR-DOC-210, IF-SKILL-010, INV-SPEC-070, FR-DOC-220, INV-SPEC-180, INV-SPEC-210, FR-DOC-230]
depends_on: []
interface: read by a person; nothing calls it
```

What a person reads before they clone: the landing page, the contribution rules, and the guides under `docs/`.

**Rationale.** Separate from the procedures because the reader is different — a human deciding whether to adopt the framework, not an agent working inside it — and separate from the standard because a change here reaches nobody's specification.

### E-110 — The specification's model

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/view_model.py]
requirements: [CON-SPEC-030, FR-INIT-280, FR-VIEW-020, FR-VIEW-040, FR-VIEW-050, FR-VIEW-080, FR-VIEW-100, FR-VIEW-120, FR-VIEW-210, FR-VIEW-220, FR-VIEW-260, FR-VIEW-270, FR-VIEW-280, FR-VIEW-300, FR-VIEW-310, FR-VIEW-330, FR-VIEW-390, FR-VIEW-420, IF-SPEC-030, IF-VIEW-010, IF-VIEW-020, INV-SPEC-040, INV-SPEC-090, NFR-SPEC-010, FR-VIEW-500]
protects: [IF-VIEW-010, IF-VIEW-020]
depends_on: [E-010]
interface: the module `srs_cli.read.view_model` — the `Model` the viewer projects and the questions asked of it, the `Revision` a past one is read as, the `Difference` between two, the `Baselines` a log records and the row that adds to it, the `Decisions` beside the specification, the `Prose` a search reads and the `Carried` path a line is asked about — imported by the two parts that project it and by the baseline command
decisions: [ADR-0047, ADR-0064]
```

Reads the specification through the checker's parser and answers what it holds: the model, the difference against a revision, the baseline row.

**Rationale.** Cut out of the viewer because three readers want the model and none of them wants the rendering: both layers run the command for `--json`, the baseline command imports the row, and the page folds it into HTML. The boundary is what they already cross, which `IF-VIEW-010` publishes.

### E-120 — The specification's page

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/view_page.py]
requirements: [CON-SPEC-030, FR-CHK-160, FR-INIT-280, FR-VIEW-060, FR-VIEW-080, FR-VIEW-090, FR-VIEW-100, FR-VIEW-110, FR-VIEW-130, FR-VIEW-150, FR-VIEW-160, FR-VIEW-180, FR-VIEW-190, FR-VIEW-200, FR-VIEW-210, FR-VIEW-230, FR-VIEW-260, FR-VIEW-310, FR-VIEW-340, FR-VIEW-390, FR-VIEW-410, FR-VIEW-425, INV-SPEC-050, INV-SPEC-090, NFR-SPEC-010, NFR-VIEW-010, IF-SPEC-050, INV-SPEC-130]
protects: [NFR-VIEW-010, FR-VIEW-060]
depends_on: [E-010, E-110]
interface: the module `srs_cli.read.view_page` — the `Site` a reading is folded into and the `Graph` of it, which draws itself on the page and as an SVG of its own, with `neighbourhood` for the one step a drawing may be asked to include — imported by the command that writes them out
decisions: [ADR-0047, ADR-0048]
```

Renders the specification as one self-contained page with its graph, and nothing else.

**Rationale.** Half the viewer's lines and the most stretched requirement in the specification live here, and none of it is reached from the terminal except by two flags. Cut so that the page can be changed without touching how a requirement is answered, and so that the arithmetic the page's own script repeats has one home.
Where a link points is the page's own business, which is why the command hands over a directory rather than building the links itself.
It reads the parser for two things the drawing cannot invent — which words are modal and how identifiers order — which is why the checker is among its dependencies.

### E-080 — The standard and the payload

```yaml
status: built
carries: [srs-dd/standard.md, srs-dd/method.md, srs-dd/guide.md, srs-dd/README.md, srs-dd/LICENSE, specs/adr/template.md, skeleton, .gitattributes]
requirements: [CON-SPEC-020, FR-ARCH-140, FR-GND-300, FR-INIT-220, FR-SKILL-020, FR-SKILL-200, FR-SKILL-220, FR-SKILL-240, FR-SKILL-350, FR-SPEC-030, IF-SPEC-010, IF-SPEC-030, INV-SPEC-010, INV-SPEC-020, INV-SPEC-030, INV-SPEC-040, INV-SPEC-050, INV-SPEC-060, INV-SPEC-070, NFR-SPEC-020, FR-SPEC-040, FR-SPEC-050, FR-CI-150, FR-SPEC-070, CON-SPEC-040, IF-SPEC-040, FR-INIT-280, INV-SPEC-120, FR-SKILL-470, IF-SPEC-050, FR-SKILL-700, FR-SKILL-710, FR-SKILL-720, FR-SKILL-750, FR-SKILL-790, FR-SKILL-810, INV-SPEC-150, INV-SPEC-160, INV-SPEC-170, INV-SPEC-180, INV-SPEC-065, INV-SPEC-230, FR-SKILL-1030, FR-SKILL-1040, FR-SKILL-755]
protects: [INV-SPEC-010, INV-SPEC-060, NFR-SPEC-020]
depends_on: []
interface: read, not called: the standard is what every rule of this repository is checked against, and the payload is copied into a target by the installer and read by the three suites that hold it to its counterpart here
```

The normative document on the specification format, and the starter files copied into a project that adopts the framework.

**Rationale.** One part because they answer the same question from two sides — what a specification is, and what a project starts with — and because a change to either is a change a stranger sees.

### E-090 — The gate

```yaml
status: built
carries: [ci, .github/workflows/srs.yml, .githooks, srs-dd/tools/srs_cli/ops/gate.py, srs-dd/tools/srs_cli/ops/checks.py, tools/ci_selftest.sh, tools/test_lib.sh, tests, specs/50-verification.md, ruff.toml]
requirements: [FR-ARCH-170, FR-CI-010, FR-CI-020, FR-CI-030, FR-CI-040, FR-CI-050, FR-CI-060, FR-CI-080, FR-CI-090, FR-CI-100, FR-CI-110, FR-CI-120, FR-CI-130, FR-GND-310, FR-GND-370, INV-SPEC-100, INV-SPEC-110, FR-CI-160, FR-GND-570, FR-ARCH-300, FR-CI-180, FR-CI-170, FR-CI-190, FR-CI-200, FR-CI-210, FR-CI-220, FR-CI-230, FR-CI-240, IF-CI-030, INV-SPEC-180, INV-CI-010, FR-CI-250, FR-CI-260, FR-CI-270, FR-CI-280, FR-CI-290]
protects: [INV-SPEC-100, INV-SPEC-110]
depends_on: [E-010, E-050, E-060]
interface: `srs-dd/spec gate [--staged] [--strict]`, which the hook and the pipelines call and whose exit code is the commit's verdict, and `srs-dd/spec checks`, which runs every check the verification document registers
decisions: [ADR-0037, ADR-0081, ADR-0083]
```

What makes the rules binding: the suites, the local pre-commit gate, this repository's pipeline and the templates a target installs.

**Rationale.** Depends on every checker it runs.
The templates live here rather than with the payload because what they contain is this part's business — which suites exist and in what order they run.

### E-130 — The architecture document

```yaml
status: built
carries: [srs-dd/tools/srs_cli/read/arch_doc.py]
requirements: [FR-ARCH-410, FR-ARCH-420, FR-ARCH-430, FR-ARCH-440, FR-ARCH-450, FR-ARCH-460, FR-ARCH-510, FR-ARCH-520, FR-ARCH-530, FR-ARCH-550, FR-ARCH-660, FR-ARCH-670, FR-ARCH-760, IF-SPEC-050, INV-SPEC-130, CON-ARCH-010, CON-SPEC-030, FR-INIT-280, INV-SPEC-090, NFR-SPEC-010, FR-ARCH-880, FR-ARCH-890, FR-ARCH-900, FR-ARCH-910, FR-ARCH-920]
protects: [CON-ARCH-010]
depends_on: [E-060]
interface: the operation `srs-dd/spec arch-doc [--html|--link]`, which prints the layer and writes nothing; and the module `srs_cli.read.arch_doc` — the `Document` the layer is read as, section by section, the `Drawing` each of its two graphs becomes, the `Page` the document is translated into and the two forms `ArchDoc` answers with — imported by the operation that prints them
decisions: [ADR-0052]
```

Projects the layer as a document a person reads, and as a page beside the specification's own.

**Rationale.** Split from the layer on 2026-10-07 (ADR-0052): the checker and this projection already had a one-way boundary — this imports `srs_arch` and nothing imports this — and while they were one part no rule could hold them to it. Proven on a fixture: the checker made to import the document drew no finding at all inside one part, and four the moment they were two.

### E-140 — The command

```yaml
status: built
carries: [srs-dd/spec, srs-dd/tools/srs_cli/ops/base, srs-dd/tools/srs_cli/__init__.py, srs-dd/tools/srs_cli/base/__init__.py, srs-dd/tools/srs_cli/read/__init__.py, srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/base/output.py, srs-dd/tools/srs_cli/base/registry.py, srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/base/tools.py, srs-dd/tools/srs_cli/ops/__init__.py, srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/arch_doc.py, srs-dd/tools/srs_cli/ops/check.py, srs-dd/tools/srs_cli/ops/cite.py, srs-dd/tools/srs_cli/ops/coverage.py, srs-dd/tools/srs_cli/ops/diff.py, srs-dd/tools/srs_cli/ops/graph.py, srs-dd/tools/srs_cli/ops/grounds.py, srs-dd/tools/srs_cli/ops/list.py, srs-dd/tools/srs_cli/ops/model.py, srs-dd/tools/srs_cli/ops/decisions.py, srs-dd/tools/srs_cli/ops/page.py, srs-dd/tools/srs_cli/ops/questions.py, srs-dd/tools/srs_cli/ops/show.py, srs-dd/tools/srs_cli/ops/summary.py, srs-dd/tools/srs_cli/ops/vocabulary.py]
requirements: [FR-DB-010, FR-DB-020, FR-DB-030, FR-DB-040, FR-DB-050, FR-DB-060, FR-DB-070, FR-DB-080, FR-DB-100, IF-DB-010, IF-DB-020, IF-DB-030, INV-DB-010, INV-DB-020, NFR-DB-010, INV-SPEC-220, IF-DB-040, IF-DB-050, IF-DB-060]
protects: [IF-DB-010, IF-DB-020, IF-DB-030]
depends_on: [E-010, E-020, E-030, E-040, E-050, E-060, E-090, E-110, E-130]
interface: one executable, `srs-dd/spec <operation> [arguments]`, with the exit codes `IF-DB-010` publishes and a machine-readable form of every answer; entered by a module through `srs_cli.base.surface` — the published type `Operation` and the declaration `operation` that gives it, the `Answer` and the `reported` that makes one of a reading's report — and, for the one operation that has to put something in front of the person before its answer exists, through the writing's own `say` and `ask` (`ADR-0095`); reached by a path rather than by a name on `PATH`
decisions: [ADR-0066, ADR-0067, ADR-0071, ADR-0075, ADR-0076, ADR-0077, ADR-0078, ADR-0079, ADR-0080, ADR-0081, ADR-0082, ADR-0083, ADR-0096]
```

Turns a call into one operation and one exit code.

**Rationale.** Cut as its own part rather than added to the viewer because what it answers for is the surface and not the reading: the operations it performs are served today by four parts, and a part leaning on all four has no business also being one of them.
What an operation answers for stays with the part that answers for it today: this part holds the surface, and the answer is computed where it always was until the tool that computes it is here (ADR-0078).
