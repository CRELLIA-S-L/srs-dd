# Functional requirements — spec

The specification's own lifecycle: the acts that freeze it, and the tooling that performs them.
Everything here travels to a project that adopts the framework, because every project baselines its own specification.

### FR-SPEC-010 — Freezing a baseline is one command

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-030]
depends_on: [FR-VIEW-120, CON-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/baseline.py]
tests: [tests/baseline-smoke.sh]
created: 2026-08-09
```

When freezing a baseline, the baseline command **shall** write the row into the baseline log and report what to commit — refusing where the log already has that row, or where the checker reports an error.

**Rationale.** Reading a diff and reducing it to a row is mechanical work that invites a wrong count nobody would notice, and it is the step that gets skipped.
The command does that step and stops: committing belongs to whatever client the project uses (CON-SPEC-030), and a `spec/v*` tag is a bookmark somebody may add afterwards or never.
Where such a tag was made first, the row describes that revision rather than the working tree, so writing it late costs nothing.
And the command ships, because every project baselines its own specification and has no release machinery of ours to lean on.

An error and not a warning, which is where this parts company with the release command (FR-CI-070).
A project part-way through describing itself carries warnings it has not worked off yet, and a baseline is the record of where it stands — refusing to freeze until the list is empty refuses the recording, not the mess.
What ships is the stricter question, and it is asked by a different command.

### FR-SPEC-020 — A specification can be dated from its own history

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/base/repository.py]
tests: [tests/dates-smoke.sh]
created: 2026-08-21
```

Where a requirement carries no `created` date, one command **shall** write the date its identifier first appeared in the history, leaving every requirement that already carries one untouched.

**Rationale.** The date a requirement arrived is a fact git already holds and holds correctly — it cannot be backdated without rewriting history — but it is only reachable by reading the log, which does not scale and is not available to a reader working from a snapshot.
Written into the block once, every lifecycle reading afterwards comes off the file in front of it.

Its own command rather than a step in the checker, because it writes requirement blocks and the checker does not. `FR-SPEC-080` writes them too, by identifier and one field at a time; this one is the migration over a whole specification.
`ADR-0009` puts that beyond the checker deliberately, and the exception is not that this tool is trusted but that a person runs it on purpose, once, the way a baseline is frozen.

Leaving dated requirements untouched is what makes it safe to run twice.
A second pass over a specification that has already been dated changes nothing, so nobody has to remember whether it was done.

Read from the history and not from today: a requirement written a year ago and dated now would carry a date that is simply wrong, and wrong in the direction that makes the reading useless — every requirement looking new.

### FR-SPEC-030 — A decision that chose a mechanism says how it works

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-350]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, specs/adr/template.md]
tests: []
created: 2026-09-23
```

Where a decision chose an algorithm or a mechanism, the decision **shall** describe it in words — its steps, the invariants it keeps, and the inputs where it stops working.

**Rationale.** A decision says why this path and not the neighbouring one, and a path that is an algorithm can be compared with its neighbour only once it is written down; the standard's wording, "why", read as leaving the path itself to the code.
The code shows what the algorithm does today, not what a rewrite may not stop doing: an invariant the code happens to keep looks the same as one the system depends on.

The three parts are one description, not three obligations — what a rewrite must keep — and none of them is done without the others: steps with no invariants are a paraphrase of the code, invariants with no limits promise more than the algorithm gives.

The shipped decision template had *Context*, *Considered options*, *Decision outcome* and *Consequences*, and nowhere for this; an agent filling the template leaves out what it has no heading for, so the template carries a section for it, used only where the decision chose a mechanism.

### FR-SPEC-040 — An annotation stands above what carries the requirement out

```yaml
status: implemented
verification: I
derives_from: [FR-CHK-200, CON-SPEC-040]
depends_on: [FR-VIEW-380]
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: []
created: 2026-09-24
```

An annotation **shall** stand directly above what carries out the requirement it names, doc comment and attributes included — at the end of the line where that is one line, and with `file` before the keyword where it is the whole file.

**Rationale.** Since `FR-VIEW-380` an annotation's place is what a reader is shown: `--source` prints the region under it, and a line parked at the top of a file answers "where is this realized" with the imports.
The checker counts per file and cannot hold this, so it is verified by inspection, the way the language of a statement is (ADR-0034).
The first project to use the framework kept the rule in its own copy of the standard from 0.14 on and asked for it on 2026-09-24; its finer points — a doc comment, an attribute, a computed property — are its language's, and the standard keeps what holds in any.

The exception is the case where the top is the place: a suite that verifies a requirement, or a tool every part of which serves one — nothing to install, no git history written — is carried by the file as a whole; since ADR-0035 it says so with `file implements:` or `file verifies:`, and the region of such a line is the file wherever it stands.
When this was written, twenty-one of this repository's twenty-two suites carried their `verifies:` lines at the top, as a suite that verifies a requirement whole should, and the tools carried lists above their first function naming what the whole file answers for — nothing to install, no git history written. Two of those lists named something a single place carries — the ordering of identifiers in `srs-dd/tools/srs_dates.py`, the exit codes in `srs-dd/tools/srs_arch.py` — so those two lines moved to where the thing is done.

**Rewritten on 2026-09-25 (ADR-0035).** As first written, a function's annotation stood at the top of its body, after the doc comment, and the viewer read Python's structure to find what an annotation belonged to while every other language got a window — the rule was precise where the tooling is and approximate where the projects are, which `CON-SPEC-040` forbids.
Above the thing, for everything, is the one placement every language offers: it does not separate a doc comment from its declaration when it stands above both, and it has room for what has no body — a one-line function, an expression-bodied property, a key in a configuration file.
Where a region ends is said by the author with `srs-end:` instead of being parsed, and `file` says what the top of a file used to say by its position.
Measured before it was decided, on 535 runs of three models against a sandbox: with the end marked, every model named the lines that carry a requirement out, and without it the two smaller ones named the lines the viewer's fallback had shown however the viewer warned them, reading the region as the requirement's whole extent.

### FR-SPEC-050 — The standard names every rule the checker reports by name

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-020]
depends_on: [FR-CHK-160]
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: [tests/standard-rules.sh]
created: 2026-09-24
```

The standard **shall** name every rule the checker reports by name, with what it reports.

**Rationale.** A project sets what a rule costs in `rules` and excuses a requirement from one in `exempt`, and both take the rule's name; the standard named one rule of thirteen, pointed `exempt` at a section that never mentioned it, and said of annotations that "unannotated files are never reported" while two rules reported exactly that.
The names are a published contract (`IF-SPEC-020`) that a project could learn only by getting one wrong and reading the checker's refusal.
A list of names kept by hand beside a tuple in code is the list that falls behind — the third found in a week, after the pipeline's steps and the table of suites — so a suite holds the table to `RULES` in `srs-dd/tools/srs_cli/read/check.py`, both ways, and holds the *Annotations* section to every rule it restates.

### FR-SPEC-060 — A dry run of the baseline command writes nothing

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/baseline.py]
tests: [tests/baseline-smoke.sh]
created: 2026-09-24
```

Run with `--dry-run`, the baseline command **shall** write no file, the traceability matrix included.

**Rationale.** The command's help promised "print the row and write nothing", the `srs-baseline` procedure told its reader the same, and the dry run ran the checker without `--no-write`, so it rewrote `specs/90-traceability.md` and then printed "Dry run: nothing was written".
The suite asserted a clean working tree after the dry run, which a fresh matrix rewritten into itself leaves clean, so the assertion held for the wrong reason; it now makes the matrix stale first and holds it byte for byte.
`FR-INIT-070` said this of the installer and nothing said it of this command, so the promise lived in a help string and nobody checked it.

### FR-SPEC-070 — The standards name every value their tools define

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-050]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, specs/50-verification.md, srs-dd/grounds.md, srs-dd/arch.md]
tests: [tests/standard-vocabulary.sh]
created: 2026-09-25
```

The standards **shall** name every value their tools define for the reader to write — the requirement types, the verification methods, the files the checker reads no requirement from, the specification's configuration keys, the severities a rule can be set to, the register's kinds, keys, statuses, grades, classes, periods, confidence levels and configuration, and the layer's statuses and required keys.

**Rationale.** These lists matched the code on 2026-09-25 — all but the map of `specs/`, which left out the standard itself — and nothing held them: each is a line or a table a person keeps beside a tuple in a tool, which is the shape every list this release found behind had.
A value a reader cannot find in the standard is one they learn by writing it wrong and reading the refusal.
The suite compares both ways where a list claims to be the whole set, and asks that each value be named at all where the standard names it in prose.

### FR-SPEC-080 — A field of a record is written by identifier

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040, FR-SPEC-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/address.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/set-smoke.sh]
created: 2026-11-04
```

Given a record's identifier, the name of a field its format declares and a value, one operation **shall** write that value into that record, in the place the format keeps that field — its block, the heading that names it, or the head its own format carries — leaving every other field of it and every other record untouched.

**The statement named the block alone until 2026-11-20**: the title was a field of every reading, of the published model and of the comparison between revisions, and of nothing that writes, so it was the one field an agent had to open the file to change.
**It named the block and the heading until 2026-11-21**, while a decision's head — a front matter, or the lines the format names under its heading — was the one place no write of this specification reached.

**Rationale.** Measured over one agent session on this repository: 688 calls wrote into `specs/`, `arch/` or `grounds/`, and 1 429 read those same files to find the place to write — 2.1 lookups per write, and every one of them a request whose context is read again.
Of 140 composition failures in that session, 80 were a replacement that did not find what it was replacing; one of those edits came within a line of landing in a superseded requirement, because the phrase it searched for stands in that requirement and in the new one word for word.

**By identifier, which is what removes both.** An identifier is unique, immutable and never reused (*Identifier*, `srs-dd/standard.md`), so a call that names one needs no search to find its block and cannot land in the neighbouring one. Addressing by text needs the file read first and can hit either; addressing by line number needs it read first and goes stale on the next edit above it.

**Every kind of record this specification holds.** It was a requirement's field when there was one kind of record, and reads as any record's now that there are three: a question is settled by this operation rather than by one of its own, and a decision's status is written by it although a decision carries no block at all. What the kinds share is the address and not the place — the identifier names the record, and where a field of it lives is the format's to declare.

**The field the heading carries is written here and not by the operation that rewrites prose.**
A title is the name a record is read by, and the alternative was to declare it a part of a record's prose beside the statement and the rationale — one word in a declaration either way.
One address for every field is what was chosen: whoever knows `set <ID> status=…` knows `set <ID> title=…`, and every reading already printed `title` beside `status`, which had made the title a field everywhere except where records are written.
The heading is rebuilt from where its own title starts, so a record keeps the dash it was written with rather than the one this tooling would have chosen.

**What this does not oblige**, each wanting its own number: a run that writes nothing and says what it would, as `FR-SPEC-060` asks of the baseline; what the operation answers when the identifier or the field is not there; writing a record's block whole; and replacing its prose.

### FR-SPEC-090 — A requirement is written under the next free number of its type and area

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040, FR-SPEC-080, FR-CHK-260]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-04
```

When given an area, a type and the text of a requirement, one operation **shall** write that requirement into the specification under the next free number that type holds in that area, in the file whose range holds that number, and answer with the identifier it wrote.

**Rationale.** Measured over one agent session on this repository: of 561 writes into `specs/`, the commonest single kind was a whole new requirement block — 100 of them — against 47 paragraphs of rationale, 14 fields and 4 statements. Writing a new requirement is what an agent does to a specification most, and it is the one write that costs two lookups before it: which number the area is up to, and which file of that area's thousand the number belongs in.

**The number runs per type within the area**, which is what the specification does rather than what the standard spells out: the same number stands under more than one type in eight of this repository's ten areas — `FR-VIEW-010` beside `IF-VIEW-010` — so the free number is the free one for that type.

**The number and the file are computed, not asked for.** `FR-CHK-260` already states which file a number belongs in — the range in its name, or the area's single file — so the operation has the rule to follow rather than a convention to guess, and the caller cannot land a number in the wrong file or take one the area already holds. The identifier comes back because the caller does not know it until the operation has chosen it, and everything it does next — the annotation in the code, the citation in the report — is written with that number.

**The date goes in because `INV-SPEC-170` requires it** of every requirement, and the day the requirement is written is the day it is written; `FR-SKILL-960` has the authoring procedure write it, and an operation that writes the block writes it for the same reason.

**What this does not oblige**, each wanting its own number: replacing a statement or a passage of rationale; a run that writes nothing and says what it would; writing a decision record, which is a file rather than a block; and turning an area's file into a directory when its numbers pass a thousand, which the standard gives to a person.

### FR-SPEC-100 — A requirement is written beside an existing one

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-090]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-04
```

When given a requirement to write beside, one operation **shall** write the new requirement under a free number between that one and the next number its type holds in that area, in that requirement's own file and at the place where it ends, and answer with the identifier it wrote.

**Rationale.** The sequence runs in tens and a number between them is for a requirement written beside an existing one, which the standard states and `FR-SPEC-090` cannot do: it takes the next number after the last, so a requirement that belongs between two others has nowhere to go through it.
Eight of this specification's requirements carry such a number, and one of them was written the same day the operation was built — the operation could not have written the requirement that obliged the guide to name a search, because that one belongs beside the two it is a brother to.

**Beside a requirement rather than under a number the caller names.** A number given by the caller hands back the two checks the operation exists to remove: that nothing holds it already, and that the file it lands in is the file its range belongs to. Naming the neighbour leaves both computed, and says in the call what the number is for.

**Beside on the page, not only in the number.** A record appended to the end of the file is beside nothing a reader can see, and the number alone would make the statement true while the file read out of order; the place the record takes is therefore part of the obligation rather than an implementation of it.

**Where there is no room, it refuses.** Room runs out only when the neighbour and the number after it are one apart — 020 and 021 — and then the refusal says so rather than taking the next ten and pretending the record is beside anything. Two records ten apart leave nine numbers, and a record written between them leaves the rest, so the case is rare and is not the one that matters: what matters is that the operation never answers a call to write beside by writing somewhere else.

### FR-SPEC-110 — The file a new number's range needs is opened by the operation

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-090]
depends_on: [FR-CHK-260]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-08
```

Where the number it is about to write lies past the range of every file the area holds, the operation that records a requirement **shall** open the file whose name states the range that number falls in, carrying the area's heading into it.

**Rationale.** The operation already computes which file a number's range belongs to and refuses where that file is not there, on the ground that opening a file of the project's own is a person's act; `ADR-0028` gave the move to whoever writes the requirement that crosses the thousand. What that costs is a long paragraph of the authoring procedure, which an agent reads whether or not it is ever near a thousand, and a path in the listings it reads to find out where the area lives — for an act that is mechanical in both halves: the file's name is computed from the number and its heading from the area. It is also due rather than hypothetical: one area's requirements of this type stand at 995 with no free number below the thousand, so the next one written there is refused today. Nothing of the prohibition on writing history is touched — a file opened is not a commit.

### FR-SPEC-120 — An area kept in one file becomes a directory when its numbers pass it

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-110]
depends_on: [FR-CHK-250]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-08
```

Where an area keeps all its requirements in one file and the number about to be written lies past that file's range, the operation that records a requirement **shall** move that file whole into a directory of the file's own name, under the name of the range it held, before any file is opened beside it.

**Rationale.** An area has two shapes — a file, and a directory of files named by their ranges — and only the first needs this. The file moves whole with nothing inside it changed, so the checker reports the same requirements as before plus the new one and a difference against the last revision names only the new one. It is a record of its own rather than a clause of the one that opens a file because the two fail differently: a file opened beside an area still kept in one file is the state the range check exists to report, and an area that has already become a directory never performs this half again.

### FR-SPEC-130 — A value the format does not define is refused at the write

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: [FR-SPEC-080]
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/decide.py, srs-dd/tools/srs_cli/ops/new.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/ops/setting.py]
tests: [tests/set-smoke.sh, tests/new-smoke.sh]
created: 2026-11-09
```

Where a value written for a field is not one the format defines for that field, the operation writing it **shall** refuse the write, naming the field and what the format defines there.

**Rationale.** The write validated the field's name and never its value: `status=`, `status=banana`, `verification=Q`, `created=not-a-date` and `superseded_by=FR-NOPE-999` were each written into a target's specification, and the next `check` was the first thing to say so — a round trip later, with whatever read the file in between reading a record the format does not allow.
What the format defines is asked of the format rather than listed here, so a vocabulary that grows is refused at the write without this requirement being touched; `FR-GND-390` is this rule at the register's read, and this is it at the specification's write.
The refusal stops at the value's own form and never asks whether what the value names exists: a link to a requirement nobody has written yet and a path for a file nobody has created yet are an ordinary order of work, and `FR-CHK-030` and `FR-CHK-055` catch those at the read, where the answer does not depend on the order the work was done in. The date is the one field whose form the format states and no rule of the checker reads, so for `created` the write was the first place that refused it, and `FR-CHK-350` is the checker's own rule on it.
An empty value is refused where the format says what the field holds and stays legal where the format holds a list, since the empty list is a value `FR-SPEC-080` writes on purpose and not a field left out.

### FR-SPEC-140 — A record is not written without a field the format requires

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: [FR-SPEC-090]
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-09
```

Where the record it would write lacks a field the format requires, the operation that records a requirement **shall** refuse the write, naming every field that is missing.

**Rationale.** The status and the verification method are what a caller can leave out of the block: the date the operation supplies itself, and the format declares everything else optional. A block without them is written and answered with an identifier, and the specification stands a `check` away from an error nobody is looking at — the authoring procedure ends at the written requirement, so the next thing to read that file may be a commit.
Which fields are required is asked of the format, the same list `FR-CHK-170` reports from, rather than kept here.
An absence and a value the format does not define are two refusals rather than one: `FR-SPEC-130` owns a value that is there and wrong, this one a field that is not there, so a required field left empty is refused as a value and never as an absence.

### FR-SPEC-150 — An area is declared by an operation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-040, IF-SPEC-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/areas.py]
tests: [tests/areas-smoke.sh]
created: 2026-11-10
```

When given an area's name and the sentence that says what it holds, one operation **shall** declare that area in the project's configuration and answer with the name it declared.

**Rationale.** An area comes into existence twice today and both times outside the engine: the installer asks for a comma-separated line at install, and after that a person edits the configuration by hand.
So an agent cannot open an area at all, and a requirement for an area the project has not declared is refused with nothing it can do about it.
Declaring an area is its own act and not a side effect of writing a requirement into it: the agent declares the area, then works in it, which is the order a store of records is worked in and the order that leaves the description to be given once rather than guessed from the first requirement that lands.
The answer is the name rather than the file the declaration was written in, as every other operation answers with the record and not the file.

### FR-SPEC-160 — A name no area may carry is refused at the declaration

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-130]
depends_on: [FR-SPEC-150, FR-CHK-300]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/areas.py]
tests: [tests/areas-smoke.sh]
created: 2026-11-10
```

Where the name given is not one the grammar allows, is a directory the checker skips under `specs/`, or is an area the project already declares, the operation that declares an area **shall** refuse it and name what it found.

**Rationale.** Each of the three is a failure the project already knows about from the other end: the grammar is `IF-SPEC-040`, the collision with a skipped directory is the error `FR-CHK-300` reports and the refusal `FR-INIT-350` makes at install, and a second declaration of one area is impossible to write in the object form but trivial to ask for.
Answering at the write rather than leaving it to the next check is the rule `FR-SPEC-130` sets for the operations that write a requirement, and a declaration that lands and is then reported is worse than a requirement that does: every identifier written under that area afterwards rests on it.
A record of its own because declaring and refusing are two obligations, and because the refusal has three inputs to prove where the declaration has one.

### FR-SPEC-170 — A superseded form of a setting is refused with the conversion named

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-060, FR-INIT-110]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-12
```

Where a setting of the configuration is declared in a form an earlier version of the format used, the refusal **shall** name where the conversion to the current form is written.

**Rationale.** An agent in a project that has just upgraded runs the checker before it reads anything, so the refusal is the one text it is certain to see, and a refusal naming only the form the format now wants leaves it to guess whether somebody misconfigured the project or the format moved under it.
The pointer is to the upgrade notes rather than to the conversion itself: the notes are where the framework already writes what a version expects of a project, and a remedy spelled in the engine's message is a second place to keep it right.
`areas` is the only setting that has changed form, and the obligation is written for the kind rather than for that key, because the next such change would otherwise ship a message that stops short in the same way.

### FR-SPEC-180 — The first file of an area is opened by the operation that writes into it

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-090]
depends_on: [FR-CHK-250, FR-SPEC-150]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/new.py]
tests: [tests/new-smoke.sh]
created: 2026-11-12
```

Where the project holds no file for the type and area of the requirement it is about to write, the operation that records a requirement **shall** open the file the standard names for that type and area, with a heading in the words the project uses for that type elsewhere.

**Rationale.** An area can be declared after install (FR-SPEC-150), so an area with no file of its own is now an ordinary state rather than a broken one, and the operation refuses in it: the project is told to open the file by hand, which is the one step of writing a requirement the engine hands back. The file the standard names is the only one it may open — the name is not the operation's to choose — and the heading is copied from a file of that type the project already keeps, because a heading written here would be the framework's words in a specification that may be in another language. Where the project keeps no file of that type at all there are no words to copy, and the refusal stands.

### FR-SPEC-190 — A row of the suites table is written by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/suite.py, srs-dd/tools/srs_cli/ops/base/covers.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/suite-smoke.sh]
created: 2026-11-16
```

Given the path of a file in the project's test roots and the sentence that says what it covers, one operation **shall** write that pair as a row of the verification document's table of suites, replacing the sentence where that file already has a row there.

**Rationale.** The document is where a reader learns what `T` means suite by suite, and `FR-CI-130` holds its table to the directory, so every suite that gains a case means a sentence rewritten in a file nothing writes. The failure is omission rather than damage: the check reads whether a file is named and whether its cell holds anything at all, so a sentence that stopped being true passes it. The row of one suite was a case behind when `FR-SPEC-180` landed, and the review found it rather than the gate.

The row is addressed by the file's path, as a field is addressed by its requirement's identifier (`FR-SPEC-080`): the path is what the row is keyed on, so the write needs no search to find the row and cannot land in the neighbouring one.

**What this does not oblige**, each wanting its own number: opening the table where the document keeps none, as `FR-SPEC-180` opens the first file of a type and area; removing the row of a file that has left the test roots; and the two other tables the document carries, the recorded measurements and the known gaps.

### FR-SPEC-195 — The first row of checks takes over the row that shows the shape of one

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-190]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/suite.py, srs-dd/tools/srs_cli/ops/base/covers.py, skeleton/specs/50-verification.md, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/suite-smoke.sh]
created: 2026-11-30
```

The operation that writes a row of the verification document's table of what a file of checks covers **shall** write the first such row in place of the row a starter carries to show the shape of one.

**Rationale.** The table is found by its rows, and a row by a path under one of the project's test roots, so a document carrying the heading and the column names and no row carries no table either operation can find. Measured on 2026-11-30 against a real project of two hundred and forty requirements, upgraded to this version: the operation refused, the first row went into the file by hand, and every call after it was answered. The starter the installer copies carries the table of methods and the table of recorded measurements and no table of checks, so this was the state of every project the framework installs.

The two operations that write into a table of this document already answer it. Each carries a row of italicised phrases in the starter, showing the shape of one in whatever language the project writes, and each gives that row to the first real one written rather than standing below it — `FR-SPEC-220` for a term of the glossary and `FR-SPEC-310` for a measurement. This is that pattern for the third table, and what it adds is the reading, because this table is the one found by a path rather than by a count of columns and so is the one that cannot see such a row at all.

Two things tell that row from a row of the project's own. Four cells and not five: both tables of this document carry a row of nothing but italicised phrases, the one in the table of recorded measurements has three cells, and a reading that asked only whether every cell was italicised would give the first check's row to the measurements. And no separator in the first cell: a registered path stands under one of the test roots and so carries one, a phrase showing the shape does not, and without that second reading a project that had written its one row in italics would lose it to the next check described. Such a row is then neither a shape nor a path, so the table has no row this can find and the call is refused with the row left where it stands.

What a project already installed gets is the refusal it got before, as it does for a glossary or a measurements table a version older than those operations never gave it. The alternative was for the operation to write the table itself where the document holds none, heading and column names and all; it was rejected, because the words above a table are prose and prose in a specification belongs to the project, and taking them from the framework here would make this the one operation of the three that invents them.

### FR-SPEC-200 — An open question is written under the next free number by an operation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/base/page.py, srs-dd/tools/srs_cli/ops/base/said.py]
tests: [tests/ask-smoke.sh]
created: 2026-11-16
```

Given a title and the body that states what is being asked, one operation **shall** write an open question under the next free number no question of the project carries, open or archived, and answer with the identifier it wrote.

**Rationale.** The number is the operation's for the reason a requirement's is: one named before the write is a guess, and a wrong one as soon as another question lands there first. It is counted over the archived questions as well as the open ones, because a question that was settled and moved out of the way keeps its number — a number given twice makes two different questions one in every record that names either.

The document a project is installed with says in so many words that it holds none at the moment, and that line is not left standing above the first question written into it: a document that answers its own first entry with "none" is worse than one nobody had opened.

What this does not oblige, each wanting its own number: closing a question, which is the field write every record of this specification already has; moving the settled ones out of the way; and reading one back.

### FR-SPEC-210 — The questions a project has settled are moved to its archive by an operation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/archive.py]
tests: [tests/archive-smoke.sh]
created: 2026-11-16
```

One operation **shall** move every question the project has settled out of the document of its open questions and into its archive, leaving every question still open where it stood and answering with the identifiers it moved.

**Rationale.** A question closed by a status stays where it was written, and a document that keeps every question ever asked stops being the list of what is open — which is the one thing a reader opens it for. Moving the settled ones out is therefore a step of its own, taken when somebody decides the document has grown, and not a side effect of settling one.

The archive is where they go rather than out of the repository, because the number has to stay findable: the operation that writes a question counts the archived ones, a record elsewhere that names a settled question still resolves, and the standard already calls that directory the place for a document absorbed and kept for history. Nothing under it is read for records, which is what makes it the right side of the line.

### FR-SPEC-220 — A term of the glossary is written by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/define.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/define-smoke.sh]
created: 2026-11-16
```

Given a term and what it means, one operation **shall** write that pair as a row of the project's glossary, replacing the meaning the glossary already holds for that term and leaving every other row where it stood.

**Rationale.** The glossary is the first file an agent is told to read and the last one anything writes: a word the project started using is added by hand, and a meaning that drifted is rewritten by hand, which is the act this engine exists to take over. It is the same act as `FR-SPEC-190` — a row of a two-column table, addressed by what its first cell holds — and the two are not one operation because the tables are found by different means and a caller naming the wrong one would write a term into the suites or a path into the glossary.

The table is found by its shape rather than by the words above it. Every heading and every column name in that file is the project's own, in whatever language its lexicon defines, so a row is recognised as a row of two cells under a separator of two columns and nothing else is read. A document whose glossary table has not been opened is refused rather than given one, because the words of a heading are the project's to write.

The row a starter carries to show the shape of a row is what the first term written takes the place of, for the reason `FR-SPEC-200` gives for the line saying a document holds no question: a glossary that answers its own first term with `*definition*` is worse than one nobody had opened. Only while nothing else stands in the table — afterwards a row of that shape is somebody's own entry — and it is recognised by its shape, every cell one italicised phrase, because its words are the project's.

**What this does not oblige**, each wanting its own number: removing the row of a term the project stopped using; the prose the glossary carries around its table; and the order of the rows, which is thematic in every glossary this framework has seen and is not computable — a term the glossary does not hold yet is appended where the table ends.

### FR-SPEC-230 — A part of a record's prose is replaced by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/rewrite-smoke.sh]
created: 2026-11-16
```

Given a record's identifier, the name of a part of its prose and the text, one operation **shall** replace that part of that record's prose, writing the marker the project declares for a part that carries one, and leaving every other part of that record and every other record untouched; the part is the one the format declares of that kind, or a section the record's own headings name where the format declares none.

**The statement knew only the parts the format declares until 2026-11-21**: a decision's prose is cut into sections the project words itself, so the one record whose prose no operation could write was the one that records a choice.

**Rationale.** What a record says is the half of it no operation could write until now: a statement reworded as the loop closes, a rationale that has to say why the thing was built the way it was, a question whose decision was narrowed. The field write addresses the block (`FR-SPEC-080`) and names this as a number of its own, and until it exists an agent told to reword a statement opens the file — which is the one act this engine was built to take over, and the one where a hand in the file is most likely to damage the record below.

The parts are named as the reading prints them, because a caller who has read an answer knows them already: `statement` and `rationale` of a requirement, `statement` and `decision` of a question. The marker opening a rationale or a decision is the operation's and not the caller's, as the metadata block of a question is: it is a word the project declares, the reading takes it off what it prints, and a caller who had to write it back would be writing the framework's English into a specification in another language.

**Where the format names no part, the record's own headings do.** A decision is cut into sections — the problem, the options, the path taken, the consequences — and which sections those are is the project's, written in the project's language and changed by the project without asking this format; a list of them here would be this framework's English in somebody else's record. So the sections are read off the record, the heading is named as that record spells it, and a name no heading of it carries is answered with the ones this operation would write — which is not every heading the record has: the heading naming the record holds every section under it, so listing it would answer a guess with the one name the next call refuses. The address stays the identifier, which is what divides this from the operation that writes a prose document (`FR-SPEC-290`): that one is given a document out of a closed list, and this one a record out of the whole specification.

The text arrives on the standard input rather than as an argument, because what a record says runs to paragraphs: a value on a command line is one line by convention, and a statement rewritten into one line is a record nobody can read in the file.

**What this does not oblige**, each wanting its own number: writing a record's prose and its block in one call; and deleting a record, which is where a number stops being a number.

### FR-SPEC-240 — A record of this specification the history does not hold is deleted whole by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/address.py, srs-dd/tools/srs_cli/ops/base/repository.py, srs-dd/tools/srs_cli/ops/drop.py]
tests: [tests/drop-smoke.sh]
created: 2026-11-16
```

Given the identifier of a record of this specification, one operation **shall** delete that record whole from the file it stands in where no commit of the project carries that identifier and the record's own format keeps it in a file among other records, and refuse the call where a commit carries the identifier or where that format gives the record a file of its own.

**The statement said nothing of a record whose format gives it a file of its own until 2026-11-22**: until an identifier reached a decision, every record this operation could be given stood in a file among others, and taking one out of a file that is the record would leave the sections under it belonging to no record while the file stayed.

**The statement said a record rather than a record of this specification until 2026-11-24**: the architecture layer keeps its records in files among other records too, so by the letter of the sentence they were claimed here, and until this engine could find one of them by its identifier there was no second store for the words to be read against. What deletes a record of that layer is the layer's own requirement, as what writes a field of one is.

**Rationale.** A record written in the wrong place is deleted before anybody has seen it — a requirement authored into the wrong area, a question that turned out to be two, a draft the maintainer rejected in the same sitting — and that deletion is a hand in the file, which is the act this engine was built to take over. It is the one write of a record that cannot be undone, so the guard is the requirement rather than a caution in a procedure.

What the history holds is the whole of the test, because that is what publication means here: an identifier in a commit may be named from an old discussion, from another project's record, from a changelog entry, and the standard's rule that a number stays dead forever rests on exactly that. A record no commit carries was never published and leaves nothing to lead anywhere.

Where the history cannot be read the call is refused rather than taken: a project outside git has no published record of anything and its records are deleted, but git failing to answer is not the same answer as git answering no.

A record the history does hold is cancelled rather than deleted, which is `withdrawn` or `superseded` with the successor named, and the refusal says so — a caller who reaches for this operation on a published record is asking for the one thing the format forbids, and a refusal that only says no leaves them to find the lifecycle themselves.

**What this does not oblige**, each wanting its own number: giving a record another number; what becomes of a link that named the record deleted, which the checker reports as it reports any unresolvable link; and a run that writes nothing and says what it would.

### FR-SPEC-250 — A record the history does not hold is given another number by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: [FR-SPEC-240]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/renumber.py]
tests: [tests/renumber-smoke.sh]
created: 2026-11-16
```

Given a record's identifier and a number no record of its type and area carries, one operation **shall** write that record whole under the new identifier, in the file that number belongs in, taking it out of where it stood, where no commit of the project carries the old identifier and the record's own format numbers it by its type and area, and refuse the call where a commit carries that identifier or where that format numbers it by a log of its own.

**The statement said nothing of a record a log numbers until 2026-11-22**: until an identifier reached a decision, every record this operation could be given took its number from a type and an area, which is what names the file the record is written into, and a decision takes its own from the log it stands in.

**Rationale.** An identifier is immutable once it is published, and before that it is a mistake like any other: a requirement authored into the wrong area, a question numbered in a sitting that produced three more, a record written under the next free number when it belonged beside another. Renumbering such a record is deleting it and writing it again, which is two operations and a hand holding the text in between — and the hand is where the text loses a paragraph.

The move is the point rather than a consequence: a number belongs in the file of its thousand (`FR-SPEC-110`), so a number given from another range leaves the record in a file the checker reports it in, and a renumbering that does not move the record is one the next check refuses. The file the new number belongs in is read the way the operation that writes a record reads it (`FR-SPEC-090`), and a number whose file this project keeps none of is refused rather than opened: a file of a project's own is a project's to open.

The guard is `FR-SPEC-240`'s, for its reasons and read the same way: a record the history carries keeps its number, and the refusal names the lifecycle rather than only saying no.

**What this does not oblige**, each wanting its own number: rewriting what another record's links or prose said about the old identifier, which the checker reports as it reports any unresolvable link; moving a record between areas, which is another identifier's whole middle segment; and a run that writes nothing and says what it would.

### FR-SPEC-260 — A decision is written under the next free number by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: [IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/base/said.py, srs-dd/tools/srs_cli/ops/decide.py]
tests: [tests/decide-smoke.sh]
created: 2026-11-17
```

Given a title, the status the decision takes, the requirements it is about and the body of the record, one operation **shall** write a decision under the next free number no decision of the project carries and answer with the identifier it wrote.

**Rationale.** After the requirement, the decision is the record this project writes most often — 104 of them under `specs/adr/` against 559 requirements, because the loop asks for one wherever a requirement could have been met another way — and until this it was the last record an agent wrote by opening a file: the number read by listing the directory, the head typed off the template, the file named by hand.

The number is the operation's for the reason `FR-SPEC-090` gives — one named before the write is a guess, and wrong as soon as another record lands there first — and it is counted over the whole directory rather than over what any one file holds, since a decision is a file of its own.
The head is not the caller's either: `IF-SPEC-030` defines what a decision is read by, three readings depend on it, and an operation that writes it writes the one shape all three accept, the same way the marker opening a part of a record's prose is the operation's and not its caller's (`FR-SPEC-230`).
The status inside that head is the caller's, and is asked for rather than defaulted: the format fixes no set of words for it and cites it as written in whatever language the project writes, so a default would be an English word in the records of a project that writes none (`INV-SPEC-150`).
What may stand in the body is already held by `INV-SPEC-160` and `FR-SPEC-030` and is not said again here: the operation writes the body it is given and judges none of it.

### FR-SPEC-265 — A decision's file is named by its identifier

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-260]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/decide.py]
tests: [tests/decide-smoke.sh]
created: 2026-12-16
```

Given a decision to write, the operation **shall** name its file by the identifier alone.

**Rationale.** The number in the heading is the record's name, and nothing reads the rest of the file name: the model takes every file under the log by its whole path and finds the record by its heading, while `srs-dd/spec show`, `srs-dd/spec cite` and `srs-dd/spec decisions` address a decision by its identifier.
What a slug bought was a directory listing that says what each decision is about and a search over file names by a word of a title, and both are readings the operations already give — which is the argument for dropping it now that the log is written and read through them rather than browsed.
The names already written stay as they are, because the operation renames nothing: the published page builds its links to a decision from the path on disk, so a rename would kill every address already published and heal itself only at the next render.
`Q-230` asked this and was parked until a release boundary for that reason.

### FR-SPEC-270 — A setting of the configuration is written by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/setting.py]
tests: [tests/setting-smoke.sh]
created: 2026-11-17
```

Given the name of a setting and the value it takes, one operation **shall** write that setting into the project's configuration and answer with the name it wrote, leaving every other setting as the file held it.

**Rationale.** The last of the eight acts `INV-SPEC-210` counted: an area has had an operation since `FR-SPEC-150`, and every other key of the configuration — the roots, the extensions, the lexicon's words, the price of a rule, the addresses — was written by opening the file, which is the one instruction the framework still gives about a file of the specification rather than about an operation.

The value is judged by the reading that judges the file: a candidate configuration is built and handed to the same object every other reading of this project constructs, and the write happens only where that object accepts it. So a value this refuses is a value the next check would have refused, in the same sentence, and the forms an earlier version of the format used are refused here with the conversion named as `FR-SPEC-170` asks — without this operation holding a second copy of what a setting may be.
What is written back is the file as it was read with one key replaced, for the reason `FR-SPEC-150` writes a declaration that way: a project keeps its lexicon, its roots and its rules in one file, and a write of one of them is not a rewrite of the rest.

### FR-SPEC-280 — A name no setting carries is refused at the write

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: [FR-SPEC-270]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/setting.py]
tests: [tests/setting-smoke.sh]
created: 2026-11-17
```

Where the name given is no setting this operation writes — one the format does not define, the one an operation of its own declares, or a setting of settings named without the one inside it — the operation that writes a setting **shall** refuse it and name what it found.

**Rationale.** The pair of `FR-SPEC-160`, for the same reason: a name is refused before the file is opened, and the refusal says which of the two it was rather than only saying no.
The areas are the one key this operation does not write, because `FR-SPEC-150` writes them with a refusal of its own that reads the name against what an identifier may carry and against what the project already declares; two ways into one key is how one of them comes to be the way that skips a check.
A name the format does not define is refused rather than written, because a key nothing reads is a setting a project believes it has.

### FR-SPEC-290 — A section of a prose document is replaced by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/rewrite-prose-smoke.sh]
created: 2026-11-17
```

Given the name of a prose document of the specification, the heading of one of its sections as that document spells it and the text, one operation **shall** replace the body of that section, where that body is prose of the document's own rather than a table or the sections standing under it, leaving every other section of that document and every other document as they were.

**Rationale.** The documents that say what the system is — the introduction and the overview the standard describes as sections of their own — are the last prose of the specification an agent could only write by opening the file, which is what `INV-SPEC-210` was written against. What a section says is still authored: this replaces a body with the text it is given and composes nothing.

The heading is given as the document spells it rather than chosen from a list the operation carries, because the headings are the project's own: this repository writes `## Purpose` where the starter a target receives writes `## 1.1 Purpose`, and a project writing its specification in another language writes its own word. A section the document does not carry is refused rather than opened, because the sections of these documents are their structure and structure is authored.

Two bodies are not this operation's, and the condition in the statement is what keeps them: a section that holds other sections, where a body replaced would take them with it — which is the top heading of every document; and a body that is a table, whose rows the operation that writes them writes, which is the glossary's table of terms and the verification document's table of suites. A record is kept out by what the statement already says — the body is prose of the document's own — and by which documents this operation accepts, `FR-SPEC-300` taking the constitution's articles out of them.

A fenced block is not among them. One was refused at first as a record standing in its own metadata block, which asserted what nothing had checked: no prose document of this specification carries such a block, nor do the articles of this repository's constitution, and what the refusal did reach was a prose section showing an example (ADR-0114, which withdraws that part of ADR-0113).

### FR-SPEC-300 — An article of the constitution is written by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/article.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/article-smoke.sh]
created: 2026-11-18
```

Given a title, the body of the article and the reason for it, one operation **shall** write that article under the next free number no article of the project's constitution carries and record the amendment that file's own procedure requires — the day, the version a minor bump takes and the reason — answering with the identifier it wrote.

**Rationale.** The articles are records rather than prose, and the operation that replaces a prose section replaces an article's body today: `FR-SPEC-290` accepts the constitution among the documents it writes, and the articles of this repository carry no metadata block for that operation's guard to find, so a call naming an article's heading changes what the article says and leaves the file with no line in its log and no version bumped — in breach of the article that governs the file.

The amendment is written by the same call for that reason: a constitution carrying a new article and no record of the amendment is a file in breach of itself, so half of this act is a damaged file rather than a smaller result. What stays a person's is what `SRS-DD-ART-130` leaves them — the ratification, which is the commit, and the reason, which the call carries as text.

The number is read from the file rather than carried by the operation, because the method numbers a project's articles by the project alone; the step between them, the heading they stand under and the shape of the log are the project's too, and each is found in the file as it stands rather than written in the form this repository happens to use.

No file is opened where a project keeps none: `SRS-DD-ART-130` has the framework write no article and ship no such file and `FR-INIT-390` keeps the installer out of it, so a project with no principles of its own is answered rather than given a constitution nobody asked for.

### FR-SPEC-310 — A recorded measurement is written by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/read/check.py, skeleton/specs/50-verification.md]
tests: [tests/measured-smoke.sh, tests/unmeasured-smoke.sh]
created: 2026-11-18
```

Given a requirement of the specification, what was measured and the day it was measured on, one operation **shall** write that row above the rows the verification document's table of recorded measurements already holds, leaving each of them as it was, and answer with the requirement it wrote under.

**Rationale.** This is the last table of the specification an agent could only write by opening the file. The operation that replaces a prose section refuses a body holding a table, so `FR-SPEC-290` is no way in, and the table beside it has had one since `FR-SPEC-190`.

The section is the format's from here rather than this repository's. `SRS-DD-ART-050` has verification by `D`, `I` or `A` carried out as the verification document describes rather than by assertion, and the framework shipped nowhere to record it: the starter a target receives carried no such section, so the one project keeping the table was the one that wrote the article. The table is found by the shape of its rows, as the glossary's is under `FR-SPEC-220`, so a project whose document is in its own language is written into as readily as this one.

The row goes above those already there, newest first as the baseline log reads, and a measurement retaken is a row of its own rather than a correction of the old one: the older row is what the newer one is a change from, which is why `FR-GND-590` appends rather than replaces in the register. What was measured, and how, is a sentence nobody computes — the operation takes it as the caller's words and writes the day beside it.

### FR-SPEC-320 — A measurement of a requirement a suite asserts is refused at the write

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-310]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/ops/base/address.py]
tests: [tests/measured-smoke.sh]
created: 2026-12-03
```

Where the requirement named is one the specification verifies by test,
the operation that records a measurement **shall** refuse the write,
naming the operation that records a decision as where a figure that
settled a design is written.

**Rationale.** `SRS-DD-ART-050` has verification by `D`, `I` or `A`
carried out as the verification document describes rather than by
assertion, and a requirement with `verification: T` asserted by the suite
its `tests` field names. A measurement recorded against such a requirement
is therefore never what establishes its conformance, whatever the sentence
says, and the table `FR-SPEC-310` writes into is the wrong file for it.

The refusal reads one field of the record the call already resolves, and
never the caller's sentence. `FR-SPEC-310` resolves the named requirement
at the write, so the method is in the operation's hand before the row is
composed; what was measured stays the caller's words, uninspected, as that
requirement has it. This is also the only boundary a machine can draw: a
figure that settled a design recorded against a `D`, `I` or `A`
requirement is not detectable, because there a measurement is the right
kind of content for that file and only the sentence differs.

It names where the figure goes rather than only refusing. The write had no
other home when this was written, and a refusal that routes nowhere is
answered by editing a file; `INV-SPEC-210` is why what it names is the
operation and not a path.

Three of the seven rows this repository's table held on 2026-12-03 were
`FR-CI-240`'s, verified by test, and all three carried the figures that
settled the width of its pool — the plateau near 8 and the 3.2x — which
`ADR-0123` is the record of.

### FR-SPEC-330 — A measurement recorded against a requirement a suite asserts is taken out by an operation

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-210]
depends_on: [FR-SPEC-310]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/unmeasured.py, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/unmeasured-smoke.sh]
created: 2026-12-03
```

Given the identifier of a requirement the specification verifies by test,
one operation **shall** take every row the verification document's table
of recorded measurements holds for it out of that table, leaving every
other row as it was and answering with the requirement it took them from,
and refuse the call where that requirement is verified by demonstration,
inspection or analysis.

**Rationale.** Without this the rule beside it is a prohibition nothing
can satisfy. The table has only ever been appended to — a measurement
retaken is a row of its own and never a correction of the old one, which
is `FR-SPEC-310`, and the register appends for the same reason under
`FR-GND-200` — while `FR-SPEC-240` takes records out of files rather than
rows out of tables. The only way to clear a reported row was to edit the
document, which is what `INV-SPEC-210` is written against.

The condition is what keeps the append-only grain where it earns its keep.
A row recorded against a requirement verified by `D`, `I` or `A` is
evidence, and the older one is what the newer is a change from; a row
recorded against a requirement a suite asserts is evidence of nothing, so
taking it out removes no history anybody would compare against.

No condition is put on the history, unlike `FR-SPEC-240`, which refuses a
record a commit carries. A published identifier is an address other
records point at; a row of this table is addressed by nothing, which is
the same silence the rule beside it ends. The three rows this was written
for are in the history already, and a condition on it would leave them
where they are for good.
