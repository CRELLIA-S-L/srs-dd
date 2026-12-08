# Forms

What the parts are made of inside.
The format is `srs-dd/arch.md`; the map is generated into `90-map.md`.

### S-010 — The model the viewer publishes

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-040, FR-VIEW-210, FR-VIEW-310, FR-VIEW-390, IF-VIEW-010, IF-VIEW-020, INV-SPEC-090]
names: [Model, by_id, INCOMING_LABEL]
owns: [INCOMING_LABEL]
holds: [S-040, S-050]
```

One reading of the specification as data: every requirement with its fields, the links computed backwards, what outlived a cancellation, what no requirement names, and the decisions.

**Rationale.** The three readers — the command, the page and both layers through `--json` — cross this form and nothing else, which is the boundary `IF-VIEW-010` publishes.
It holds `S-040` because the documents that state no requirement are a key of the model rather than a second reading beside it, and `S-050` for the same reason since `IF-VIEW-020`: a reader that resolved decisions for itself would be the second reader of a format with one.

### S-020 — A query over the model

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-220]
names: []
```

What a set of filters selects from the model, over the metadata a requirement carries and over the words it is written in.

**Rationale.** A form of its own because it is the one place that decides what a filter means; a caller that narrows the list itself is how two readers come to disagree about the same words.
It names no symbol of its own: the question is asked of the reading it narrows, so it is `Model`'s to answer and the form is where that decision is read (ADR-0090).

### S-030 — What a path and a line answer for

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-020, FR-VIEW-300]
names: [Carried]
```

The specification read from the other end: the obligations a file carries, and the obligations of the narrowest annotated region holding a line.

**Rationale.** Separate from the model because it reads the files themselves rather than the model — the annotations in the code are its source, and the model never holds them.

### S-040 — The prose beside the requirements

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-260, FR-VIEW-270, FR-VIEW-280]
names: [Prose, PROSE_EXCLUDED, PROSE_EXPECTED]
owns: [PROSE_EXCLUDED, PROSE_EXPECTED]
```

The documents in `specs/` that state no requirement: which of them a reader is offered, which a search reaches, and what a search left out.

**Rationale.** Which documents are prose and which are the specification's own machinery is one decision, and it is the state this form owns: a second list of exclusions somewhere else is a search that reads the matrix.

### S-050 — A decision read from its own file

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-330, FR-VIEW-420, IF-SPEC-030, IF-VIEW-020]
names: [Decisions, RE_ADR_ID]
```

A decision as the head its file carries, so it can be cited by its identifier like a requirement, and which decisions name a given requirement.

**Rationale.** The head of a decision is a format `IF-SPEC-030` publishes, and this form reads it rather than matching it: the shape moved to `S-090` when the checker became its second reader (`ADR-0064`), and what is left here is the index the citation answers from.
The architecture layer reads this index too, through `--json` (`IF-VIEW-020`), and resolves nothing of its own.
Which decisions name a requirement is computed here rather than stored anywhere, because the link is written at the decision's end alone (`INV-SPEC-020`), and the form that reads the head is where that computation has its data.

### S-300 — A question read from the document it was written in

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-500]
names: [Questions]
shape: [index]
```

An open question read into the form a requirement is published in: what it asks, the paragraph saying what has to be decided, and the records its links name — the archive among the documents it reads, because a question moved out of the way keeps its number and keeps resolving.

**Rationale.** A form of its own for the reason `S-050` is one: it reads a file no requirement is read out of, so it goes looking rather than judging what the model parsed, and it is opened when a question is asked for rather than when the specification is read.
Beside that form and not inside it: the two kinds of record are read from different documents by different headings, and what they share — the shape every record is printed in — is `S-120` and the block that prints it, which neither of them owns.

### S-060 — A revision of the specification and its baselines

```yaml
status: built
inside: E-110
requirements: [FR-VIEW-050, FR-VIEW-100, FR-VIEW-120, INV-SPEC-040]
names: [Revision, Baselines, Difference, BASELINE_LOG, DIFF_FIELDS, RE_LOGGED_VERSION, VERSION_PARTS]
owns: [BASELINE_LOG, DIFF_FIELDS]
holds: [S-070]
```

The specification as it stood at a revision, which revisions the log calls baselines, and what differs between two of them.

**Rationale.** Which fields count as a difference, and that a statement differs by its words rather than by where its lines end, is one decision used by the command, the page and the baseline row.
It holds `S-070` because every revision it reads goes out through that one call and no other.

### S-070 — Reading without writing

```yaml
status: built
inside: E-110
requirements: [CON-SPEC-030, FR-VIEW-080]
names: [Git, ViewError]
```

The one way out of this part to git, which reads and never commits, tags or pushes, and the error a failed read raises.

**Rationale.** A boundary somebody could cross without noticing: a second call to git anywhere in the part is the moment a reading command starts writing history, and the form is where that is visible.

### S-080 — The module as a file the framework ships

```yaml
status: built
inside: E-110
requirements: [FR-INIT-280, NFR-SPEC-010]
```

What the file must carry whatever it does: the notice naming whose the text is, and an import list a target's Python can satisfy on its own.

**Rationale.** These two obligations are about no symbol in the part, and a form holding nothing but them is where they are read; without it they are the two the closure rule reports forever.
No `names`: what carries them is the header and the import list, which are not symbols.

### S-090 — The record as it is written

```yaml
status: built
inside: E-010
requirements: [FR-CHK-110, IF-SPEC-010, IF-SPEC-030, IF-SPEC-040, INV-SPEC-080]
names: [Entry, parse_entries, split_fields, fence_len, closer_len, skip_fence, NUMBER, AREA, RE_NUMBER_TAIL, RE_ANY_HEADING, RE_FENCE, RE_FENCE_OPEN, RE_FENCE_CLOSE, RE_FENCE_BARE, decision_head, RE_DECISION_HEADING, RE_DECISION_STATUS, RE_DECISION_RELATED, DECISION_HEAD_LINES]
owns: [NUMBER, AREA, RE_DECISION_HEADING, RE_DECISION_STATUS, RE_DECISION_RELATED, DECISION_HEAD_LINES]
```

A heading, a fenced block of fields and the prose after it, read off the text of a file and nothing more — and the head of a decision, which is a record shape of its own.

**Rationale.** The one form of this part that both layers and four other commands go through, which is why it is a file of its own rather than a function inside the checker; the grammar of a number and of an area name live here because every record of every layer is matched against them.
The head of a decision joined it when a second tool had to read it (`ADR-0064`): the viewer's model matched it and the checker could not import that model without reversing the order of the parts.

### S-100 — The order identifiers are read in

```yaml
status: built
inside: E-010
requirements: [INV-SPEC-090]
names: [id_key]
```

One identifier turned into what sorts it: its prefix, then its number compared as a number.

**Rationale.** A form of one function, because the alternative is each tool sorting its own way and `1000` landing after `100` in some listings and not others; it is named by every tool of the framework and owns nothing.

### S-110 — The vocabulary, and what a rule costs

```yaml
status: built
inside: E-010
requirements: [FR-CHK-090, FR-CHK-100, FR-CHK-160, FR-CHK-300, FR-SPEC-170, IF-SPEC-020, IF-SPEC-060, IF-SPEC-070, INV-SPEC-010, INV-SPEC-170]
names: [Configuration, ConfigurationError, Area, Findings, DEFAULTS, DEFAULT_AREAS, FORMAT_KEYS, TYPES, STATUSES, CANCELLED, REALIZED, VERIFICATIONS, LINK_FIELDS, LIST_FIELDS, SCALAR_FIELDS, KNOWN_FIELDS, GROUND_FIELDS, REQUIRED_FIELDS, RETIRED_FIELDS, RULES, SEVERITIES, DEFAULT_SEVERITY, RE_AREA_NAME, RE_HEADING, SETS, FORMS, RE_DATE, Permitted, Kind, REQUIREMENT, QUESTION, QUESTION_STATUSES, QUESTION_SETS, QUESTION_LINKS, QUESTION_REQUIRED, QUESTION_FIELDS]
owns: [DEFAULTS, DEFAULT_AREAS, FORMAT_KEYS, RULES, SEVERITIES, DEFAULT_SEVERITY, RETIRED_FIELDS, QUESTION_STATUSES, QUESTION_SETS, QUESTION_LINKS, QUESTION_REQUIRED, QUESTION_FIELDS]
```

What words a block may use, where they come from, and what each rule costs the project that broke it.

**Rationale.** The project's configuration and the checker's own vocabulary are one form because the second is built out of the first: the areas, the modal verbs and the negations come from the lexicon, and the patterns matched against a statement are compiled from them beside it.
An area is a type inside this form rather than a form of its own: what an area may be named and what it may declare about itself is decided in one place, and both a reading of the configuration and the operation that writes a declaration into it cross that place — a second spelling of the grammar beside it is the defect the type exists to make unwritable.
The price of a rule is here too and not beside the rules: what a finding costs is read off the configuration, and a run holds its findings and that reading as one thing (ADR-0090).
A kind of record is a type inside this form for the same reason an area is one: what each kind's fields may hold is declared once and judged by the one object both the checker and the operations that write a block go through, so a second kind of record is a declaration here rather than a second judge beside it (ADR-0106).

### S-120 — A requirement as the checker holds it

```yaml
status: built
inside: E-010
requirements: [FR-CHK-170, FR-CHK-180, FR-CHK-250, FR-CHK-260, FR-CHK-340, FR-CHK-350, FR-SPEC-290, FR-SPEC-300, FR-SPEC-320]
names: [Requirement, Specification, Project, file_range_of, SKIP_FILES, SKIP_DIRS, RE_RANGE_NAME, RE_MAP_NAME, IN_SPECS, THOUSAND, HERE, ROOT, SPECS, CONFIG, PROSE]
owns: [SKIP_FILES, SKIP_DIRS, HERE, ROOT, SPECS, CONFIG, PROSE]
holds: [S-090]
```

One requirement with its fields normalized, its place in the specification known, and the files it was read from decided.

**Rationale.** Holds the record grammar rather than restating it: what a requirement adds to an entry is the meaning of its fields and the range of numbers its file may hold.
The project being read is named here because that is what decides which files there are to read: a reading of a project other than the one the engine was installed in is what the installer validates an adopted specification with (ADR-0090).

### S-130 — The rules over the whole set

```yaml
status: built
inside: E-010
requirements: [FR-CHK-010, FR-CHK-020, FR-CHK-030, FR-CHK-040, FR-CHK-050, FR-CHK-060, FR-CHK-070, FR-CHK-075, FR-CHK-140, FR-CHK-150, FR-CHK-190, FR-CHK-240, FR-CHK-320, FR-CHK-330, INV-SPEC-050, INV-SPEC-200]
names: [Rules, Cycles, CYCLE_FIELDS, DEPENDENCY_FIELDS]
owns: [CYCLE_FIELDS, DEPENDENCY_FIELDS]
```

Every rule that needs more than one requirement to decide: the links, the cycles, the lifecycle and what rests on what.

**Rationale.** One form and not one per rule, because what they share is the set they are decided over — a rule here is a method, and a record for each would say nothing the method did not.

### S-140 — What the code says back

```yaml
status: built
inside: E-010
requirements: [FR-CHK-055, FR-CHK-080, FR-CHK-200, FR-CHK-210, FR-CHK-270, FR-CHK-280, FR-CHK-290, INV-SPEC-200]
names: [Annotated, Mirror, Claims, Sources, RE_ANNOTATION, RE_END, RE_FILE_SCOPE, RE_CODE_BEFORE, REGION_BOUND, ANNOTATED_ID, ID_SEGMENTS]
owns: [REGION_BOUND, ANNOTATED_ID]
```

The other half of the two-way check: the claims the files make about themselves, the region each claim covers, and the two directions in which a claim and a field can disagree.

**Rationale.** A boundary somebody could cross without noticing: how far a claim reaches is decided here and nowhere else, and a second reading of a marker anywhere in the part would give two answers about the same line.

### S-150 — The baselines the log and the tags may disagree about

```yaml
status: built
inside: E-010
requirements: [CON-SPEC-030, FR-CHK-130, FR-CHK-220]
names: [Baselines, Tagged]
```

What the baseline log records against what the repository's tags hold, and what to say when the history cannot be read at all.

**Rationale.** The only form of this part that goes outside the files it was given, which is the reason it is one: a run on a shallow clone or an archive has to say the history was unread rather than report a missing entry.
What it reads the tags through is a protocol it publishes and not a repository it builds: the part that calls the checker has one, and a part reading a specification has no business starting git (ADR-0090).

### S-160 — The matrix

```yaml
status: built
inside: E-010
requirements: [CON-SPEC-010, FR-CHK-230, INV-SPEC-020]
names: [Matrix]
```

The one file this part writes: every link in one direction, the incoming ones computed, and the counts taken from the same set the rules were decided over.

**Rationale.** Separate from the rules because it is the only form here that writes anything, and because the reverse direction of every link exists here and nowhere in the records.

### S-170 — The command

```yaml
status: built
inside: E-010
requirements: [FR-CHK-120, IF-CI-020]
names: [Checker, Run]
```

What a run is worth to whatever called it: the flags, the order of the readings, and the exit code.

**Rationale.** A form of its own because the exit codes are a published interface, and a pipeline reads them and nothing else.
What one run read is this form's state: the rules, the mirror and the matrix are questions about it, and the alternative was six parameters handed from one of them to the next (ADR-0090).

### S-180 — The two modules as files the framework ships

```yaml
status: built
inside: E-010
requirements: [NFR-CHK-010, NFR-SPEC-010]
```

What both files must hold whatever they do: the standard library alone, and a run that stays under a second at five hundred requirements.

**Rationale.** These two obligations are about no symbol in the part; a form holding nothing but them is where they are read, as `S-080` is for the model.

### S-190 — The decisions the specification does not parse

```yaml
status: built
inside: E-010
requirements: [FR-CHK-310]
names: [Decisions]
```

Which requirements the decisions beside the specification name, and whether those identifiers are ones it carries.

**Rationale.** A form of its own for the same reason `S-150` is one: it reads files the part was not given — `adr/` is a directory the walk skips by name, and a rule over what is in it goes looking rather than judging what was parsed.
The one grammar that finds an identifier inside prose, which the anchored one cannot, is the configuration's own and is built beside the anchored pattern: both are decided by the areas a project declares, and no other form may use the loose one to decide what a line means.

### S-290 — The questions the specification has not settled

```yaml
status: built
inside: E-010
requirements: [FR-CHK-360]
names: [Questions, RE_QUESTION_HEADING, RE_DECISION_ID]
owns: [RE_QUESTION_HEADING, RE_DECISION_ID]
```

Every question a project wrote down, read as records through the one parser and judged against the requirements and the decisions the project holds.

**Rationale.** A form of its own for the reason `S-190` is one: it reads a file the walk skips by name — the document of open questions is among those no requirement is read out of — so a rule over what is in it goes looking rather than judging what was parsed.
It judges the identifiers a question names itself, as the decisions' form does, because the two kinds of record it can resolve are this part's own and an identifier of a layer beside the specification resolves nowhere here.

### S-200 — The operation

```yaml
status: built
inside: E-140
requirements: [FR-DB-020, IF-DB-030, FR-DB-100]
names: [Operation, operation]
shape: [name, arguments, run]
```

One thing the tooling can be asked for: its name, what it accepts, and the call that produces its answer.

**Rationale.** A type and the declaration that gives it, together, because neither answers for this alone: the type carries the three members and refuses a class that lacks one as `__init_subclass__` runs, and the declaration is what makes a plain class carry it — so a module holds no ancestry for anybody to edit and nothing becomes an operation by inheriting something (`ADR-0086`).
Abstract, so the declaration says which member is the operation's own to supply. Nothing is constructed: an operation holds no state, and the state of a run belongs to the objects it makes for that run.

### S-210 — The answer

```yaml
status: built
inside: E-140
requirements: [IF-DB-010, IF-DB-020]
names: [Answer]
shape: [to_text, to_json, severity]
owns: [Answer.severity]
```

What an operation produced, in either of the two forms a caller may ask for, and how bad it was.

**Rationale.** The boundary somebody crosses without noticing is printing straight to the terminal: an operation that writes its own text has no machine-readable form and no severity, and the exit code is then computed in as many places as there are operations.

### S-220 — The register of operations

```yaml
status: built
inside: E-140
requirements: [FR-DB-030, FR-DB-080]
names: [Registry]
shape: [register, lookup, listing]
owns: [Registry.operations]
```

The set of operations the command performs, and the only place that set is written down.

**Rationale.** An operation added past the register is invisible to the listing and to the test of coverage, which is the one failure discovery makes easy; the listing is sorted here, because the register is filled in the order the modules happened to be imported.

### S-230 — The operations directory

```yaml
status: built
inside: E-140
requirements: [FR-DB-040, FR-DB-050, FR-DB-060, FR-DB-070]
names: [Loader]
shape: [discover]
```

Where operations are found: the directory read, the modules imported in a fixed order, and what is done about one that fails.

**Rationale.** Its own form because every failure discovery introduces is here — a module that does not import, one that contributes nothing, an import that would write bytecode into somebody's repository — and none of them belongs to the operation that somebody is actually running.
The modules are imported as part of the `ops` package rather than by their file, because a module written inside a package reaches for a relative import first and loading it by file leaves it with no package to be relative to.

### S-240 — The call as it arrives

```yaml
status: built
inside: E-140
requirements: [FR-DB-010, NFR-DB-010, INV-SPEC-220]
names: [Command, Unwritable]
shape: [perform, run, parser]
```

What becomes of a call before any operation runs: the first argument resolved to an operation, the rest handed to it, and the file reached by its path.
A file the system would not open comes back the same way, as this form's own refusal rather than as the end of the process: the answer is where every outcome of a call is, so the one the file system decides belongs here and not in each operation that writes.
The answer and the writing of it are two operations of this form: `perform` answers a caller inside the repository, `run` writes what it answered to the streams a shell gave.

**Rationale.** Kept apart from the register and the operation because this is the only part of the command that is a call rather than a thing, and what the file it lives behind promises — that it runs from a copy with nothing installed — is a property of that file and of no operation.
No `main` beside it: the executable builds the command and asks it for the number, and a function standing between the two would be a name to keep in step with nothing to decide.

### S-250 — The writing

```yaml
status: built
inside: E-140
requirements: [FR-DB-050, INV-DB-010]
names: [Output]
shape: [problem, answer, say, ask]
```

Where the answer, the problems and the one question of a run are written, and the only form here that writes anything.

**Rationale.** Everything else in this part answers with a value, which is what lets a caller inside the repository ask the command for an answer and a test read it without capturing a stream.
Writing is a separate act with a separate reason — which stream a kind of text belongs on — and keeping it in one form is also what makes the lint rule against printing enforceable: it is lifted for this one file, so a `print` anywhere else in the part is an error rather than a matter of taste.
The upgrade enters by `say` and `ask` because it is the one operation that puts something in front of the person before its answer exists; it holds no writing of its own, and a published reach was tried for this and reversed (`ADR-0095`).

### S-260 — The baseline a version freezes

```yaml
status: withdrawn
inside: E-140
requirements: [FR-SPEC-010, FR-SPEC-060, INV-SPEC-030, INV-SPEC-040]
names: [Baseline, Freeze, Log, spec_model, refused]
shape: [run]
owns: [Log.text]
holds: [S-200]
```

The row that freezes a specification at a version: the log it goes into, the check that has to pass before it is written, and the refusals that stand before either.

**Withdrawn, 2026-10-29.** Written because the command's part was carrying obligations no form of it answered for, and it does not carry them: a plugin belongs to the part that answers for its command (`ADR-0083`).
Describing what one plugin is made of inside, while the part holding it has no form for its other command, would be a form written for a checker rather than for a reader.

**Rationale.** A form of this part rather than of the one that cuts releases, because the code is the operation's now (`ADR-0082`, `M-010`) and an operation is entered only by the command.
Two types rather than one: the log is a file with a table and rules of its own — where a row goes, what the placeholder is, which versions it already holds — and the act that writes into it is the version, the date and the order the three refusals come in.
The check it runs is the specification checker's own call, and this form does not own it: what it keeps is the reading of that report as one text, because a refusal here carries the reasons.

### S-270 — The dates a history gives a specification

```yaml
status: withdrawn
inside: E-140
requirements: [FR-SPEC-020, IF-SPEC-040, INV-SPEC-090]
names: [Dates, Dating, History, Written, spec_checker, RE_ADDED]
shape: [run]
owns: [History.born, Dating.out, Dating.dated]
holds: [S-200, S-090]
```

What git remembers of when each identifier first appeared, written into the block that carries none.

**Withdrawn, 2026-10-29.** With `S-260`, and for the same reason (`ADR-0083`).

**Rationale.** Three types, because the three things are of different kinds: what the history holds is read once for the whole specification, the rewriting of one file is a cursor with its own output, and what a run dated is the report.
The cursor is state rather than an index handed back and forth: the walk steps over a fenced block at both levels, and the file is rewritten from what it collected rather than edited in place.
It holds the record shape (`S-090`) for the one thing it must not re-derive — where a fence begins and ends — and nothing else of it.

### S-280 — The packages the modules are grouped into

```yaml
status: built
inside: E-140
requirements: [INV-DB-020]
```

The three packages the engine's modules are grouped into, and the direction an import between them may take: a sibling or one below, never the package it is inside.

**Rationale.** A form rather than a property of the part because it is a boundary somebody crosses by writing one line: the modules were directly in `srs_cli/` with the operations below them, and every plugin reached up into the package it sits in without anything saying so.
It is this part's rather than any reading's because what it describes is the shape of the package the command publishes: the file that makes each of the three a package is carried here, while the modules inside two of them answer to the parts whose readings they are.
It names no symbol and owns no state, and there is nothing of it to compare with the code: what it obliges is where a module sits and which package an import may name, which is read off the files by the suite rather than off any type.

### S-310 — A row of one of the format's tables, and the recorded measurements as one

```yaml
status: built
inside: E-010
requirements: [FR-SPEC-330, FR-CHK-370]
names: [Row, Recorded, Evidence, RE_THREE_COLUMNS, COLUMNS, RE_PLACEHOLDER_CELL, RE_BAR, divided, escaped]
owns: [RE_THREE_COLUMNS, COLUMNS, RE_PLACEHOLDER_CELL, RE_BAR, divided, escaped]
```

How a row of any of the format's tables is divided and how a row showing the shape of one is recognised; and, of the recorded measurements, where its rows stand, which requirement each is of, and whether that requirement is one a suite asserts.

**Rationale.** A form of its own because the callers that enter it are not one another: the operation that writes a row of the recorded measurements, the operation that takes a set of those rows out, the rule that reports a row recorded against a requirement whose conformance a suite asserts, the operation that writes a term of the glossary, and the reading that says which files of checks a verification document names.
A second spelling of how a row is divided is a reading that stops finding its table on the day the other ones still find theirs, so that is what this form owns — and it was written twice: a cell carrying the character the table is made of writes it escaped, the measurements were fixed where the defect was found, and the glossary, counting its cells the same way, was not.

It is inside the checker's part rather than beside the operations because the rule is the checker's and an operation may import a reading while a reading may not import an operation.
The obligations the shape serves outside this part stay named by the parts that carry them: a form names what its own part is answerable for, and the three tables meet in the symbols rather than in the field above.

### S-320 — The record a write takes on the standard input

```yaml
status: built
inside: E-140
requirements: [IF-DB-040, IF-DB-050, IF-DB-060]
names: [Stream, UnreadableInputError]
shape: [taken, waited]
owns: []
```

The stream the six operations that write a record take it from: how long it is waited on, and the three ways nothing can be taken from it.

**Rationale.** A form of the command rather than of the part that writes the specification, because every one of those six operations enters it and none of them owns it: the wait, the line a terminal is told and the refusals are one contract with whoever calls the command, which is this part (`IF-DB-010` is read the same way).
The stream is watched rather than read, because a read cannot tell a stream with nothing in it from one nobody has closed, and it is watched without starting anything: a reader in a thread of its own holds the lock of the stream's buffer, and an interpreter finalised under one aborts (`ADR-0133`).
The refusal is raised here and answered where a call becomes an answer, beside the file that would not open: both are failures no operation can be trusted to guard for itself, and the answer owed for them is the same one.
What it does not cover is a writer that writes one character and stops.
