# Open issues

Discrepancies between the specification and the code, unfinished work, unresolved questions.
Each question is a record of the shape *Open question* in `srs-dd/standard.md` gives it: what is being asked, what it is about, and the decision it needs.
A question the maintainer settles keeps its number and says so in its status, and `srs-dd/spec` moves the settled ones into `specs/archive/` when this document has grown.

## Q-010 — The graph cannot be pinched

```yaml
status: open
about: []
settled_by: []
created: 2026-08-08
```

**Found:** while reviewing the explorable graph.

**What diverged:** a limit of FR-VIEW-110, deliberate at the time and never written down.
One finger pans and a wheel zooms, but two fingers do nothing — a touch device can move the graph and not scale it.

This entry carried a second limit until 2026-08-11: `order_layers` anchored a node on the layer immediately above, so a requirement deriving from something two layers up fell to the end of its own layer.
ADR-0012 removed that layout, and the defect went with it.

**Decision needed:** whether pinch zoom is worth code.
It is a pointer handler counting two contacts.

## Q-020 — A requirement with no links at all is not in the graph

```yaml
status: open
about: []
settled_by: []
created: 2026-08-11
```

**Found:** while grouping the graph by area.

**What diverged:** FR-VIEW-060 promises a graph of the links between requirements grouped by area, and `build_graph` takes its nodes from the edges — so a requirement no link touches is absent from the drawing rather than standing in it alone.
Under the layered layout that was one box fewer in a row of sixty-five and nobody could have seen it.
In a lane it is a gap in a column, and a gap at exactly the requirement worth noticing: one that rests on nothing and that nothing needs.

**Why it is recorded rather than fixed:** this specification has no such requirement — every one of them carries at least one link, which the `unlinked` rule keeps true — so nothing that ships is wrong.
Still true on 2026-09-08 at 213 requirements: a strict run reports no `unlinked` finding, and nothing here is `withdrawn`.
What the drawing does with one was run rather than read on the same day — a fixture of three requirements, two linked and one standing alone, renders a page that carries the island in the census, in the list and in its own article, and leaves it out of the graph.
What is unresolved is what a project in that position should see, and the answer is not obvious: a fresh install spends its first weeks with a specification that is mostly unlinked, and a drawing that reserved a row for every one of them would be tall and empty at exactly the moment it is first opened.

Since 2026-08-12 the question has a second half.
A `withdrawn` requirement is deliberately outside the `unlinked` report (FR-CHK-150) because it has no link left to forget, and one that nothing ever pointed at is invisible in the drawing for the same reason as any other isolated requirement.
Whatever is decided here, the two should agree: a requirement the checker has stopped asking about is a poor candidate for a lane of its own.

**Decision needed:** draw every requirement and let the unlinked ones stand in their lane as islands, or keep the drawing to what has links and say so on the page next to the count of what was left out.

## Q-030 — Calibration is built at a fraction of what the concept describes

```yaml
status: open
about: []
settled_by: []
created: 2026-08-20
```

**Found:** while planning the grounds layer.

**What diverged:** the concept the layer is built from weighs a judgement by its author's measured accuracy, after Cooke's method — calibration questions with known answers, experts scored against them, opinions combined by that score.
What FR-GND-210 builds is the half that needs no programme: how many of an author's verdicts a later measurement reversed.
It answers whether this person has been right before, and nothing else.
No rule weighs a class III verdict by it, and the register has no way to acquire calibration questions in the first place.

**Why it is recorded rather than fixed:** the missing half is an organizational undertaking — somebody writes the questions, somebody runs them, somebody keeps the scores — and none of that is a file format or a rule.
No amount of code here produces it.

**2026-09-08.** Half of this is already decided, and not where the entry looks for it: the rationale of `FR-GND-210` says the weighting needs calibration questions and a programme to run them, and calls the reversal count its affordable half.
What is missing is the layer's standard — the word calibration does not occur in `srs-dd/grounds.md` at all, so a reader comparing the concept with the register meets the gap exactly where no note is.

**Decision needed:** say in the layer's standard that calibration stops at the reversal count and the weighting is deliberately not attempted; or carry the fuller model as intended work and name what a project would have to run to get it.

## Q-040 — A hypothesis carries one number where the concept carries two

```yaml
status: open
about: []
settled_by: []
created: 2026-08-20
```

**Found:** while reviewing the grounds standard against the concept it is built from.

**What diverged:** the record format has `refuted_if` and nothing else numeric.
The concept has two numbers and says plainly that confusing them is expensive: the target magnitude is what the thing is being built for, the refutation threshold is the line below which the claim is false, and a result landing between them neither supports nor refutes — it says the claim survived and its magnitude was wrong.
That middle band cannot be expressed here at all, and `srs-dd/grounds.md` demonstrates the collapse in its own worked example, where the statement claims three studios in ten and `refuted_if` fires below the same 0.30.

The cost is not that a number is missing.
It is that a measurement in the middle has no name, so it reads as support to whoever compares it against the threshold and as failure to whoever compares it against the target — and both are looking at the same row of evidence.
The concept's example is exactly this case: 19% measured against a 15% floor and a 30% aim, where what actually happened was that the pricing built on 30% had to go back for review while the hypothesis itself stood.

**Why it is recorded rather than fixed:** a second number is a new key on the hypothesis record, and no requirement prescribes one.
Writing it into the standard alone would describe machinery nothing obliges, and the format is the one thing that cannot be quietly corrected later — a key may be added but never renamed, and this register ships to other projects.

**Decision needed:** give the hypothesis record a `target` key beside `refuted_if`, with a rule that the two are not the same number and a verdict of its own for the band between them; or state in the standard that the register records only the refutation line and that the target lives in the plan it justifies, naming where; or accept the collapse and say so, so that nobody reads the single number as if it were the aim.

## Q-050 — Whether the specification could live in a database

```yaml
status: open
about: []
settled_by: []
created: 2026-08-20
```

**Found:** raised by the maintainer.

**What is being asked:** keep requirements in a database rather than in markdown files, and put a real editing interface on top of it.

**What the argument actually is, and it is sharper than "concurrency".** Identifiers are allocated per branch: `srs-new` picks "the next free one in the area" by reading the file in front of it.
Two branches authoring at once therefore pick the same number, and the collision is not an accident of timing but the design.

Worse than a conflict, and this was run rather than reasoned.
Two branches each adding `FR-CORE-050` to the same file, one near the top and one at the end, **merge cleanly**: git reports no conflict and exits 0, because the texts do not overlap.
What lands is a specification with the number twice.
Nobody is asked to resolve anything, so nobody knows there was anything to resolve.
Re-run 2026-09-08 on a fresh pair of branches forked from one base, one inserting `FR-CORE-050` in the middle of the file and the other appending it: still exit 0, still no conflict, still the number twice.

What catches it is the gate afterwards: `FR-CHK-010` reports `identifier FR-CORE-050 is already used at specs/10-fr-core.md:6`, naming both occurrences, and the build fails on a branch that was already merged.
Resolving it then means renumbering one side, which is permitted — `INV-SPEC-010` binds a *published* identifier, and one that never left a branch is not published — but choosing which side moves means understanding what both requirements say.
That is not work a product manager will do, and asking them to do it is how a specification stops being theirs.

**What the argument proves, and what it does not.** It proves a central point is needed.
It does not prove that point must also be the store:
allocation and storage are separate axes, and the collision sits on the first one.

**What it collides with, by name.** `NFR-SPEC-020` says the specification shall be stored as markdown files a review tool diffs line by line, "with no database and no build step between the author and the file".
This is not an addition to it; it is its reversal, and taking the idea up means withdrawing or superseding that requirement rather than working around it.
What hangs off it is worth listing before anyone decides, because none of it is decoration:

- a requirement change is reviewed today in the same pull request as the code it governs, by a tool that already exists and that nobody has to be taught;
- history is git's, which is what lets the checker read baselines from tags and lets `INV-SPEC-040` mean anything;
- the two generated files are compared byte for byte by a gate, which needs a text the generator and the reader agree on;
- `NFR-SPEC-010` keeps the tooling to the standard library, and a database ends that whether it is embedded or served;
- `INV-SPEC-070` stands on it by name — a line breaks where the meaning breaks *because* a review tool diffs the file line by line, and that rule has nothing to govern once the store is rows.

**Three doors, and the expensive one should be opened last.**

*Allocate centrally, store in files.*
One small service hands out the next number per area and records that it did.
Files stay the source of truth, review tooling is untouched, git remains the history, and the collision this issue is about stops happening.
It answers nothing else — two people editing the same requirement's text still meet an ordinary content conflict.

*Keep product managers off branches altogether.*
The interface is the only way they touch requirements; it writes to one branch on their behalf and engineers merge.
There are then no parallel requirement branches to collide, no git in front of anyone who should not be looking at it, and the store is still files.
This is the shape closest to what is being asked for, and it costs a service and a UI rather than a migration.

*Move the store.*
A database holds the requirements and the files are generated from it, or abandoned.
This is the only door that gives row-level locking across a large team and offline editing with server-side merge — and the only one that ends the four things listed above.

**Decision needed:** which of the three doors, and the question that separates them is not how much concurrency there is but who is expected to hold a branch.
If the answer is "not product managers", the second door is enough and the specification survives intact.
If the store must move, then which requirement replaces `NFR-SPEC-020`, and what it promises instead about review, history and the gate.

## Q-060 — Four of the register's five kinds have no file

```yaml
status: open
about: []
settled_by: []
created: 2026-08-22
```

**Found:** while building the reconfirmation criterion.
Narrowed on 2026-08-23, when the first records were written.

**What diverged:** ADR-0018 decided, on 2026-08-19, that this repository would keep a grounds register of its own — option 3 of three, chosen over "ship the layer, do not use it here" on the ground that a format never held by a real entry is a format whose first real entry will want a rename.

**What landed:** `grounds/10-h-authoring.md` now holds `H-010` and `H-020`, written and owned by the maintainer, and the dashboard counts them.
The argument ADR-0018 made is served: the format has held real entries and wanted no rename.

**What is still open:** there is no `00-ideology.md`, no `01-frames.md`, no `02-unclaimed.md`, no `03-bets.md` — not empty files, no files.
A target installing the layer receives all four as scaffolding; the repository that ships them has one file of its own.
The ideology is the loudest absence: the standard calls it what the hypotheses are confirmed *for*, so a register holding hypotheses and no ideology confirms them for nothing written down.

**What will not notice:** `tests/grounds-check.sh` asserts that the checker accepts the register strictly and that the committed dashboard matches a fresh run.
Both now hold of a register with two hypotheses in it, which is better than holding vacuously of an empty one — but they hold just as well of a register missing four kinds.
The suite still cannot tell a kind deliberately left unwritten from one nobody got to.
Unchanged on 2026-09-08: a fresh run of the dashboard still reads `0 ideology, 0 frame, 2 hypothesis, 0 bet, 0 unclaimed`, while the specification grew by 28 requirements in 0.16.0, not one of which carries a bet.
Moved on 2026-09-18, by one file: `03-bets.md` exists and holds twenty-one bets, `B-010` to `B-210`, every one on `H-030`, so the dashboard reads `0 ideology, 0 frame, 3 hypothesis, 21 bet, 0 unclaimed`; the ideology, the frames and the unclaimed list are still no files, and every bet is on the one hypothesis about the documentation rather than on any of the 236 requirements that predate it.
On 2026-09-30 the dashboard reads `0 ideology, 0 frame, 4 hypothesis, 28 bet, 0 unclaimed`: a fourth hypothesis, `H-040` in `grounds/12-h-procedures.md`, carries seven bets on the procedures, the other twenty-one are still on `H-030`, and the ideology, the frames and the unclaimed list are still no files.

**Decision needed:** whether the other four kinds are wanted here at all.
The two halves are not alike.
An ideology and a frame say what this project is for and what it will not do, and nobody but the maintainer can say either.
A bet and a declaration follow from requirements that already exist and are written by whoever works the register — `FR-GND-500` bars an agent from inventing a hypothesis, not from recording a bet on one.
If the kinds are not wanted, the gate should say so out loud rather than passing in silence, and that part is ordinary work.

## Q-070 — Documents outside a repository, and whether they want a tool of their own

```yaml
status: open
about: []
settled_by: []
created: 2026-09-18
```

**Found:** a working note, written after the landing page was specified (ADR-0027, `FR-DOC-010` to `FR-DOC-210`) and no requirement of that area named a file under `tools/` — the checks it needed are two suites under `tests/` — recorded here on 2026-09-20 and the note discarded.

**What is being asked:** whether the way the landing page is described — the cut into sections recorded as a decision, each section owing its reader something and naming the sources it restates, everything machine-readable held by a test, and currency a hypothesis with a threshold (`H-030`) — should become an instrument of its own for documents that live where there is no code, no specification and no git in front of the author: a company policy over laws and decisions, an onboarding over configuration and an org chart, an API description over code and schemas, in a wiki or a cloud editor.

**What is already settled.** Inside a repository that carries the framework, nothing is missing: any document can be described today with an area of its own, a requirement per section and its checks under `tests/`, and the everyday rule `FR-DOC-200` states — re-read the section when a source it restates moves — rides on the blast radius the links already compute.
The four principles are not the open part; they are written in the DOC area's rationales.

**Decision taken 2026-09-20:** not a separate instrument while the question it shares with every idea of a product for people outside git — who holds the branch, and how a change reaches a document nobody edits in a repository — stays unanswered.
Until then the instrument for such a document is this framework installed where the document is put by somebody's hand.

**What stays open, and would have to be answered first:**

- A source outside git — an article of a law, a record in a directory, a schema kept elsewhere — is a link no checker resolves. Whether it wants a layer of external sources of its own, each carrying the date it was last read against, the way a hypothesis carries a term.
- A document with no single owner: whose decision the cut into sections is.
- Documents that are meant to drift — a log, a changelog, a protocol — where what can be described is the form of an entry and not a set of sections; a different shape, and possibly a different instrument.

What would be measured, if this were ever taken up, is drafted and not recorded, by the register's rule that a threshold and an owner are set by whoever will answer for the measurement: the currency of a described document against an undescribed one on another corpus, the hours a first description costs per thousand words, and the share of sections whose sources the author named rather than an agent inferred afterwards.

## Q-080 — Releases on the forge, and when to start them

```yaml
status: open
about: []
settled_by: []
created: 2026-09-19
```

**Found:** raised by the maintainer, after the first release whose changelog section was held to the installer's summary by a test.

**What is being asked:** whether the framework's releases should also be published as releases on the forge — a page per `vX.Y.Z` tag with notes, the source archives the forge attaches itself, a "latest" mark, and the releases box on the repository's front page.

**What it does not touch.** Nothing the tooling does depends on it.
Installs and upgrades clone by tag — `git clone --branch vX.Y.Z`, `srs-dd/spec upgrade --ref` — and a release page is a page for people over a tag that already exists.
Starting or not starting changes no procedure and no requirement.

**What would have to hold when it starts, settled now so that the decision is not re-derived:**

- The notes are the `## [X.Y.Z]` section of `CHANGELOG.md` and nothing else, extracted the way `tools/srs_init.py` parses it for an upgrade; a second text written for the page is a second source of truth for the same release.
- The pipeline publishes on a pushed `v*` tag and only then, so that `CON-SPEC-030` stands — the maintainer tags, the pipeline reacts — and refuses where the tag's number is not the version `srs-dd/tools/srs_check.py` prints, which is the mistake a hand-made release makes most.
- `spec/v*` tags are not releases; the trigger filters them out, or `INV-SPEC-030` is broken by the forge on the maintainer's behalf.
- Tags are annotated from then on — the ones made before that are lightweight and stay so.
- The older sections in `CHANGELOG.md` can be published for their tags after the fact in one pass, so that the page does not open with a single entry.

**Decision taken 2026-09-19:** not before 1.0.0.
A release page is a claim to be read by strangers, and the first part of the version is still zero; the first `1.` is the maintainer's claim that the shape has settled, and the releases page starts with it.
What stays open until then is only the order of the two acts on that day — the requirement in area CI with its test on the extraction, and the step in `srs-release` that says what the pushed tag will cause.

## Q-090 — Decisions that chose a mechanism before FR-SPEC-030 do not say how it works

```yaml
status: open
about: []
settled_by: []
created: 2026-09-24
```

**Found:** by the audit before baseline 0.20.0.

**What diverged:** FR-SPEC-030 obliges a decision that chose an algorithm or a mechanism to describe it in words — its steps, the invariants it keeps, the inputs where it stops working — and says nothing of when the decision was written.
Of the decisions under `specs/adr/`, only those that chose a mechanism from 2026-09-24 on — ADR-0031 and ADR-0033 to ADR-0038 — have a *How it works* section; those written before it that chose a mechanism, ADR-0019 and ADR-0026 among them, describe the choice and not the mechanism, and by the letter of the statement they do not conform.

**Why it is recorded rather than fixed:** a decision is the record of what was decided when it was decided, and adding a section to it afterwards changes that record; narrowing the statement to decisions written from now on is the other way out, and it is a change to what the requirement obliges.

**Decision needed:** narrow FR-SPEC-030 to decisions recorded from 2026-09-24 on; add *How it works* to the earlier decisions that chose a mechanism, as dated notes the way ADR-0012 carries one; or leave both as they are and let the statement stand as the rule for what is written next.

## Q-100 — The framework leans on code where it means any file

```yaml
status: open
about: []
settled_by: []
created: 2026-09-25
```

**Found:** while the rule for where an annotation stands was being reworked and was found to have been designed around the tooling's own language; `CON-SPEC-040` and ART-080 were written the same day, and each item below is a place where the framework does not yet hold to them.

- `code_extensions` defaults to programming languages only (`.py`, `.ts`, `.tsx`, `.js`, `.swift`, `.kt`, `.go`, `.rs`, `.java`, `.c`, `.cpp`, `.h`, `.m`, in `srs-dd/tools/srs_check.py`), so an annotation in a document or a diagram source is not read unless the project extends the list, and nothing tells it to.
- `code_roots` defaults to `["src"]`, the layout of a code repository.
- The standard says `code` is where a requirement is realized and `tests` what verifies it, and never says what they hold when the files are documents or diagrams — the names are service tokens and stay, but a reader of a documents project has to guess that `code` is theirs too.
- A format that takes no comment — an image of a diagram, JSON, a binary file — cannot carry an annotation, so a realized requirement whose only file is one of them draws `annotation-unpaired`, and the standard names no way out; `exempt` is for a requirement met by the absence of code — a prohibition — which this is not.

**What stays open:** each item is a change to the standard or to a default, and none is made yet; the defaults reach every target at its next install, so each is settled with the upgrade note it needs.

**Settled for the architecture layer, 2026-10-06:** a project made of documents gets no architecture layer at this stage. The layer's readings — the dependencies it computes from imports, the draft cut it offers over files no part carries (`FR-ARCH-540`), the recovery procedure (`FR-SKILL-520`) — are written for code, and the maintainer chose that over widening `code_roots` and `code_extensions` for every target's next install. The four items below stay open for the specification itself, where the question is not the same: a specification of documents is the case `CON-SPEC-040` was written for.

**Decision needed:** for each of the four, the change — widen the default extensions and roots, say in the standard what `code` and `tests` hold for a document or a diagram, and give a file that takes no comment a way to be paired — with the upgrade note each needs; or narrow `CON-SPEC-040` to say the framework serves code repositories and leave the defaults as they are.

## Q-110 — A scanner for secrets in the gate

```yaml
status: open
about: []
settled_by: []
created: 2026-09-25
```

**Found:** when SRS-DD-ART-100 was written: the rule is text, and text is what a measured agent follows least.

**What is being asked:** whether the CI templates in `ci/` should run a secret scanner — gitleaks or an equivalent — over every push, so that a credential committed by mistake is refused rather than found later.

**What stays open:** a scanner is a dependency of every target's pipeline, which ART-040 asks an ADR for, and its false positives on fixtures and examples need a way to be excused that does not become the habit.

**Decision needed:** whether the pipeline starters run a scanner at all and which one, recorded as the dependency ART-040 asks a decision for, with the way a false positive on a fixture is excused; or that SRS-DD-ART-100 stays a rule of text and the starters carry none.

## Q-120 — The specification's own status vocabulary is enforced and nowhere stated

```yaml
status: open
about: []
settled_by: []
created: 2026-10-27
```

**Found:** while FR-ARCH-035 was being written for the same gap one layer over.

**What diverged:** `srs-dd/tools/srs_check.py:478` refuses a requirement whose `status` is not one of the six, and `:483` one whose `verification` is not one of the four.
Neither check carries an `implements:` annotation and no requirement states either reading: the CHK area says nothing of the two vocabularies, and a search of every statement for the words of the message returns FR-CHK-170 — the missing key — and nothing else.

The second half is the lists themselves.
FR-SPEC-070 names, among the values a standard must name, the requirement types, the verification methods and the layer's statuses, and not the specification's own statuses; `tests/standard-vocabulary.sh` accordingly compares the standard's *Types* line and the table of methods in `specs/50-verification.md` with the tool's tuples, and the status row of the required-keys table (`srs-dd/standard.md:118`) with nothing.
One thing is held about those six: the page must have a colour for each.
For the architecture layer both halves are held — FR-ARCH-035 states the reading and FR-SPEC-070 ties the standard's status row to the checker's tuple — and that asymmetry is how this was noticed.

**Why it is recorded rather than fixed:** an identifier written and then not wanted stays dead for good, so the numbers are not spent before the maintainer wants the requirements, and the behaviour has been right since the checker's first version, so nothing ships broken while this waits.

**Decision needed:** whether the two readings get a requirement each in the CHK area, the mirror of FR-ARCH-035 and written through the authoring procedure; whether FR-SPEC-070 is widened to name the specification's own statuses, which costs one clause there and one comparison in the suite; or whether both stay as they are, on the ground that a list this old has not drifted yet.

## Q-130 — Whether a project is told to put the command on its PATH

```yaml
status: open
about: []
settled_by: []
created: 2026-10-28
```

**Found:** while the shipped guides and procedures were being switched from the tools to the command.

**What is being asked:** the command is reached as `srs-dd/spec <operation>` — a path, from the root of the project — and every instruction the framework ships names it that way.
A name on `PATH` would make it `spec <operation>` instead, which is what a person types twenty times a day.

`NFR-DB-010` is the constraint, and it does not forbid this: it refuses an installation step — a console script, a package manager, metadata — and says in as many words that a name on `PATH` is a convenience somebody may add, never the way the command is reached.
So the question is not whether it is allowed but who does it and where it is written: a line in `docs/` showing an alias or a symlink the reader may make themselves; an offer in the installer's report, which then names something it did not do; or nothing at all, on the ground that an instruction naming `spec` would be wrong for every reader who did not take the offer.

**Why it is recorded rather than decided:** the shipped prose has to name one spelling, and the migration that is naming it is the moment the question arises — but an instruction that works only after a step the framework cannot verify is the failure the `PATH` idea is supposed to spare anybody.
Nothing is blocked: the prose names the path, which works in every project on the day it arrives.

**Decision needed:** whether `docs/install.md` gains a line about an alias of the reader's own, and whether the installer's report mentions it; or whether the framework says nothing and the path is the only spelling it ever writes.

## Q-140 — Whether a project's own call of a tool survives the move into the package

```yaml
status: settled
about: []
settled_by: [ADR-0082]
created: 2026-10-28
```

**Found:** while the first tool was being made callable so that its operation could stop delegating (ADR-0078).

**What is being asked:** the tools' code is to end up in `srs-dd/tools/srs_cli/`, which the engine's own `srs_cli.tools` says in as many words it is waiting for.
When a tool's file moves there, `srs-dd/tools/srs_check.py` either stays behind as a few lines that call the operation, or stops existing.

A project that installed the framework before the command has the tool's own path in its hook, in its pipeline, and in whatever scripts of its own it wrote, and `FR-INIT-290` keeps the installer out of a hook that exists, so nothing of ours can rewrite them.
The upgrade notes of 0.26.0 promise, in writing, that every command already written into a project's files keeps working.
Three answers: the paths stay as shims and the promise holds for good; they stay for one release and go with an upgrade note that says so, which is a deprecation with a date; or they go at once, and the note that promises otherwise is rewritten before the release carries it.

**Why it was recorded rather than decided:** it is outward-facing and it cannot be taken back for whoever has already upgraded — a project whose hook stopped working finds out at its next commit, and the framework is the thing that broke it.

**Decided:** 2026-10-28, by the maintainer — the paths go with the move and nothing is left behind at them.
There is no installation of this framework that its own maintainer did not make, and an upgrade in one of those is carried out by an agent that can open a hook and rewrite the line; a file kept at the old path for a reader who does not exist would keep the old spelling working, and a spelling that works is a spelling somebody writes, which is the half of `INV-SPEC-180` no checker reaches.

**What is left to do, before the release that carries the move:** the upgrade note promising that every command already written into a project's files keeps working says instead that a call by a tool's own path becomes a call of the operation, and names the installer's report as what says so per project.

## Q-150 — What rules the tools obey once they are inside the engine's package

```yaml
status: settled
about: []
settled_by: [ADR-0069]
created: 2026-10-28
```

**Found:** carrying the first tool into `srs-dd/tools/srs_cli/` after the gate became a call.

**What is being asked:** the twelve tools under `srs-dd/tools/` are to end up as modules of the engine's package, which is what `srs_cli.tools` says in as many words it is waiting for and what `ADR-0078` left as its own act.
`tests/lint.sh` lints that package by directory, and says why in its own words: the engine is linted whole "so a module added to it is covered without this file being edited, and the tools written before the rules existed are left alone deliberately".
A tool moved into the package is therefore linted by the rules it was never written to.

Measured on the record shape, the smallest and most-depended-on of the twelve: 51 findings under the declared configuration — 26 missing annotations, 11 docstring rules, 5 printf formattings, and one each of `C901`, `PLR0912` and `PLR0915`, which no edit answers without splitting a function inside the parser every checker reads a block through.

**Why it is recorded rather than decided:** the three ways out are a rule of the project, not an engineering detail, and two of them are things this repository forbids doing quietly.
Excluding the moved files from the lint is weakening a check to get past it, which `srs-build` refuses in those words and which would also contradict what `tests/lint.sh` says it is for.
Rewriting each tool to the engine's rules as it moves is the honest form and costs, per tool, a full set of annotations and at least one function split in code nothing else here would touch — and `PY-140` of this repository's working rules says an old tool's idiom is converted as a decision of its own and never inside an unrelated change.
Leaving the tools where they are keeps the two populations apart by directory, which is what the lint's own sentence describes, and leaves `delegate`, `spawn`, `switches` and the name-resolving import in `srs_cli.tools` in place for as long as that holds.

**What the rest of the move costs, measured the same day:** 1 029 references to the tools by path — 576 in `specs/`, 362 in `tests/`, 66 in `srs-dd/`, 17 in `arch/`, 7 in `docs/` and 1 in `grounds/`.
Of the ones in `specs/`, 274 are `code` and `tests` fields, which a path rewrite answers and the checker verifies; most of the rest are dated narrative inside rationales and decisions — what was true when it was written — and are not rewritten at all, which makes that half a reading rather than a substitution.
In `tests/`, the labs that copy a tool must copy the package it now imports: one shared helper beside `absent` served every one of them.
The installer's own tuple loses the moved file and the engine's walk picks it up; its reading of a target's version must keep looking at every layout a target may have been installed in.

**Decided:** 2026-10-29, by the maintainer, and not for the first time — each tool is rewritten to the rules the package is linted by, in the same change as its move.
Neither of the other two was ever open: the lint's own scope sentence says the engine is linted whole, and a check is not weakened here to get past it.
So a tool's move is one change with three parts — the file into the package, the file rewritten to the rules, and every `code` field, lab and document that names it — and a tool that has not moved stays in its own idiom until its turn (`PY-140` of this repository's working rules).

**What is left to do:** the twelve, smallest first, with the measurement of each kept so that the next one is estimated and not guessed.

**Measured on the model, 2026-10-29**, the second of them: 801 lines reporting 219 findings — 80 of the annotation family, 24 `UP031`, 41 docstring rules, 30 `PTH118` and its own — and 1 017 lines afterwards in nine types where they had been thirty-five functions and twelve module constants, the published reading unchanged as a document. Beside the file: 24 `code` fields, eight suites, four documents and the forms inside `E-110`. No rule of the two was rewritten: the reading is the same one, and the model a run prints was compared with the previous commit's byte for byte.

**Measured on the checker, 2026-10-29**, the first of the four that are a command and a library at once (`ADR-0090`): 1 241 lines reporting 297 findings under the declared configuration — 89 `UP031`, 94 of the annotation family, 15 `PTH118` and its own, five `C901` with three `PLR0912` and two `PLR0915` — and 1 766 lines afterwards beside a plugin of 48, the reading and the judgement in eighteen types where they had been thirty functions and forty-two module constants. Beside the file: 49 `code` fields, eighteen suites, five documents, one procedure and the forms inside `E-010`.

## Q-160 — Which requirements a plugin carries once every tool is one

```yaml
status: open
about: []
settled_by: []
created: 2026-10-29
```

**Found:** moving the upgrade into the operations directory.

**What is being asked:** `NFR-SPEC-010` and `CON-SPEC-030` name the tooling as a set, `INV-SPEC-100` obliges their `code` fields to name every member of it, and `tests/code-field-sets.sh` computes both sets off `tools/` and `srs-dd/tools/` — the engine's own modules excluded, because the package is held to the floor and to the lint instead.
A command that moves into a plugin leaves both fields by moving, and `ADR-0085` lets it, widening the scan that proves the second so that it reads the package anyway.

That holds while most of the tooling is still tools. When the last of the twelve has moved, both sets are empty of everything but the framework-only commands under `tools/`, and two rules written over the whole tooling will be claiming four files of it.

**The options, none of them costed yet:** the two fields name every plugin, which is nineteen paths each and two annotations per module; or the two statements are reworded to the population they are actually proved over, with the means named — the floor for one, the argv scan for the other; or each rule gains an invariant of its own over the engine, and the fields stay about the tools.

**What settles it:** the migration finishing, so that the question is asked once about a set nobody expects to move again. Before that, any answer is written against a population that is still changing.

## Q-170 — What a project that declined a layer carries, once a layer's command is a plugin

```yaml
status: settled
about: []
settled_by: [ADR-0088, ADR-0089, ADR-0093]
created: 2026-10-29
```

**Found:** taking the architecture document as the next tool to move.

**What is being asked:** `ADR-0082` puts a command's code inside its plugin, and it was decided over three commands of the core — the dating command, the baseline writer and the gate — which every project gets anyway.
Three of the commands left are a layer's: the architecture document, the architecture checker and the grounds register, 5 453 lines between them.
The installer ships the layers' tools by name and only where the project keeps the layer (`GROUNDS_TOOLS`, `ARCH_TOOLS`), and it ships the engine's package by walking it, so a layer's command moved into `srs-dd/tools/srs_cli/ops/` arrives in every project whether or not that project has the layer.

Today the plugin is a dozen lines over the tool and the absence of the tool is also the refusal: `grounds`, `arch` and `arch-doc` answer "this operation has nothing to answer through" by looking for the file the installer did not copy.
With the code inside the plugin that mechanism has nothing to look at, and the refusal would have to key on the layer's checker instead — which is a smaller question than what the project is carrying.

**The options:**
1. Everything ships. A project that declined both layers carries about five and a half thousand lines of them, and each of the three operations refuses by looking for the layer's own checker. Nothing in the installer changes.
2. The engine's walk learns which plugins belong to a layer, and the installer leaves those out where the project declined it. Today's refusal mechanism is preserved exactly, and which plugins are a layer's has to be declared somewhere a reader can find — the installer's own tuples are where the rest of that fact already lives.
3. A layer's commands keep their code as tools beside the package, and `ADR-0082` is read as a rule about the core. The three plugins stay a dozen lines each and `computed` stays for them.

**Why it was recorded rather than decided:** a product decision the task implies and nobody wrote down, which is one of the kinds `SRS-DD-ART-010` reserves.
What lands in somebody else's repository is the maintainer's, and this repository treats it as a boundary of its own — the two rules at the end of `AGENTS.md` are both about it.
The first option is also the only one of the three that cannot be taken back quietly: the files are in those repositories after the next upgrade.

**Decided:** 2026-10-29, by the maintainer — the second option, with the shared library travelling whole and a layer's own plugin staying behind, and with what the tooling says about itself held to the same rule: an agent is not told about a command it cannot run.
It was a live defect rather than a design question: a target with both layers declined was measured carrying the three plugins and being offered the three operations, against two implemented statements that say declining a layer installs nothing of it (`ADR-0088`).
The guide region followed on the same day, by `FR-SKILL-970`: the lines of a layer are marked in the guide, and a project that declined it gets the region without them (`ADR-0089`).

## Q-180 — Where a tool's library half lives once its command half moves

```yaml
status: settled
about: []
settled_by: [ADR-0090]
created: 2026-10-29
```

**Found:** the same reading.

**What is being asked:** four of the tools left are a command and a library at once, and the library half has callers.
`srs_check.py` (1 241 lines) is the `check` command and also the module `srs_view.py`, `srs_view_model.py` and `srs_view_page.py` import and three plugins reach by name — `ROOT`, `SPECS`, the vocabularies, `parse_file`, `read_annotations` and a dozen more.
`srs_view.py` (1 132) is eleven operations and the reading behind them.
`srs_view_model.py` (781) and `srs_view_page.py` (1 553) are libraries with a command's flag on top.

The maintainer's instruction was that all of a command's code goes inside its plugin and that the shared parts are extracted into libraries only once every command has moved.
Taken literally, `srs_check.py` cannot move at all until then: the half that would go into `ops/check.py` is six lines, and the rest is what five other files are written against.

**The options:**
1. A library becomes a module of the package beside `parse.py` — `srs_cli/check.py`, `srs_cli/view_model.py`, `srs_cli/view_page.py` — and the plugin holds only what belongs to the call. This is the precedent the record shape already set, and it is the extraction being done while the commands move rather than after.
2. The four stay where they are until the three single-command tools have moved, and the split is one pass over all four at the end, with the libraries named then.
3. The eleven readings the viewer serves are moved one plugin at a time, each taking the code only it uses, and what is left over at the end is the library.

**Decided:** 2026-10-29, by the maintainer — the first option, and the checker moved under it the same day (`ADR-0090`).
A plugin is not something another module imports, and the reading of a specification is what four other readings are written against: it is a module of the engine, as the record shape already was, and the plugin declares the two switches and calls it.
What the move also had to settle, because a module of the engine cannot do what a tool did: the project a reading is about is a parameter, so the installer validates an adopted specification without writing a file into that repository; the one rule that needs git asks for the tags through a protocol its caller supplies; and the configuration is read when a run starts rather than at an import, which discovery performs for every plugin.

**Measured on the page, 2026-10-29**, the third of them: 1 564 lines reporting 245 findings — 77 `UP031`, 57 missing argument annotations, the docstring rules and the four functions too branched to read among them — and 1 811 lines afterwards in three types, the `Site` a reading is folded into, the `Graph` of it and the `Links` it resolves a path through, where they had been twenty-four functions and one class. Beside the file: 28 `code` fields, three suites, four documents, the element's interface and one tool fewer in the installer's list. No rule was rewritten: the page was compared with the previous version's output byte for byte in three renderings — the whole specification, a comparison against a revision, the other pages linked — and the drawing in three, the whole graph, one area and an area widened by one link.

**Measured on the viewer, 2026-10-29**, the fourth of them: 1 152 lines reporting 354 findings — 99 missing argument annotations, 91 `UP031`, 44 missing return annotations and the `PTH` family among them — and 966 lines afterwards in three types, the `Writing` an answer is made in, the `Terminal` a reading is projected into and the `Written` it is written out as a file by, with 260 lines of flags left in the tool. The eleven operations hold between one and six lines each where they held a delegation. Beside the files: 30 `code` fields, the element's carriers and interface, two cases of the engine's own suite and one of the viewer's. No rule was rewritten: all 24 readings of the command and all 26 of the tool's own flags were compared with the previous version's output byte for byte, and what differs is the specification's own text — the fields this change edited.

**Measured on the layers' reading of the model, 2026-10-29:** the two `read_model` functions were 18 and 17 lines of subprocess and are 8 and 7 lines of import, against one reading of nine lines in the model's module; three labs of the register's suite and six of the layer's stop holding a copy of the viewer, and the case for the third exit code names the module it now reads through. Every reading of the register and of the layer is what the previous version printed.

**Measured on the viewer's deletion, 2026-10-29:** 1 152 lines of flags and dispatch gone against 102 calls in its own suite and 23 in nine others retyped as operations, the installer shipping no tool outside the engine's package, and three of the engine's own cases reaching the register's tool instead. One behaviour was rebuilt rather than moved: the sentence a call naming two identifiers is answered with, which lived in the tool's parser and is now the `show` operation's, with the stray word that is not an identifier still refused as one. One went with the flags: `--link` with no page to link from, which the command's `page` cannot be asked for.

**Measured on the register's checker, 2026-10-29**, the fifth of them: 1 688 lines reporting 343 findings — 106 `UP031`, 82 missing argument annotations, 41 missing return annotations and the complexity family among them, with `validate` at 344 lines and `build_dashboard` at 182 — and 2 287 lines afterwards in sixteen types whose longest method is 46 lines, where they had been forty-odd functions over thirty constants. The flags left in the tool are 116 lines. Beside the file: 58 `code` fields, the element's carriers and its interface, three suites that read the tool's own constants, the architecture layer's reading of the register, five documents and the installer's tuple of what travels with the layer. No rule was rewritten: the nine readings of the operation and the six of the tool's flags were compared with the previous version's output byte for byte, and the one line that differs is the dashboard's own banner, which names the operation that wrote it. One question the move had to settle, because neither `ADR-0088` nor `ADR-0090` had reached it: whether a module that is a layer's own travels to a project that declined the layer (`ADR-0093`).

**Measured on the architecture layer's checker, 2026-10-30**, the sixth of them: 2 901 lines reporting 780 findings — 268 missing argument annotations, 181 `UP031`, 93 missing return annotations and seventeen readings too branched to pass, among them one of 128 lines and one of 120 — and 3 315 lines afterwards in twenty-one types whose longest method is 47, where they had been a hundred functions over forty constants. The flags and the four readings that print rather than check are 601 lines in the tool. Beside the files: 99 `code` fields, the element's carriers and its interface, the document's forty-odd calls into the tool, two suites that read the tool's own constants, one that holds the engine's package to what a declined layer leaves behind, five documents and the installer's tuple of what travels with the layer. No rule was rewritten: all thirty-one readings of the layer were compared with the previous version's output byte for byte, and what differs is what the change itself wrote — the map's banner and the part's own record. One finding the layer made of the move: a local variable named like a form made the `shape-bypassed` rule report the module, which is the rule working as designed over a name it cannot type, and the variable was renamed.

**Measured on the architecture document, 2026-10-30**, the seventh of them: 855 lines reporting 190 findings — 58 missing argument annotations, 52 `UP031`, 25 missing return annotations and two readings too branched to pass, the longest of them 79 lines — and 1 058 lines afterwards in five types whose longest method is 49, where they had been twenty-five functions over eight constants. The flags left in the tool are 71 lines. Beside the files: 25 `code` fields, the element's carriers and its interface, one suite that reads the renderer's own copy of the published set, one that holds the engine's package to what a declined layer leaves behind, five documents and the installer's tuple of what travels with the layer. No rule was rewritten: all thirty-one readings of the layer were compared with the previous version's output byte for byte, and the one line that differs is the document's own provenance, which names the operation that printed it. Two oddities of the old file were kept rather than tidied, because this change was a move: the provenance of the units is printed twice where the facts cannot be read at all, and the divergence section is computed from the declared edges alone.

**Measured on the architecture layer's design readings, 2026-10-30**, the eighth of them: the four readings the layer's tool still printed itself — the draft of a cut, the plan of a move, the price of either and the drivers behind them — were 601 lines with the flags, reporting 133 findings: 41 missing argument annotations, 30 `UP031`, 20 missing return annotations, the two global statements the collecting of an answer was built on, and two readings too branched to pass, the longer of them 124 lines. They are 586 lines afterwards in five types whose longest method is 31 — a `Design` the three that need the records read it once through, and `Draft`, `Plan`, `Price` and `Drivers` over it — and `Arch` answers six readings where it answered two. The flags left in the tool are 146 lines, and they no longer collect what a reading wrote: the sink two functions reached through a module-level global went with the readings. Beside the files: 10 `code` fields, the element's own interface, one new case of the layer's suite, and a sentence of `FR-ARCH-290`'s rationale that had named the rule table's home before the checker moved. No rule was rewritten: all thirty-one readings of the layer were compared with the previous version's output byte for byte, and what differs is the element's interface line, in the six readings of the document that print it. One deliberate change of output, for the reason the document's provenance was changed on the same day: the refusal to a call naming a part nobody has names the operation a person can run rather than the file the reading used to sit in.

**Measured on the deletion of the last three tools, 2026-10-30**, the end of it: 333 lines of flags gone — `srs_grounds.py` 116, `srs_arch.py` 146 and `srs_arch_doc.py` 71 — and the engine's two files that existed for them went from 552 lines to 369: the three manners an operation reached a tool in, the finder that resolved a tool's name against one directory, and the four questions `Shipped` answered about a file beside the package. What replaced them is one published function, `reported`, which makes an answer of the triple every checker and every projection returns, and one lookup the gate asks a layer's module for by its own path. The three layers' operations import `srs_cli.grounds`, `srs_cli.arch` and `srs_cli.arch_doc` at the top, as the core's operations import theirs, so a half install is the loader's own report of a module that would not load rather than a refusal three plugins compose (`ADR-0094`). Beside the files: 6 `code` fields and 2 `tests` fields, the carriers and the interface of four elements, sixteen suites — 319 fixtures of the layer's, 158 of the register's and 119 of the document's, retyped onto the operations, and four that globbed a directory the framework no longer keeps a loose file in — one suite deleted whole, because what it compared a call against was the command line the call replaced, five documents, the installer's two tuples and the two evaluations' lists of what a fresh instance may run. Three refusals say something new, each the argument parser's where it had been a tool's own: an unknown flag, a `--cite` with no identifier after it, and a stray flag beside `--html`. Every reading of both layers and of the gate is what the previous version printed, byte for byte, bar what the change itself wrote.

**What is left:** nothing of this question. Two it hands on: what `NFR-SPEC-010` and `CON-SPEC-030` are proved over now that the tooling is one package, which the question above was waiting for the migration to finish before asking; and what the nineteen operation types are made of inside, which `E-140` has carried as notes since the first of them moved.

## Q-190 — What a reading prints that is not a record

```yaml
status: open
about: []
settled_by: []
created: 2026-11-08
```

**Found:** as `FR-VIEW-450` was built.

**What is being asked:** the base form binds a record — `FR-VIEW-450` says "wherever the viewer prints a record" — and a reading prints lines that are not records.
Eleven kinds of them, each from a requirement of its own:
the count of the requirements and the count of the areas (`FR-VIEW-250`), printed above a summary, above the coverage and above a listing in the mode for paths;
the four headings the coverage divides its gaps by (`FR-VIEW-040`);
the header of a comparison and the three group lines under it (`FR-VIEW-050`);
`nothing matches`, on a selection nothing satisfies (`FR-VIEW-220`);
the banner that says how many problems the specification holds and names the operation that reports them;
a hit in the prose, as the path, the line and the text of that line, with the three notices that say what the search left out (`FR-VIEW-270`, `FR-VIEW-280`, `FR-VIEW-290`);
the sentences that say which region of a file a line falls in, or that it falls in none, or that no annotation covers it, and the one that says how many requirements the whole file answers for (`FR-VIEW-300`);
and the vocabulary of the block (`FR-VIEW-360`), whose labels are the one columnar output the viewer has left.

**Why it is recorded rather than built:** the maintainer's directive is that every way of showing a record inherit one form, and these are not records.
Writing them in the form would make one vocabulary of a whole answer rather than of its records, and it is not free: the count becomes eighteen lines where it is two, and a search answering with forty hits becomes four lines for each of them, which is the reading an agent takes most often.
What is cheap is everything else — a heading becomes the name of a field, a group of a comparison becomes a field holding identifiers, the answer about a line of a file becomes a block keyed by that line, and the vocabulary loses its columns.

**Decision needed:** whether a requirement obliges a reading's own answer — what it counted, what the answer is about, and which group a record stands in — to be written in the form a record is written in, and whether the lines a reading prints beside an answer — a hit in the prose, a notice, a banner, a refusal — stay prose.

## Q-200 — The loop is closed by a run that cannot fail on half of it

```yaml
status: open
about: []
settled_by: []
created: 2026-11-09
```

**Found:** closing the loop on `FR-SKILL-1000`.

**What is being asked:** the two-way check has two halves — the requirement's `tests` field names the file, and the file carries `verifies:`.
The first was written and the second was not. `srs-dd/spec check` prices that finding as a warning and exits zero, so it answered `No errors`, which was true: there was no error, there was an unclosed loop.
Step 6 of the everyday procedure names that run; `srs-dd/spec gate` is not strict unless asked and this repository's hook runs it unasked; so the first strict run anywhere in the chain is inside the suite set, where the release tool calls the checker with `--strict`.
A one-line omission surfaced on the twenty-ninth suite of thirty-eight, in a message about a release.

**Why it is recorded rather than built:** every link of that chain is deliberate.
The price `warn` exists so that a project adopting the framework can annotate what it has gradually — a rule added at `warn` fails `--strict` in every project on the upgrade that brings it, which is why the shipped hook template is not strict either.
So what is cheap to change is this repository's own instruction and its own hook, and what is not obvious is whether the shipped procedure should name the strict run for every project: a target closing its first loop would then be red for everything it has not annotated yet.

**Decision needed:** whether the loop-closing step of the shipped procedure runs the strict check for every project or only here, and whether this repository's own hook runs its gate strictly, so that a finding of this kind arrives in seconds under its own message rather than on the twenty-ninth suite under somebody else's.

## Q-210 — Whether the project's settings leave the specification's directory

```yaml
status: open
about: []
settled_by: []
created: 2026-11-10
```

**Found:** settling how the agent stops reading `specs/srs-config.json`.

**What is being asked:** the file holds three kinds of key, and only one of them is read where it stands.
Nine are the engine's own, read by its checker and by the model its readings build — `areas`, the three lists of the lexicon, `code_roots`, `test_roots`, `code_extensions`, `rules` and `repo_url`.
Two are answers to the installer's questions, kept so that an upgrade can fill the agent guides again without asking: `project_name` and `line_width` are read by `tools/srs_init.py` and by nothing else, and the width reaches the agent as a sentence the installer writes into `AGENTS.md`, never as a key the agent reads (`FR-INIT-200`).
And one is the framework's own address, `framework_url`, read by the upgrade.
None of the three is a specification file, yet the file stands among the markdown `NFR-SPEC-020` calls the specification, so every instruction that says to read `specs/` sweeps it in, and that is how the agent came to read settings at all.

**Why it is recorded rather than built:** the path is named 129 times in 41 files of this repository — fifty-nine times across ten suites that write the file into their own labs, twenty-one in the documentation and the changelog, twelve in the installer, eleven in eight files of the specification, this entry among them, eight in the engine, five across four procedures, five across five decisions, four in the standard, and four in the lists the instruction suite reads.
Every project already installed would have to move its own file, and the upgrade moves nothing today: it reads `framework_url` out of it and otherwise leaves it alone.
So the move is a migration, and it is the expensive half of the change, while what the agent reads is settled by the reading `FR-VIEW-480`, `FR-VIEW-490` and `FR-SKILL-1010` give it, which costs nothing to install.

**Decision needed:** whether the project's settings move out of `specs/` and under what name, now that the engine is to own the grounds and the architecture layers as well; and whether the upgrade carries the file across for a project that has one, which is the only way the move reaches anybody who already installed the framework.

## Q-220 — An area cut into files of its own cannot grow past the thousand

```yaml
status: open
about: []
settled_by: []
created: 2026-11-12
```

**Found:** while building FR-SPEC-180.

**What diverged:** nothing in the specification describes what happens to an area a project keeps in several ordinary files of its own choosing — `10-fr-ui-forms.md` and `10-fr-ui-tables.md` beside each other, which the growth rule permits — once that area's numbers reach the next thousand.
FR-SPEC-120 knows two shapes and no third: one file, which becomes a directory holding the range it held, and a directory of ranges, which gains the next one.
`Placing.opened` in `srs-dd/tools/srs_cli/ops/new.py` sees that the type's records stand in more than one ordinary file, returns nothing, and the write is refused, because the name of the next file is computed and which of several files the next range follows is not.
The refusal says exactly that now; before FR-SPEC-180 it said the area held no file at all, which was false for this case.

**Why it is recorded rather than fixed:** the three ways out are three different products.
The operation could refuse as it does and the standard could say so, which makes a cut the growth rule permits a cut the engine will not write into.
It could ask which file to grow, which gives the writing operation its first question and a flag to carry the answer.
It could take the file from the area's own settings, now that an area is an object that may declare them.

**Decision needed:** which of the three, or that the cut stops being permitted.

## Q-230 — Whether a decision's file keeps the title in its name

```yaml
status: settled
about: [IF-SPEC-030, FR-SPEC-260]
settled_by: [ADR-0136]
created: 2026-11-17
```

A decision lands in `specs/adr/ADR-NNNN-<the-title-slugged>.md`, and the operation that writes it builds that name. The number in the heading is the record's name, so the rest of the file name is a convention: nothing reads it, and `srs-dd/spec decisions` and `srs-dd/spec cite` address a decision by its identifier alone.

The question is whether the name should be the identifier and nothing else, now that the log is written and read through operations and the repository is becoming a database with a surface rather than a directory somebody browses.

**What it would cost, measured on 2026-11-17.** No tracked markdown links a decision file: neither `specs/90-traceability.md` nor `arch/90-map.md` carries one, and the published page builds 622 links of the form `<repo_url>/specs/adr/ADR-NNNN-<slug>.md` at render time from the path on disk. So the repository heals itself on the next render, and every address already published dies. A rename therefore needs a decision that declares the old addresses dead, and it belongs at a release boundary rather than in the middle of one.

**What a slug buys.** A directory listing that says what each decision is about without opening it, and a search over file names that finds a decision by a word of its title. Both are readings the operations already give by identifier, which is the argument for dropping it.

**Parked by the maintainer on 2026-11-17** — the slug stays for now, and the question is to be put to them again before the next release is cut. The reminder is the release procedure's, not this entry's: an entry nobody reads at the right moment reminds nobody.

## Q-240 — A cell carrying the character the table is made of ends the table for every later call

```yaml
status: settled
about: [FR-SPEC-220]
settled_by: [ADR-0130]
created: 2026-11-18
```

`srs-dd/spec define Widget --means 'read as a | b'` writes the row with the character escaped, as it should. The next call then answers `00-glossary.md holds no table of terms, and the words of its heading are the project's, not this engine's`: the row is counted by splitting on the raw character, so an escaped one divides a third cell that is not there, the row stops being read as a row, and the table ends above it. Confirmed in a freshly installed lab on 2026-11-18.

The operation that writes a recorded measurement had the same defect and was fixed where it was found, by counting a row at the characters no cell escaped (`FR-SPEC-310`). The operation that writes a row of the suites table does not have it: it filters rather than stopping at the first line that is no row, and a path cannot carry that character.

What has to be settled is whether the glossary's operation is fixed the same way — which leaves two spellings of how a row is counted, in two operations that find their tables by different means — or whether counting a row becomes one thing in the operations' shared base, which is what the rule about two operations needing the same thing would ask for. The second reaches a working operation to change it.

## Q-250 — A write that reads the standard input waits on it before it refuses anything

```yaml
status: settled
about: [FR-SPEC-290, IF-CI-030]
settled_by: [ADR-0133]
created: 2026-12-07
```

`srs-dd/spec rewrite FR-V2-010 "1.2 Scope"` typed without its heredoc reads the standard input before it resolves the identifier, and the standard input of a terminal is a stream nobody will close: the call waits, and a command that is waiting looks like a command that is working.

**Measured on 2026-12-07.** A run of `tools/ci_selftest.sh` whose standard input stayed open stood nineteen hours and forty-five minutes inside `tests/rewrite-prose-smoke.sh`, on exactly that call — the one call of that suite that sent nothing in.
The suite now sends its text, and the whole set of sixty-two checks then passed from a clean state with the standard input deliberately left open, so no other check of this repository depends on what it was handed.
The operations are unchanged.

The refusal is already written: with an empty stream that same call answers `no record FR-V2-010`, so nothing has to be computed that the operation does not compute already, and what it does not do is reach that answer before it reads.
Every write that takes a record on the standard input makes the same call — `new`, `ask`, `decide`, `article`, `rewrite`, `arch --add`.

**Why it is recorded rather than fixed:** the three ways out are three different products.
The operations could resolve what they can of a call before reading the stream, which costs each of them an order its code does not have and leaves a call whose identifier does resolve still waiting.
Both runners could hand every check a closed standard input — `srs-dd/spec checks` through the process it starts, `tools/ci_selftest.sh` through the loop that runs each suite — which turns a check that reads the stream into one that fails rather than one that hangs, and says nothing about a person at a terminal.
Or an operation could refuse a standard input that is a terminal, which is the one answer that reaches the person, and the one that reads the environment rather than the call.

**Decision needed:** which of the three, or that a write waiting on the stream it was promised is correct and the checks alone are held to sending it.
