# Interfaces

`IF-*` — the surfaces other people's tooling binds to.
What is written here cannot change without breaking somebody's pipeline or somebody's agent.

### IF-CI-010 — Exit codes of the installer

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-010, FR-INIT-030]
refines: []
conflicts_with: []
code: [tools/srs_init.py]
tests: [tests/adopt-smoke.sh, tests/installer-smoke.sh]
created: 2026-08-07
```

The installer **shall** exit 0 on success, 1 on checker errors in the target or completion past adopt's point of no return, 2 when it refused before changing anything, and 3 when adoption rolled back and the target is unchanged.

**Rationale.** An agent installing unattended has only the exit code to decide whether to report success, retry with different answers, or stop and ask; collapsing "refused" and "rolled back" would lose that distinction.

### IF-CI-020 — Exit codes of the checker

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-120]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/spec-check.sh, tests/checker-rules.sh]
created: 2026-08-07
```

The checker **shall** exit 0 where it found no error and, under `--strict`, no warning either; 1 on errors — or on warnings under `--strict` — and 2 when it could not run at all: an unusable configuration, an unknown flag, no `specs/` directory, or no `srs_cli/read/parse.py` in the engine's package beside it.

**Rationale.** CI distinguishes "your specification is wrong" from "the checker never got as far as reading it": the second is not something a contributor's change to the specification can cause.

This read "exit 0 when it found nothing to report" while the checker had only errors to report, and it stopped being true the moment it gained anything milder: a warning is printed and the run still succeeds, which FR-CHK-070 has a fixture for.
Reporting and failing are two different acts, and holding them apart is the whole of the severity system — a rule lowered to a report is said out loud and fails nothing (FR-CHK-160), `--strict` is what promotes a warning to a failure (FR-CHK-120).
A statement that ties the exit code to whether anything was said describes neither.

### IF-SKILL-010 — The published entry point for an agent

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-040]
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md, README.md]
tests: []
created: 2026-08-07
```

The installation procedure for an agent **shall** remain reachable at the raw URL of `.claude/skills/srs-init/SKILL.md`, which the repository landing page carries together with the clone command.

**Rationale.** Handing an agent nothing but the repository URL is the framework's own distribution channel; the file is cited in released documentation, so renaming or moving it breaks installs already in the wild.

### IF-VIEW-010 — The model is published, not merely dumped

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-190]
depends_on: [IF-SPEC-010, INV-SPEC-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-08-17
```

Where the model is asked for as JSON, the viewer **shall** emit every requirement with the fields of its block and the reverse links computed for it.

**Rationale.** This is the one machine-readable thing the framework offers, and it was an implementation detail: something to pipe into `python -c` while debugging.
It stopped being that when things started binding to it.
Two suites parse it today, and one of them is the check that proves no requirement of this framework leaked into a target — the guard on CON-SPEC-020. A shape a gate depends on and no rule describes is a shape that can be changed by somebody who thinks they are tidying.

What is promised is the requirement and what surrounds it: the block's own fields, and the incoming links, which exist nowhere in the source files and are the reason to ask a tool rather than parse the markdown.
What is deliberately not promised is the rest of the object — the unreferenced files and their count, what outlived a cancellation, the list of documents.
Those are gathered for the page and change as it does, and a caller that pinned them would be pinning a rendering.

**The location went on 2026-11-29**, and it had been promised since this was written: the file a requirement was read from and the line it began at. A record of this specification is reached by its identifier, and a path handed out is a block edited by hand — the operations stop being the way in, and every rule they hold is bypassed without a trace. The file is still carried through the object the page renders, which is what keeps the page's own link and its filter by file, and it is stripped where the JSON is written; a caller that pinned those two keys is told so in the upgrade notes.

`IF-VIEW-020` keeps the file of a decision, and that is the asymmetry it should be: a decision is a file of its own and its name is that file, while a requirement is a record standing in a file among others, which the operations place and nobody else needs to know.

An `IF-*` in a new area rather than a `FR-VIEW-*`, because the type is the question: this is a surface somebody else's tooling binds to, and what binds to it does not care which command produced it.

It rests on the block format and on the rule that reverse links are computed, which is what it has to offer: the fields come from IF-SPEC-010, and the incoming links exist only because INV-SPEC-020 keeps them out of the files.

### IF-SPEC-010 — The requirement block is a stable format

```yaml
status: implemented
verification: I
derives_from: [NFR-SPEC-020]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py]
tests: []
created: 2026-08-07
```

A requirement **shall** be written as a level-three heading, a fenced `yaml` metadata block of flat keys with scalar or bracketed-list values, a statement, and an optional rationale — a shape a standard-library parser and a future external tool can both read, whose keys are declared either required or optional, a key it declares neither being no error.

**Rationale.** The format is deliberately poorer than YAML allows: nesting and multi-line values would make the files unreadable by the very line-oriented tools — grep, diff, review — that make a specification in git worth having.

### IF-SPEC-020 — A published rule name keeps its meaning

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-160]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-17
```

A rule name the checker has published **shall** keep its meaning: it is never renamed, and never given to a different rule.

**Rationale.** FR-CHK-160 lets a project say what a rule costs by writing its name — in `specs/srs-config.json` for the whole project, in a requirement's `exempt` field for one requirement.
That makes the names a vocabulary somebody else's files are written in, and nothing said so.
A rename breaks those files in the least helpful way available: the checker refuses to start, lists the names it does know, and says nothing about what the old one became.
A name quietly reused for a different rule is worse — everything keeps running and the exemption now excuses something nobody meant to excuse.

An interface rather than an invariant, unlike INV-SPEC-010 which makes the same promise about requirement identifiers.
An identifier is referred to;
a rule name is *depended on* by a file the framework then reads back, which is what the `IF-*` type is for.

Weaker than the same promise about metadata keys, and that is the point of writing it down.
A retired key has somewhere to go: the checker keeps a table of them and reports "`depends` became `depends_on` in 0.14.0" (FR-CHK-180).
A rule name has no such table, so the compatible move is the only move — add names, never move them.
Building that table is possible and is deliberately not asked for here: no rule has ever been renamed, and machinery for a case that has not arisen is what ART-040 forbids.

Verified by test, which is not obvious for a promise about the future.
What a suite can hold is the past: the names published so far, listed where a rename has to walk past them.
That catches the only way this is broken in practice — a name changed while tidying, with the project that depended on it somewhere else entirely.

The three classes of key are what make the format extensible.
Which keys are obligatory was until now an accident of validation — omit `verification` and the complaint was about its value being empty — and a key the checker does not know has always been tolerated rather than refused, which is what lets a later version of the framework add one without breaking a specification written against an earlier one.
Saying so out loud turns an emergent property into a promise: an addition is compatible, a removal is not.

### IF-GND-010 — The register record is a stable format

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [INV-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/grounds.md, srs-dd/tools/srs_cli/read/grounds.py]
tests: []
created: 2026-08-20
```

A register record **shall** be written as a level-three heading, a fenced `yaml` metadata block of flat keys with scalar or bracketed-list values, a statement, and an optional rationale, whose keys are declared either required or optional, a key it declares neither being no error.

**Rationale.** The same promise `IF-SPEC-010` makes for the requirement block, made separately because it is a separate format: an addition is compatible, a removal or a rename is not, and what lets a later version add a key is that an unknown one is tolerated rather than refused.

One statement over every kind of record in the register — hypothesis, bet, ideology, frame — rather than one per kind.
The obligation is that the rule is the same throughout, and splitting it would destroy exactly that claim, which is the reading `srs-dd/standard.md` gives for a list of exit codes.

The shape deliberately resembles the requirement block so that whoever has read `srs-dd/standard.md` recognises it.
Resemblance is not identity: neither format is obliged to track the other's edge cases, and a later reader who merges them would be inventing a coupling this subsystem was built to avoid (ADR-0015).

### IF-GND-020 — Exit codes of the grounds checker

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/grounds.py]
tests: [tests/grounds-rules.sh]
created: 2026-08-20
```

The grounds checker **shall** exit 0 where it found no error and, under `--strict`, no warning either; 1 on errors — or on warnings under `--strict` — and 2 when it could not run at all.

**Rationale.** A gate binds to these numbers, so they are an interface and not an implementation detail.
The three are one statement for the reason `IF-CI-020`'s are: what a caller relies on is that these are all of them.

Its own requirement rather than an extension of `IF-CI-010`.
That statement gives the installer four codes, and `srs-dd/standard.md` names an exit-code list as the case where splitting destroys the only claim a caller has.
A fifth code there would rewrite a promise every installed project already depends on, to describe a subsystem most of them do not have.

### IF-GND-030 — A published grounds rule name keeps its meaning

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-GND-010, FR-GND-110]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/grounds.py]
tests: [tests/grounds-rules.sh]
created: 2026-08-20
```

A rule name the grounds checker has published **shall** keep its meaning:
it is never renamed, and never given to a different rule.

**Rationale.** The names are what a project writes in its own configuration to say what a rule costs, so they are a vocabulary somebody else's files are written in.
`IF-SPEC-020` makes this promise for the specification checker and explains why the compatible move is the only move: a rename breaks those files in the least helpful way available, and a name quietly reused for a different rule is worse, because everything keeps running while the exemption now excuses something nobody meant to excuse.

### IF-ARCH-010 — The element record is a stable format

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/arch.md]
tests: []
created: 2026-09-02
```

An element record **shall** be written as a level-three heading, a fenced `yaml` metadata block of flat keys with scalar or bracketed-list values, a statement, and an optional rationale, whose keys are added over time but never renamed or removed once published.

**Rationale.** The shape deliberately resembles a requirement and a register record, so that whoever has read one standard can read this one.
It is not the same format, and none of the three is obliged to follow another's edge cases — the promise here is only that a layer written against an earlier version keeps parsing.
A key may be added because a later version will want one; a rename has no such escape, which is why it does not happen.

### IF-ARCH-020 — Exit codes of the architecture checker

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-rules.sh]
created: 2026-09-02
```

The architecture checker **shall** exit `0` when it found nothing to report, `1` when it reported an error or, under `--strict`, a warning, and `2` when it could not read what it was asked to read.

**Rationale.** A pipeline branches on the number, not on the prose, and the three cases differ in what the reader has to do: nothing, fix the layer, fix the setup.
The same three the specification checker and the grounds checker already publish.

### IF-ARCH-030 — A published architecture rule name keeps its meaning

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-010, FR-ARCH-090]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-rules.sh]
created: 2026-09-02
```

A rule name the architecture checker has published **shall** keep its meaning: it is never renamed, and never given to a different rule.

**Rationale.** `FR-ARCH-090` lets a project write those names into its own configuration, which makes them a vocabulary somebody else's file is written in.
A rename breaks that file in the least helpful way available — the checker refuses to start and says nothing about what the old name became — and a name quietly reused for another rule is worse, because everything keeps running while the exemption now excuses something nobody meant.

### IF-ARCH-040 — The edges file is a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-260]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-rules.sh]
created: 2026-09-17
```

`arch/edges.json` **shall** be a JSON list of objects whose `from` and `to` name repository-relative file paths and whose optional `via` is text the checker prints back unread, with keys added over time but never renamed or removed once published.

**Rationale.** The file is written by a tool the framework will never see — a project's own extractor, in whatever language the project is — and a shape somebody else's tooling writes against is an interface whether or not it was meant as one; `IF-VIEW-010` made the same argument for the model the viewer publishes.
JSON because the standard library reads it and a line format with free text in it does not survive a space in the text.
File paths because the checker resolves them and the extractor then knows nothing about elements; a value that is an element identifier is refused when the file is read, with the reason, since a list of parts depending on parts is the declared model and has a field of its own.
`via` is where the extractor says what it saw — a symbol, a line — and it is printed, not parsed, so that no project has to agree with another about what evidence looks like.

### IF-ARCH-050 — The move record is a stable format

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/arch.md, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-rules.sh, tests/standard-vocabulary.sh]
created: 2026-10-04
```

A move record **shall** be written as a level-three heading carrying an `M-<NNN>` identifier, a fenced `yaml` metadata block whose keys are `status`, `from`, `to`, `moves` and `adr`, a statement and an optional rationale, with keys added over time but never renamed or removed once published.

**Rationale.** The second kind of record this layer holds, and the reason it is a record rather than a field on an element is that a redraw outlives the commit it starts in: it is agreed once, carried out over several changes, and read by whoever arrives in the middle of it.
A field on the element could not say that — it would belong to one of the two parts, and a move belongs to the pair.
The kind is told by the identifier's prefix, so a project keeps its moves in whatever file it likes, the way elements are not tied to a filename either.
The shape deliberately repeats the element's (`IF-ARCH-010`), down to the promise that keys are added and never renamed, because whoever has read one record of this layer has read all of them.
`adr` is a key and not a sentence of prose: the layer records that the cut is changing, the decision records why, and a move with nothing to point at is the redraw whose reasons were lost — the case this layer exists to prevent.
Authored beside `FR-ARCH-350`, and on purpose the other half of it: the difference between the designed cut and the built one is computed, and what somebody agreed to do about it is written down.

### IF-SPEC-030 — A decision's head is a stable format

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/parse.py, srs-dd/tools/srs_cli/read/view_model.py, srs-dd/standard.md, specs/adr/template.md]
tests: [tests/view-smoke.sh, tests/standard-sections.sh]
created: 2026-09-20
```

A decision **shall** be a markdown file under `adr/` whose first heading is `# ADR-NNNN — <title>`, preceded by nothing but an optional front matter between two `---` lines and blank lines, whose status is the front matter's `status` key or a `- **Status:**` line among the first lines after the heading, and whose related requirements, where it carries them, are the identifiers in the front matter's `related_requirements` key or on a `- **Related requirements:**` line among those same lines, whichever the file carries.

**Rationale.** The viewer cites a decision from its head (`FR-VIEW-330`) and read the head in the one shape the shipped template has — heading on the first line, status as a bullet.
The first project to write its decisions in its own language opened each with a front matter, `status: принято` above the heading, and `--cite ADR-0019` answered "no decision" for a file that was one.
Nothing said which shapes a decision may take, so the reader's shape was the rule by accident; this says it.
A front matter is the commonest way a markdown file carries its own keys, and a status is what such a file puts there, so both are read; the bullet keeps working because the template ships it.
The status is cited as written, because it is the project's word for its own decision and the citation quotes, never translates.
A file under `adr/` without the heading is not a decision, which is what an index and a template under `adr/` need to be.

**The field that names the requirements, defined and not demanded.** Measured on 2026-10-23 over this repository and the six projects installed from it: 381 records, of which 352 carry a `- **Related requirements:**` line — one each, no more than four lines below the heading — and not one identifier on any of them fails to resolve.
Read from the front matter as well as from the bullet, for the reason the status is: a project whose records open with a front matter writes its keys there and no bullet at all, and 23 of those 381 records are that project's.
Reading only the bullet would have left the field unusable by exactly the practice that made this requirement necessary.
So the field was a convention of the shipped template that nothing declared, and it was already being read as authoritative: `FR-ARCH-210`'s rationale weighs requirements by it as the stricter of two readings.
Declared as what the field is rather than as a line a record must carry, because the standard is replaced whole by every upgrade: an obligation to carry the line would take conformance away from every installed project whose decisions have none, on the day it upgrades, and a decision that names no requirement is an ordinary decision.
A record carrying neither names no requirement to a tool, whatever its prose says, and that is also what keeps an identifier a record uses as an example out of every reading — `ADR-0016` and `ADR-0019` each carry one in their prose.
The link is stored at this end alone (`INV-SPEC-020`): no requirement's block gains a field, and what names a requirement is computed from the records, the way the architecture layer computes what answers for one (`INV-ARCH-030`).
What the clause is for is what reads it next — a checker rule resolving the identifiers, a viewer printing the decisions behind a requirement — and neither exists yet: this is what they may rely on instead of inferring it, which is the whole reason this requirement was written.
`tests/view-smoke.sh` asserts what the viewer reads, the heading and the status, so the new clause is held where it is stated: `tests/standard-sections.sh` keeps the standard's own words, as it does for a section the standard is the only home of a rule in.

### IF-SPEC-040 — An area's name joins its words with an underscore

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/parse.py, srs-dd/tools/srs_cli/read/check.py, tools/srs_init.py, srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/rewrite.py]
tests: [tests/checker-rules.sh, tests/dates-smoke.sh, tests/installer-smoke.sh, tests/rewrite-prose-smoke.sh, tests/view-smoke.sh]
created: 2026-09-29
```

An area's name **shall** be read by one grammar — uppercase letters and digits, beginning with a letter, its words joined by single underscores, `[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*` — in the configuration and in the middle segment of every identifier a tool reads.

**Rationale.** A name of two words — `MAP_ILAND`, `SPACE_SHIP` — could not be written: the grammar was one run of letters and digits, and a hyphen, which would have joined them, is what separates an identifier's segments, which every tool that splits an identifier relies on.
The underscore is single and stands between words, so that `MAP_`, `_MAP` and `MAP__ILAND` are not names and two areas cannot differ by a character nobody sees.
One grammar, because it was written out seven times across four tools, and a name one of them refused was a requirement gone quiet: the heading net read `### FR-MAP_ILAND-010` as prose and the annotation grammar read an annotation naming it as nothing, with no error from either.
A name says nothing of a hierarchy.
An area grouped under another for a reader goes into a folder (`FR-CHK-260`), because the name is inside every identifier and an identifier is never renamed (`INV-SPEC-010`): a parent written into the name is a regrouping nobody can make afterwards.

### IF-ARCH-060 — The forbidden-dependency list is a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-05
```

A forbidden dependency **shall** be written in the layer's configuration under `forbidden` as a JSON list of objects whose `from` and `to` each name an element or `*`, and whose `why` is the sentence the finding prints, with keys added over time but never renamed or removed once published.

**Rationale.** The project writes this, so its shape is an interface whether or not it was meant as one, the argument `IF-ARCH-040` makes for the edges file.
In the configuration and not in a record, because a forbidden edge is policy about two parts and a key on one of them would be the link written twice that `INV-ARCH-010` exists to prevent.
`*` on one side is what makes the common intents sayable — nothing may lean on this part, this part may lean on nothing — and `why` is required because a rule whose failure cannot say what it protects is a rule somebody deletes.

### IF-SPEC-050 — The published pages are one set of names

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/arch_doc.py, srs-dd/tools/srs_cli/read/grounds.py]
tests: [tests/standard-vocabulary.sh]
created: 2026-10-06
```

Where the framework's pages are published together, they **shall** be named by one set — `index.html` for the specification, `arch.html` for the architecture document, `grounds.html` for the grounds dashboard — side by side in one directory.

**Rationale.** Three names and one requirement, because what a reader and a pipeline rely on is that these are all of them, and splitting would destroy exactly that claim — the exception *How to phrase* makes for a list of exit codes.
They are an interface and not an implementation detail: `INV-SPEC-130` links by them, a pipeline writes by them and a reader bookmarks them, so a name that moved would break all three at once.
Side by side in one directory, because a page that links its siblings by a bare name can only find them beside it.

### IF-ARCH-070 — The order of parts is a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-06
```

An order of parts **shall** be written in the layer's configuration under `layers` as a JSON list of groups, each a list of element identifiers, from the group that may lean on every other to the group that may lean on none, with groups added over time and the direction never reversed once published.

**Rationale.** The project writes this, so its shape is an interface whether or not it was meant as one, the argument `IF-ARCH-040` makes for the edges file.
A list of lists and not a key on each element, because a level is a statement about the cut as a whole and a key on one part would be the same policy written in as many places as there are parts — the reason `IF-ARCH-060` keeps a forbidden pair out of the records.
The direction is the one thing here that can never move: a reversed reading would turn every finding into its opposite without changing a character of the file, so it is fixed at the top of the list — what may lean on everything — and said in the standard in those words.
In the configuration a key the checker does not know is passed over, so a project that writes `layers` keeps working on a checker older than this requirement, and reads its first findings on the day it upgrades.

### IF-ARCH-080 — The list of imports forbidden to a part is a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-06
```

An import a part may not have **shall** be written in the layer's configuration under `forbidden_imports` as a JSON list of objects whose `in` names an element, whose `module` is the top-level module name as the code writes it, and whose `why` is the sentence the finding prints, with keys added over time but never renamed or removed once published.

**Renamed on 2026-10-07, before it was built**, with the narrowing `FR-ARCH-610` records: the key and the entry say import and module because that is what is read.

**Rationale.** The shape follows `IF-ARCH-060` entry for entry — two ends and a sentence — because it is the same kind of policy with the far end outside the system, and a project that has written one can write the other without reading anything.
`module` is the top-level module name and nothing else: a pattern, a path or a dotted name inside a package would each need a reading of its own, and the names a file imports are what the checker already has (`FR-ARCH-200`, `FR-ARCH-490`).

### IF-ARCH-090 — The allow-list of a part is a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-07
```

The parts that may reach a part **shall** be written in the layer's configuration under `only` as a JSON list of objects whose `to` names an element, whose `from` is a non-empty list of element identifiers, and whose `why` is the sentence the finding prints, with keys added over time but never renamed or removed once published.

**Rationale.** The project writes this, so its shape is an interface whether or not it was meant as one, the argument `IF-ARCH-040` makes for the edges file.
The shape follows `IF-ARCH-060` — two ends and a sentence — with the near end a list, which is the whole difference between a prohibition and an allow-list.
No wildcard on either side: `*` in `to` would make every part reachable only from the named few, which is a statement about the whole cut and belongs to the order, and `*` in `from` would permit everything, which is the absence of a policy rather than one.

### IF-ARCH-100 — The facts about units are a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-07
```

Facts about a project's units **shall** be written in `arch/units.json` as a JSON object whose `taken` is the date they were read, `source` the text saying where from, `units` the list of unit names, `links` the pairs of names standing for one unit reaching another, and `life` the number of days the producer says they stay true, with keys added over time but never renamed or removed once published.

**Rationale.** The project writes this, so its shape is an interface whether or not it was meant as one, the argument `IF-ARCH-040` makes for the edges file.
Names and not identifiers of this layer: the file speaks the project's own vocabulary, which is what lets one project produce it from deployment descriptors in another repository, another from its pipeline, a third from traces and a fourth by hand — the framework reads one format and learns no technology.
`taken` and `source` are required because a fact whose age and origin are unknown cannot be weighed against a model, and `life` is optional because a project may have no idea how fast its own answer rots — that admission is better recorded than guessed at.
`links` is optional: a project may know what it runs long before it knows what talks to what.

### IF-ARCH-110 — The shape record is a stable format

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/arch.md, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-rules.sh, tests/standard-vocabulary.sh]
created: 2026-10-13
```

A shape record **shall** be written as a level-three heading carrying an `S-<NNN>` identifier, a fenced `yaml` metadata block whose keys are `status`, `inside`, `requirements`, `names`, `shape`, `owns` and `holds`, a statement and an optional rationale, with keys added over time but never renamed or removed once published.

**Rationale.** The finest grain this layer had was a path: `carries` names files and directories, and `INV-ARCH-020` resolves a file to a part by the specificity of its path.
Everything below a path — a type, the state it owns, the operations anything of its kind answers to, what is composed of what — had nowhere to go, so a question about the form inside one part met a layer with nothing to say and every rule green.
A nested element does not reach it either: an element's carriers are paths too.

A second kind of record rather than a key on the element, because `IF-ARCH-050` already set that precedent in this layer and because the two kinds answer different questions: a part is what the code is divided into, a shape is what one part is made of.

The keys, each for its own reason.
`inside` is the one part the shape belongs to, and the join points up exactly as the element's points at requirements.
`requirements` is the obligations the shape answers for, and it is the key the design is built from: a form is designed from what its part carries, never read off the code.
`owns` is the state the shape owns, which is checked at once and without reading anything: two owners of one state is one field answering two questions whose owners differ.
`holds` is what the shape is composed of.
`names` and `shape` are the symbols the form is and the operations it answers to, by the names the code uses; nothing reads them until the project supplies facts about its symbols, which is the position `interface` held before `FR-ARCH-490` existed.
`status` takes the same four an element takes, and `proposed` is what the whole grain exists for: a form that is designed and not yet written.

### IF-ARCH-120 — The facts about symbols are a stable format

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-14
```

Facts about a project's symbols **shall** be written in `arch/symbols.json` as a JSON object whose `taken` is the date they were read, `source` the text saying where from, `symbols` the list of objects naming a symbol, its `kind` as `type`, `operation` or `state`, the path declaring it and the operations a type of its own declares, `entries` the list of objects standing for a path reaching a symbol by a name, and `life` the number of days the producer says they stay true, with keys added over time but never renamed or removed once published.

**Rationale.** The argument `IF-ARCH-100` makes for the units and `IF-ARCH-040` for the edges, one grain down: the project writes this file, so its shape is an interface whether or not it was meant as one.
`kind` is the layer's own three words rather than a language's, because a shape record names types, operations and state, and a file speaking Swift, Kotlin or Go has its own word for each of them — a format that said `class` would be readable by one language's producer and a translation for everybody else.
`taken` and `source` are required and `life` optional for the reason `IF-ARCH-100` gives: facts whose age and origin are unknown cannot be weighed against a model, and a producer may have no idea how long they hold.
`entries` is separate from `symbols` because a declaration and a crossing are different facts about the same name, and a project can produce the first long before it can produce the second.

### IF-VIEW-020 — The model carries the decisions as well

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-VIEW-010, IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py]
tests: [tests/view-smoke.sh]
created: 2026-10-24
```

Where the model is asked for as JSON, the viewer **shall** emit every decision the specification holds — its identifier, its title, the file it is written in, its status, and the requirements its related-requirements field names.

**Rationale.** `IF-VIEW-010` promises the requirements and deliberately promises nothing else, and the architecture checker — which reads the model through this very command (`FR-ARCH-010`) — was resolving a decision against the model's list of documents, by the name of its file.
A rule bound to a part of a rendering that was promised to nobody, and bound to it by the one thing `IF-SPEC-030` says is not a decision's identity.
Measured on 2026-10-23 over six projects installed from this framework: 378 decision records, of which 252 in three projects are named without their identifier at all, so that resolution found none of them, and one project had bent the values in its layer to bare numbers to make the names match.

So the identity is published where the identity is read: the head and the field, which `IF-SPEC-030` already defines — never the record's prose, which is a document for a person and not an interface.
Computed once, by the reader that already computes it (`ADR-0064`), and read from here by the page (`FR-VIEW-425`), by the architecture layer (`FR-ARCH-870`) and by anybody's script.

The file is promised here and is not promised by `IF-VIEW-010`, and that asymmetry is the point rather than an oversight: a decision is a file, so the file is its name, while a requirement is a record standing in a file among others, which the operations place and nobody else has to know.

### IF-DB-010 — Exit codes of the command

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/ops/base/voice.py, srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/cli-smoke.sh, tests/engine/test_command.py]
created: 2026-10-26
```

The command **shall** exit 0 where the operation it ran found nothing to report, 1 where it reported an error or, under `--strict`, a warning, and 2 where it could not run at all.

**Rationale.** A gate branches on the number and not on the prose, so this is an interface and not a detail.
The three numbers are one statement because what a caller relies on is that these are all of them.
They are deliberately the same three `IF-CI-020`, `IF-GND-020` and `IF-ARCH-020` already publish, so nothing bound to those has to change when the operations move behind one command, and an unknown operation falls under the third, as an unknown flag does today.
The installer's four codes stay the installer's: it lives under `tools/`, which `FR-DB-020` leaves outside the set.

### IF-DB-020 — Every operation answers machine-readably

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/base/command.py, srs-dd/tools/srs_cli/ops/base/voice.py]
tests: [tests/cli-smoke.sh, tests/engine/test_command.py, tests/engine/test_operation.py]
created: 2026-10-26
```

The command **shall** offer the answer of every operation it performs as JSON.

**Rationale.** Today one operation has a machine-readable form by accident of history and the rest are terminal text, so anything built on the tooling parses printed output or does without.
This promises availability and not shape: what the model's JSON contains stays `IF-VIEW-010`'s and `IF-VIEW-020`'s, and this statement does not restate either.

### IF-DB-030 — An operation is a class the declaration gives the published type

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/surface.py]
tests: [tests/cli-smoke.sh, tests/engine/test_operation.py]
created: 2026-10-26
```

An operation **shall** be a class carrying the abstract type the command publishes, given by the declaration a module writes above it rather than by an ancestor the module names, and performed without being constructed.

**Rationale.** A contract written as text a module fills in is one every module fills in slightly differently, and the first wrong spelling is found at run time by whoever was running something else.
An abstract type carries the three members — the operation's name, the arguments it accepts and the call that produces its answer — and carrying that type is what makes those members the module's obligation rather than a convention: `FR-DB-100` is the refusal, and it happens as the declaration runs.
The declaration gives the type rather than the module naming it, so a module holds no ancestry at all: there is no base list to forget, to reorder or to edit into something else, and nothing in a module becomes an operation because it happened to inherit something.
The arguments are declared by filling the operation's own parser, which is the argument parser of the standard library, so that what a call may contain, the usage it prints and the refusal of a bad call are that parser's and not this engine's; an operation that accepts nothing declares nothing and inherits the published type's own.
It is also the one name a module enters the command by, which is what the part's interface states and what the architecture layer compares with the code.

**Constructed by nobody, since 2026-10-29.** The statement said *object*, and until that date it was one: the declaration registered a plain class as a virtual subclass of the type and the loader built one of each.
No operation has ever had state or an `__init__` — the state of a run lives in the objects the operation makes for it — so the instance answered for nothing, and the virtual registration meant the abstract type validated nothing either, since the one point at which `abc` enforces an abstract member is construction.
What the declaration gives is a real ancestor now, so the validation the type carries runs as the declaration does, and the two members are the class's own calls (`ADR-0086`).
What it does not give is an ancestry the module writes: that spelling was weighed and refused, and the reason is in the decision.
A family of operations may share a reading through a base of its own — a plain class nothing declared, which is therefore no operation and answers for none of the members, and which is how the loader tells a family's base from its leaves.

### IF-SPEC-060 — An area is declared as an object of its own settings

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py, tools/srs_init.py]
tests: [tests/checker-rules.sh]
created: 2026-11-10
```

An area **shall** be declared under its name as an object of that area's own settings, one of which is the sentence saying what the area holds.

**Rationale.** An area is ten bare strings today, and what each one is for is written nowhere: the only per-area prose in the project is the `# ` heading of the area's first file, which exists in three inconsistent spellings and one stale instance, and which the engine cannot read at all before that first file exists.
A sentence per area is what lets a tool answer what an area holds, and what lets the first requirement of an area be written without a person deciding on the spot what the area was for.
The object rather than a name beside a sentence: an area will carry more than a description — the folder its files are grouped in, whatever the engine comes to need — and each of those is a key of the same object instead of another parallel list to keep in step.
The name stays the key, which is what the grammar of `IF-SPEC-040` is about and what makes two declarations of one area impossible to write.

### IF-SPEC-070 — An open question is a record of the same shape as a requirement

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-16
```

An open question **shall** be written as a level-two heading of the form `Q-NNN — <title>`, a fenced `yaml` metadata block of flat keys with scalar or bracketed-list values whose keys are declared either required or optional, what is being asked, and the decision it needs.

**Rationale.** An open question is prose under a heading today, with everything a tool would want to know about it in bolded lead-ins a person wrote — when it was found, what it is about, what decision it needs — and nothing reads any of it: the document is one of the three the checker skips. So a question cannot be written, read, closed or counted by the engine, and every one of those acts is somebody editing the file.

**The same shape, so the same engine serves it.** The block form every reading of a record is projected through is one, and a kind of record that invents its own is a second mechanism to maintain, a second parser to write and a second thing to teach. `status` and `created` are required of a question as they are of a requirement; `about` is to a question what `depends_on` is to a requirement, the records it is a question about; `settled_by` is its `superseded_by`, and what it names is how the question stopped being one.

The heading is at the second level because that is the level the document already keeps its questions at, and a question is not inside a section the way a requirement is inside its type's file. The identifier carries no area, as a decision's and an element's do not: a question may be about several areas or about none, and whichever it is about is in `about`.

### IF-CI-030 — Where a check does its work

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-240]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/checks.py]
tests: [tests/checks-smoke.sh]
created: 2026-11-27
```

The command **shall** name in the environment of every check it runs, as `SRS_DD_WORK`, a directory that exists, is empty and belongs to that check alone.

**Rationale.** Two checks running at once collide wherever both write the same path, and this repository's own checks hold 513 distinct paths under `/tmp`, eleven of them shared by between two and nine checks. The place is handed down rather than invented by the check, because a name a check derives from its own process or from the clock is one nobody can clean up and nobody can find after a failure, while the runner knows what it started and can give each one a place and take it away again. The spelling stands in the statement rather than in a decision because a check written by somebody else in their own project is what reads this name, which makes it an interface and not an implementation.

### IF-DB-040 — A write waits a bounded time for the record on its standard input

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/said.py, srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/base/command.py]
tests: [tests/input-wait.sh]
created: 2026-12-08
```

Where an operation takes the record it writes on the standard input, that stream is not a terminal and the command runs on a POSIX system, the command **shall** refuse the call once ten seconds — or the number of seconds `SRS_DD_INPUT_WAIT` names, where the environment names it — have passed with nothing written to the stream.

**Rationale.** The refusal was already written and unreachable: the six operations that take a record on the standard input read it before they resolve anything, and a stream nobody closes is one they wait on for as long as it stays open — measured at nineteen hours and forty-five minutes inside one run.
Reading cannot tell an empty stream from one not yet closed, so the answer has to come from something other than the read.

The limit is on the first character and not on the whole record: once anything has been written a writer exists, and how long it then takes to finish is its business.
A producer that streams for four seconds is ordinary, and refusing it would be worse than the wait this requirement ends.

Ten seconds, because the limit can only elapse where nothing at all has arrived: a heredoc and a file deliver their first character in hundredths of a second, so the only caller it can reach is a program that goes silent before writing, and ten seconds is a wide margin for that.
The environment names another number so that a check can exercise the refusal without standing for the whole of it.

A terminal is excluded because silence from one is a person thinking, and a POSIX system because the stream cannot be watched on Windows, where the call waits as it did before.

### IF-DB-050 — A terminal is told that the record is being read from it

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-DB-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/said.py, srs-dd/tools/srs_cli/base/output.py]
tests: [tests/input-wait.sh]
created: 2026-12-08
```

Where an operation takes the record it writes on the standard input and that stream is a terminal, the command **shall** say on its error stream that it is reading the record and how to end it, before it reads.

**Rationale.** A terminal is the one stream waited on without a limit, since silence from one is a person thinking rather than a stream nobody will close.
What is left there is the appearance: a command that prints nothing and waits looks like a command that is working, and the person has no way to tell whether it wants something from them.
One line costs nothing and is the whole of what they need, and it goes on the error stream because the answer belongs to the record.

### IF-DB-060 — A standard input a record cannot be taken from is refused rather than crashed

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/said.py, srs-dd/tools/srs_cli/base/surface.py, srs-dd/tools/srs_cli/base/command.py]
tests: [tests/input-wait.sh]
created: 2026-12-08
```

Where an operation takes the record it writes on the standard input and that stream is absent, holds bytes that are no text, or is to be waited on for a time that is no number of seconds, the command **shall** refuse the call and say which of the three it was.

**Rationale.** The first two already happen and both answer with a traceback and the code of a command that broke: a call whose descriptor is closed outright reaches `AttributeError: 'NoneType' object has no attribute 'read'`, and one whose record carries a byte that is no text reaches `UnicodeDecodeError`.
Neither is a fault of the caller's they can read, and a traceback is the one answer this command gives nowhere else.

The third is the wait `IF-DB-040` lets the environment name, and it is here rather than there because what it has in common with the other two is the answer: nothing can be taken from the stream.
A value nobody can read as a number of seconds, silently replaced by the one the engine carries, is a check that waits ten seconds for every refusal it exercises and says nothing about why.

The three stay in one statement because a caller relies on the set rather than on any of them: these are the ways a record cannot be taken from that stream, and splitting them would leave three records none of which says that they are all of them.
