# Functional requirements — chk

The checker, `srs-dd/tools/srs_cli/read/check.py`: what it validates, what it generates, and how it reports.
Everything here is observable from a single run.

### FR-CHK-010 — Well-formed and unique identifiers

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010, IF-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

If a requirement identifier is repeated or does not match `<TYPE>-<AREA>-<NNN>` with an area declared in the configuration, the checker **shall** report it as an error naming both occurrences.

**Rationale.** Identifiers are the only stable handle on a requirement; a duplicate silently splits its history in two.

### FR-CHK-020 — Exactly one bolded modal verb

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-060]
depends_on: [FR-CHK-090]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

If the statement of a requirement carries no bolded modal verb from the project lexicon, or carries more than one, the checker **shall** report it as an error.

**Rationale.** The verb is where binding force lives, and two verbs in one statement are two requirements — the error message says so, because splitting them is the fix.

### FR-CHK-030 — Links resolve

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

If a link field names a requirement that does not exist, or names the requirement itself, the checker **shall** report it as an error.

**Rationale.** A dangling link is worse than no link: it reads as coverage that was never there.

### FR-CHK-040 — No cycles in the derivation graph

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

If `derives_from` and `refines` links together form a cycle, the checker **shall** report it as an error listing the requirements on the cycle.

**Rationale.** The derivation graph answers "why does this exist"; a cycle means the answer is circular, and it also breaks the tree view.

One graph over both kinds of link, not one per kind.
This said "or" and was built as two separate walks, so `A derives_from B` with `B refines A` — A exists because B does, and B is a special case of A — was circular in exactly the way the sentence above describes and seen by neither walk.
The two fields draw one graph because they answer one question; the message still names which kinds a cycle was drawn in, so a cycle in one of them reads as it always did.

### FR-CHK-050 — A requirement being realized names where

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

The checker **shall** report as an error an `implemented` or `partial` requirement with an empty `code` field.

**Rationale.** The `code` field is half of the only machine-checkable bridge between the specification and the tree, and a requirement claiming to be built while naming nowhere has cut it.

Both statuses the standard defines as being realized, not `implemented` alone.
The lifecycle separates them by how much is built and not by whether anything is: `deferred` is the state for approved and not yet started, so a `partial` with an empty `code` field is either a status nobody updated or a half that was built and never written down.
Reported for the same reason as the other.
FR-CHK-075 and FR-CHK-140 already name both statuses; this one said `implemented` alone, which read as a decision and was an oversight.

The second half of what this once said — that a path named must exist — is FR-CHK-055. Split under INV-SPEC-060 rather than widened in place: a statement carrying two obligations has no answer to what passing it means, and the fixture for either half would have kept the requirement looking verified while the other went missing.
The same reason, and the same remedy, as FR-CHK-070 and FR-CHK-075.

### FR-CHK-055 — A path a requirement names exists

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-17
```

The checker **shall** report as an error a `code` or `tests` entry that names a path absent from the repository.

**Rationale.** A stale path turns the traceability matrix into fiction: the row is there, the file is not, and every reader downstream believes the link.
Both fields, because a test that moved is as invisible as a source file that did.

Carved out of FR-CHK-050, which stated this and the obligation to name something in the same sentence.
The number is new because identifiers are never reused (INV-SPEC-010) and the half that stays with the old number is the one its statement opened with — the reading FR-CHK-070 and FR-CHK-075 already established here.

### FR-CHK-060 — Lifecycle consistency

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

The checker **shall** report as an error a `superseded` requirement without `superseded_by`, and a requirement carrying `superseded_by` under any other status.

**Rationale.** A requirement claiming supersession without naming what superseded it is a dead end for whoever follows the reference; the reverse pairing is a copy-paste slip.

Cancelling with nothing to replace it is a different act with a status of its own (INV-SPEC-050), and this rule does not stand in its way: the second half already covers it, because a `withdrawn` requirement carrying `superseded_by` is one that does have a successor and should say `superseded` instead.

### FR-CHK-070 — Implementation ahead of approval is a warning

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

When a requirement has status `draft` and a non-empty `code` field, the checker **shall** warn that implementation ran ahead of approval, naming the requirement.

**Rationale.** This is the approval queue of a harvested specification: the warning list is exactly what the maintainer has to rule on, which is why it is a warning and not an error.

A queue is read as a list, so every line has to stand on its own — hence the identifier.
A file and a line locate the requirement and name nothing:
the number moves with the next edit above it, cannot be grepped for in a pipeline log, and is stale in a plan by the time the plan is read.

### FR-CHK-075 — A realized requirement resting on a draft is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-12
```

When an `implemented` or `partial` requirement derives from, depends on or refines a `draft`, the checker **shall** report it as a warning naming both.

**Rationale.** Built work standing on something nobody has approved is the other half of the approval queue, and it is the half that costs: the draft may still be reworded or refused, and what was built to it is already in the tree.
A warning rather than an error for the same reason as FR-CHK-070 — a harvested specification is full of these on the first run, and a gate that refuses the commit stops the harvest instead of guiding it.

Both ends are named because both are what the reader acts on: one of them gets approved, or the other gets revisited, and a message that identified the dependant by file and line left the choice half-stated.

`conflicts_with` is not counted here, as it is not in FR-CHK-190: diverging from a draft is a position, not a dependency, and nothing about it is waiting on approval.

### FR-CHK-080 — The annotations present are cross-checked

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-050, IF-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/standard.md]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

The checker **shall** cross-check the `implements:` and `verifies:` annotations found under the configured code and test roots against the specification, treating an annotation that names an unknown requirement in a declared area as an error and every other mismatch as a warning.

**Rationale.** An annotation is a claim made at the code, and a claim that resolves to nothing is worse than no claim: it reads as traceability that was never there.

An annotation naming a cancelled requirement is one of those mismatches, and it is dead in both directions: it is reported, and it claims nothing — so the file it sits in counts as unclaimed for FR-CHK-210 unless something live speaks for it.
This covered `superseded` alone until INV-SPEC-050 gave a requirement a second way to be over, and a `withdrawn` one left the annotation reading as live traceability to a decision to do nothing.

This carried the clause "never reporting a file that carries none" while annotations were optional, and the clause did two jobs — it described this rule and it forbade a different one.
ADR-0014 settles that a file a requirement names is obliged to say so, which the prohibition stood in the way of.
What this requirement covers is unchanged: the annotations that are there, judged against the specification.
What is asked of a file that carries none belongs to FR-CHK-200 and FR-CHK-210, where it can be argued on its own terms and priced by the rules those two carry.
The title kept saying "never required" after ADR-0014 took the clause out, and the standard kept the sentence the title echoed — "unannotated files are never reported" — until a project that read both against the checker asked which was true; the title now says what the statement does.

### FR-CHK-090 — The lexicon, not a language

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/adopt-smoke.sh]
created: 2026-08-07
```

The checker **shall** take the modal verbs, negation words and rationale markers it recognizes from `specs/srs-config.json`, so that a specification written in any natural language validates on the same rules.

**Rationale.** The one feature that cannot be retrofitted: hard-coding English would have made every non-English project translate its specification to use the tooling.

### FR-CHK-100 — A readable failure for a broken configuration

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-090, IF-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

If `specs/srs-config.json` is unreadable, is not a JSON object, holds a key whose value is not a list of non-empty strings, leaves empty a list the checker cannot work without, or names an area no identifier could carry, the checker **shall** exit with status 2 after naming the offending key.

**Rationale.** A configuration mistake would otherwise surface as a regex compilation traceback, which tells the user nothing about what to fix.

Two further readings reach that same traceback, and the condition named neither.
A list the checker cannot work without — the areas, the modal verbs, the rationale markers — is not saved by being a list of non-empty strings when it holds none: the identifier grammar is built from the areas, and an empty one matches nothing.
An area no identifier could carry fails further away still, in the grammar rather than in the configuration the reader would go and fix.
The suite already asserted the second of them, which is the shape worth naming: a test proving what the statement does not say is a statement that has fallen behind its own suite, and nothing reports that either.

### FR-CHK-110 — Code blocks are opaque

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/parse.py]
tests: [tests/checker-rules.sh]
created: 2026-08-07
```

While parsing a fenced code block, the checker **shall** ignore headings, modal verbs and rationale markers inside it.

**Rationale.** The standard itself, and every specification that documents its own format, contains example requirements; without this they would be parsed as real ones.

### FR-CHK-120 — Strict mode

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/spec-check.sh, tests/checker-rules.sh]
created: 2026-08-07
```

Where `--strict` is given, the checker **shall** exit non-zero when warnings were reported even if no error was.

**Rationale.** Warnings that never fail anything accumulate until nobody reads them; a project decides once, in its CI configuration, whether it tolerates them.

### FR-CHK-130 — A baseline tag without a log entry is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/installer-smoke.sh, tests/checker-rules.sh]
created: 2026-08-08
```

If the repository holds a `spec/vX.Y.Z` tag that `92-baselines.md` has no row for, the checker **shall** report it as a warning naming the tag.

**Rationale.** The row is what makes a baseline and the tag is a bookmark on it (INV-SPEC-040), so a tag standing alone claims to freeze something no reader can look up — this project left three such tags behind before the log caught up with them.
A warning rather than an error, so that a baseline halfway written does not block the work; `--strict`, which the gate runs, closes it.
Nothing is reported where the tags are absent: a project that never tags is keeping a perfectly good log.
A checkout where git cannot answer at all is the other case and not this one — FR-CHK-220 says what happens there, and why the two are not the same silence.

A log that is not there is a third case and belongs to this rule.
It has a row for nothing, so the condition above holds for every tag at once — and that was answered with silence, because the rule opened the file first and returned when it could not.
The most complete form of the defect was the one form nobody heard about.

### FR-CHK-140 — A requirement verified by test and carrying none is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-10
```

Where a requirement is `implemented` or `partial`, says it is verified by test, and lists none, the checker **shall** report it as a warning naming the requirement.

**Rationale.** The data has been collected all along and shown only to whoever asked for `--coverage` — a report nobody runs on the way to a commit.
A fact worth reporting is worth reporting where it is read.

Only where the method is `T`, and that is the whole difference between a rule with a bottom and noise.
Of the twenty-nine requirements in this project's own specification that listed no test, ten said `T` — those were violations of SRS-DD-ART-050, and the harness that verifies the checker's rules cleared them.
The other nineteen say `I` or `A` and will never carry a test, by design; reported, they would be nineteen permanent warnings burying the ten that meant something.
A warning rather than an error because a project mid-harvest would otherwise be unable to commit at all.

### FR-CHK-150 — A requirement no link touches is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-10
```

Where a requirement that has not been cancelled neither links to another nor is linked to by one, the checker **shall** report it as a warning naming the requirement.

**Rationale.** A missing link is invisible: the checker proves that what is written resolves, never that something was left out, and an empty `depends_on` is valid on every requirement in the file.
Total isolation is the one case where the omission shows — a requirement connected to nothing is either genuinely standalone or, far more often, one whose links nobody wrote.
It is also what makes a derived work plan degenerate into a flat list with no order, so the cheapest place to notice it is here.

A cancelled requirement is outside this, because it has no link left to forget.
`superseded` escaped the report by accident — its `superseded_by` counts as a link, so the requirement was never isolated — while `withdrawn` names no successor by definition and so tripped a warning that no reader could act on: withdrawing something nothing pointed at turned a `--strict` gate red for having done exactly what was intended.
What was accidental for one is now deliberate for both.

### FR-CHK-160 — What a rule costs is the project's to set

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-120]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view_page.py, srs-dd/standard.md]
tests: [tests/checker-rules.sh]
created: 2026-08-10
```

The checker **shall** let a project lower a rule to a report or silence it altogether — for the whole project in its configuration, or for one requirement in that requirement's own block.

**Rationale.** A gate is only obeyed while its output is worth reading, and a rule that cannot be tuned is a rule that teaches people to ignore the whole run.
Strict mode already moves severity in one direction (FR-CHK-120); this is the other.
Per requirement rather than only per project because the honest case is singular — this one requirement is verified by inspection and will never list a test — and an exemption written in the block is diffed in review and dies with the requirement it excuses, which a list of identifiers in a configuration file does neither.

The two levers meet strict mode without contradicting it: a rule lowered to a report no longer produces a warning, and `--strict` fails on warnings (FR-CHK-120), so lowering is what makes a gate survivable while raising stays the default.
Silence removes the rule from the run entirely and is the heavier of the two admissions.

### FR-CHK-170 — A missing required key is named as missing

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-10
```

Where a requirement omits a key the format requires, the checker **shall** report that key as missing rather than as holding a bad value.

**Rationale.** Omitting `verification` is answered today with "method '' is not one of T/D/I/A", which describes the symptom and hides the cause: the reader looks for a typo in a value that was never written.
The distinction also has to exist in the code before the format can promise anything about optional keys, since obligation is currently an accident of validating values.

### FR-CHK-180 — A retired key is reported with what replaced it

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: [FR-CHK-170]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-10
```

Where a requirement uses a key a later version of the format renamed or withdrew, the checker **shall** report it as an error naming the version that did so and the key that replaced it, where one did.

**Rationale.** Renaming a key should not happen and one day will.
The project that meets it is holding a specification the framework can no longer read, and the difference between an afternoon and a week is whether the tool says "`depends` became `depends_on` in 0.14.0" or "unknown key".
An error rather than a warning because, unlike an unrecognised key, this one is known to be wrong and known to be fixable.
The framework rewrites nothing itself:
the specification belongs to the project, and a mechanical rename is what agents and `sed` are for.

### FR-CHK-190 — A requirement resting on a withdrawn one is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [INV-SPEC-050]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-12
```

When a requirement that has not been cancelled derives from, depends on or refines a `withdrawn` one, the checker **shall** report it as a warning naming both.

**Rationale.** Withdrawing something is the one edit that can quietly break requirements it never touched.
A draft resolves — approve it and everything resting on it is well again, which is why FR-CHK-075 treats that as a queue.
A withdrawal does not resolve: the ground is gone for good, and the requirement standing on it now derives from, or is meaningless without, a decision to do nothing.

Every live status rather than `implemented` and `partial` alone.
What is wrong here is structural, not a matter of how far the work got: a `deferred` requirement whose parent was withdrawn is approved work with nothing under it, and it will be built by somebody who never reads the parent.

A warning, not an error, and the reason is the same one that decided ADR-0013 against refusing a withdrawal outright.
An error would mean the build breaks the moment the status changes and stays broken until every dependant is resolved in the same commit — which forbids staging the work, the answer that decision names for anything with a large tree.
A warning says the same thing and lets the maintainer choose the order; `--strict` still fails on it wherever a project wants that (FR-CHK-120), and the rule carries a name so a project can decide what it costs (FR-CHK-160).

`conflicts_with` is not counted.
A requirement diverging from a withdrawn one has lost nothing it was standing on — the divergence is simply beside the point now, and reporting it would leave every deliberate trade-off in a specification outliving its subject as noise.

### FR-CHK-200 — A file a requirement names says so

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-080, FR-CHK-055]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/standard.md]
tests: [tests/checker-rules.sh]
created: 2026-08-17
```

Where an `implemented` or `partial` requirement names in its `code` or `tests` field a file the checker scans for annotations, the checker **shall** report as a warning a file that does not name that requirement back.

**Rationale.** The forward half of this link has been checked since the beginning and the backward half never was, and the missing half is the one that decays.
A field naming a path is the specification's claim that a requirement is realized there; the annotation is the file's own claim about why it exists, made by whoever is editing it.
Only the second notices when a file is gutted, split or repurposed and stops deserving the entry that still points at it.
Inverting the fields cannot supply it — that yields the requirements which claim the file, never whether the file agrees (ADR-0014).

Four combinations, and each is somebody's: named and annotated is silent;
named and not annotated is this rule; annotated and not named is FR-CHK-080's `annotation-unlisted`; neither is FR-CHK-210. The rule is written to the one row nothing covered.

Scoped to the files the checker reads, because a `code` field names more than source.
When this was written a fifth of this project's requirement-to-file pairs pointed at things no annotation belongs in: the standard it ships, every skill written in markdown, the CI templates, the generated matrix, and one entry that is a directory.
A rule demanding a comment in `srs-dd/standard.md` would be answered by deleting the rule.

Scoped to the two statuses that claim realization for the same reason FR-CHK-075 and FR-CHK-140 are: a `draft` carrying code is a harvested proposal, and a harvest that also has to be annotated before the maintainer has approved anything is a harvest nobody finishes.

A warning rather than an error, and it carries a name so a project can lower or silence it (FR-CHK-160).
The cost is not hypothetical: this project carried no annotation at all when the rule was written, so it fires once per in-scope pair on the day it ships — well over a hundred of them, thirty in a single file.
That is a queue of mechanical work, not a defect — but a project meeting it mid-adoption must be able to decide when to take it, which is what the severity lever is for.
This project lowered the rule in its own configuration while the queue lasted, and the queue is worked off:
the `rules` key is gone from `specs/srs-config.json`, no requirement carries an `exempt` line, and the rule runs at its default severity on everything.

### FR-CHK-210 — A file neither end claims is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-080]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, tools/srs_init.py, srs-dd/standard.md]
tests: [tests/checker-rules.sh, tests/adopt-smoke.sh, tests/installer-smoke.sh]
created: 2026-08-17
```

Where no requirement that has not been cancelled names a file under the configured code or test roots, and that file carries no annotation, the checker **shall** report it as a warning naming the file.

**Rationale.** The matrix lists code files no requirement references and stops there, which makes the fact readable and never actionable; nothing at all is said about test files, so a suite nobody claims is invisible in both directions.
A file neither end claims is either behaviour with no requirement behind it — the thing this framework exists to prevent — or a helper that will never have one.

A cancelled requirement counts for neither end, and this is the case the rule exists for as much as the plainly orphaned file.
Withdrawing a requirement leaves its code where it was; counting the dead `code` field as somebody naming the file would make a withdrawal the quietest way to take code out of sight, which is the opposite of what INV-SPEC-050 was for.

Any annotation at all, rather than one that resolves.
A file carrying `implements:` for a requirement that was cancelled, or never existed, has said something about itself and has already been answered by FR-CHK-080 — with the line and the identifier, which is more than this rule can give.
Reporting it here as well would put two findings on one file, the second of them saying it claims nothing while the first quotes what it claims.

Taken with FR-CHK-200 this amounts to every file under the roots accounting for itself, which is the state worth reaching and the wrong state to demand on the first day.
A project adopting the framework has code in the thousands of files and requirements in the dozens; this rule fires on all of it, and a wall is not a queue.
So an adopted target starts with it silenced in its configuration, and switching it on is what finishing the adoption means (ADR-0014).
A fresh project has nothing to silence and starts strict.

The per-requirement lever does not reach here, and cannot: the finding is about a file, and there is no requirement to write `exempt` in.
A project that keeps fixtures and helpers under its test roots tunes this rule in its configuration or lives with the list — the same position `baseline-without-row` is in, and for the same reason.

### FR-CHK-220 — History that cannot be read is said to be unread

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-130]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-25
```

Where a rule needs the specification's history and that history cannot be read, the checker **shall** report that it could not be read rather than pass the rule.

**Rationale.** One rule reads history rather than files: the baseline tag that no row in the log describes.
It meets a wall in a checkout that is not a repository, in an environment with no git on the path, and in a shallow clone that carries no tags.

Two situations that look identical from inside the rule and are not.
A repository with no tags answers the question — there is nothing to report, and a project that never tags keeps a perfectly good log, which is why silence is right there.
A checkout where git cannot answer at all leaves the question unasked, and silence then reports the same green as a specification that was actually checked.
The two are told apart by how git exits: no tags is a successful run with an empty list, no repository is a failure.

Reported as a note rather than a warning, so a project without git is not failed for a dependency this framework does not require (NFR-SPEC-010).
It is the same rule the grounds layer states for the register's own history, made separately because the two checkers share no code (ADR-0019).

### FR-CHK-230 — The matrix counts the same set the rules do

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [CON-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-08-27
```

The traceability matrix **shall** count a file as referenced only where a requirement that has not been cancelled names it.

**Rationale.** Three readings of one question, and the matrix was the only one answering it differently.
`FR-CHK-210` and `FR-VIEW-040` both say *a requirement that has not been cancelled*, and the viewer's own code says why in a comment: counted in, a withdrawal would quietly move its files out of the gap list, and the two tools would describe one file differently in the same run.
The matrix said "no requirement references them" and meant any requirement, cancelled or not — self-consistent, and the third answer in that run.

Its own number rather than a clause in `CON-SPEC-010`.
That statement obliges the matrix to be generated and never hand-edited; what a section of it counts is a second obligation, and `INV-SPEC-060` is why they do not share a sentence.

Scoped to the one reading.
The *Incoming links* section keeps every link, including those from cancelled requirements, because settling a withdrawal is exactly the case that needs them whole — the same reason the viewer computes its reverse links over every entry.

### FR-CHK-240 — No cycles in the dependency graph

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-09-10
```

If `depends_on` links form a cycle, the checker **shall** report it as an error listing the requirements on the cycle.

**Rationale.** A cycle here says that each requirement in a set is meaningless without the next, and therefore that the set is meaningless without itself.
Nothing in it can be read first, and a reader following the field to find out what a requirement rests on arrives back where they started.

**A second graph, walked separately, and the sibling rule is the argument for it.** That rule merged `derives_from` and `refines` into one walk precisely because they answer one question — why does this exist — and the merge fixed a cycle that two separate walks each saw half of.
The same test keeps this one apart: `depends_on` answers a different question, what is this meaningless without, and a path that alternates between the two fields is not a circle in either sense.
It would be a chain of "A exists because B does" and "B is meaningless without A", which is an ordinary shape and not an error.
So the message names which links the cycle was drawn in, the way the sibling's does, and a mixed path is reported by neither.

**An error, and it carries no rule name, so it cannot be lowered.** That is the cost worth stating plainly: a project that already holds such a cycle cannot take an upgrade until its specification is repaired, because upgrading runs the installer and the installer ends by checking what it installed into.
Measured on 2026-09-10 over the two projects there are: 185 `depends_on` edges here, this requirement's own included, and 150 across the 571 requirements of the first project that installed this framework — no cycle in either.
A tunable warning was the alternative and it buys nothing here, because a specification that is circular about what rests on what is wrong in a way no project would choose to keep.

Before the pass that fills in missing links, not after: that pass exists to add `depends_on` edges, which is exactly the work able to close a circle, and a rule landing afterwards would find the cycle two hundred edits later instead of inside the edit that made it.

### FR-CHK-250 — An area is read from a file or a directory alike

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh, tests/adopt-smoke.sh]
created: 2026-09-20
```

The checker **shall** read requirements from every markdown file under `specs/` at any depth, except the decision log, the archive and the files whose names are reserved, so that an area written as one file and an area written as a directory of files are the same specification.

**Rationale.** The file names are a convention and the identifier does not know its file: the area is the unit, and a file that grew past what a person opens is split into a directory of files without a single identifier moving (ADR-0028).
The checker has walked `specs/` recursively since it was written, and this states it so that the directory form is a right and not an accident of the walk.
The reserved names — the standard, the glossary, the constitution, the three that record rather than state — are reserved at any depth, so that a `README.md` inside an area's directory is for people and the forge and never read as requirements.
What the file is named says nothing to the checker except through `FR-CHK-260`, and a project that cuts a file by subject rather than by the thousand loses nothing but the range in the name.

### FR-CHK-260 — A number outside its file's range is reported

```yaml
status: implemented
verification: T
derives_from: [FR-CHK-250]
depends_on: [FR-CHK-160]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-09-20
```

If a requirement's number lies outside the range its file's name states — `NNNN-NNNN.md` under an area's directory, or `000-999` for the area's single file, which is a file directly under `specs/` or one named as the map names it, two digits and a hyphen first, in a folder under `specs/` — the checker **shall** report it as a warning named `file-range`, naming the file the number belongs in.

**Rationale.** A range in a file name is what lets a reader open the right file by eye, and it is only worth that if it is true; a number filed in the wrong thousand is a name that lies.
The plain file `10-fr-<area>.md` holds the first thousand by the standard's convention, so its first number past `999` is the moment the area becomes a directory — the warning says which file to move the file to and which to open, so that whoever did not come through `srs-new` gets the same instruction the procedure gives.
A folder of any name may group areas for a reader — `specs/MAPS/10-fr-map_iland.md` beside `specs/10-fr-maps.md` — and the area's single file in it is the file it would be directly under `specs/`, so it holds the first thousand there too; while the rule reached only the top level, a file in a folder took `FR-MAP_ILAND-1000` without a word.
The map's names begin with two digits and a hyphen and no range name does, so the name alone tells the two apart.
A warning with a name rather than an error, because a project that cuts its files by subject and names one `1000-1999.md` for its own reasons may say so and turn the rule off (`FR-CHK-160`); a file whose name is neither a range nor one of the map's is bound by nothing here.

### FR-CHK-270 — An end marker that ends nothing is reported

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-040]
depends_on: [FR-CHK-080]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-09-25
```

The checker **shall** report as a warning an `srs-end:` that names a requirement no block above it in the same file names and leaves open, or that shares its line with an annotation.

**Rationale.** An `srs-end:` is where the author said a region ends, and one that names a requirement nothing above it opened ends nothing: a typo in the number, a block moved without its marker, or a marker left behind by a block deleted.
The region it was meant to end runs on to the fallback, and the reader is shown a region the author believes is marked.
A marker on the same line as an annotation is one of these too: whether that line opens a block or ends one would be a guess, so the annotation stands and the marker ends nothing, and the author is told to give it a line of its own.
A warning, as every annotation rule is that the author can fix in the file they are editing.

### FR-CHK-280 — A block no marker ends is reported

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-040]
depends_on: [FR-CHK-080, FR-VIEW-400]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-09-25
```

The checker **shall** report a block of annotations on lines of their own that no `srs-end:` ends, at the cost `report` unless the project sets another.

**Rationale.** Without an end marker the region a block marks is the viewer's fallback, and an agent reads a region as the requirement's whole extent: measured on 2026-09-25 (ADR-0035), the two smaller of three models named only the fallback's lines when a nested block had cut them short, however the viewer's notice was worded, and every model named the right lines once the end was marked.
The cure is the marker, and only the author can place it, so the checker names every block without one.
`report` by default because the harm is in some blocks and the cost in all of them: a function followed by the next annotated function ends where the fallback ends it, and marking every block in every project already installed is a one-off load nobody asked for, while a rule arriving at `warn` would fail `--strict` on the upgrade that brought it.
A project that wants the markers everywhere sets the rule to `warn`, as this repository does.

### FR-CHK-290 — An annotation that marks nothing is reported

```yaml
status: implemented
verification: T
derives_from: [FR-SPEC-040]
depends_on: [FR-CHK-270]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-09-25
```

The checker **shall** report as a warning a block of annotations on lines of their own whose region holds no line but blank lines, annotations and end markers.

**Rationale.** A region with nothing in it claims a place and shows the reader nothing: a marker on the line after its block, a block whose end was put before what it marks, or a block left standing above another that was meant to mark the same thing — the last reads, without a marker, as two blocks a blank line apart.
A comment is content: no reading that holds in every language can tell a comment from code, and a comment can be what a requirement asks for — a licence header, a notice that a file is generated, a paragraph of documentation.
A blank line is not, because a region of blank lines is almost always a mistake; where one is what a requirement is carried out by, the requirement says so with `exempt: [annotation-empty]` and the reason in its rationale, which is what `exempt` is for.
A block no marker ends is asked too: its region is the viewer's fallback, and a fallback that is empty is the same mistake without the marker.

### FR-CHK-300 — An area named like a directory the checker skips is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-10-01
```

The checker **shall** report as an error an area whose name, in lowercase, is a directory it skips under `specs/` — `adr`, `archive`.

**Rationale.** The checker skips `adr/` and `archive/` by name, and an area may be grouped into a folder of its lowercase name (`IF-SPEC-040` and the folder rule). An area named `ADR` grouped that way is skipped whole, and nothing says so: on 2026-09-30 such a lab reported `Requirements: 0. No errors.` The error names the area and the folder it would vanish into.

### FR-CHK-310 — A requirement a decision names exists

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/standard.md]
tests: [tests/checker-rules.sh]
created: 2026-10-23
```

The checker **shall** report an identifier the specification does not carry in the related-requirements field of a decision — that field alone, not the record's prose — naming the decision and the identifier.

**Rationale.** `IF-SPEC-030` made the field readable, and a declared field nobody checks is a convention with a promise on it: 260 of this repository's 475 requirements are named by a decision, and nothing told anyone whether those numbers still resolve.
The direction is the one the link is stored in (`INV-SPEC-020`), so this is the only end at which it can be checked at all.

The cost is `warn`, and the measurement is why it can be. A rule that arrives at `warn` fails `--strict` in every project on the upgrade that brings it, which is the test the rule names themselves state; measured on 2026-10-23 over this repository and the six projects installed from it — 381 records, 352 carrying the field — not one identifier on any of them fails to resolve, so the rule reddens nobody's gate on arrival and whoever it does redden later has a typo to fix in one record.

The field alone, because the prose of a record quotes identifiers as examples: `ADR-0016` and `ADR-0019` each carry one, and a net thrown over the whole record would report both.
A status is not read either. A decision names what it named when it was decided, so a `superseded` or a `withdrawn` requirement still resolves and is not reported — the same reason the first entry of `specs/91-open-issues.md` has stayed open rather than adding a section to the records written before `FR-SPEC-030`.

The head's shape is read through `srs_parse`, where every record shape lives, and not through the viewer's model, which also reads it: the model's part depends on the checker's and a dependency the other way would run against the declared order of parts (`FR-ARCH-590`). That move is `ADR-0064`.

### FR-CHK-320 — A requirement resting on a superseded one is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [INV-SPEC-050]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-05
```

When a requirement that has not been cancelled derives from, depends on or refines a `superseded` one, the checker **shall** report it as a warning naming both and the successor.

**Rationale.** A rule of its own rather than a widening of FR-CHK-190, because a supersession resolves where a withdrawal does not: the successor exists, ADR-0013 expects the dependants to be re-pointed at it, and a live link still naming the old one is that re-pointing left undone.
The report carries the successor, so the fix is mechanical where the withdrawn case needs a decision.

Measured on 2026-11-05, no link of this shape exists in this project or in the one its suites run against — 520 and 240 requirements, 4 and 14 of them cancelled.
That half is clean because the procedure for cancelling walks the links by hand every time, and nothing but the procedure holds it.
This rule is the latch on a door somebody closes carefully.

A warning and not an error for the reason FR-CHK-190 gives, and `conflicts_with` is not counted for the reason it is not counted there.

### FR-CHK-330 — An identifier a statement names is carried by a link field

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-065]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-05
```

When a requirement's statement names another requirement that none of that requirement's link fields carries, the checker **shall** report it as a warning naming both.

**Rationale.** The mechanical half of INV-SPEC-065, as FR-CHK-020 is the mechanical half of INV-SPEC-060.
Whether a reader can understand the statement without the other record is a judgement nothing automates; whether the dependency it leans on is written down where every reading of the specification can see it is not.

A warning under a name rather than an error, for the reason the rule table gives: a rule that can fire on a specification already written arrives with an upgrade, and an error would break every project holding one of these until somebody edited it.
A `--strict` run still fails on it where a project wants that.

The statement and not the rationale.
A rationale names other requirements by design — 361 of this project's 516 live records do — and most of those name what happened rather than what the system does now.
A rule over them would fire where the text is right, and a rule that does that is turned off.

A number the specification does not carry is left alone for a different reason: it is not another requirement, and the one thing the message asks for — put it in a link field — would turn this warning into a dangling-link error.
A mistyped identifier inside a statement is read by no rule, here or anywhere else, and this is not the rule to make it one.

### FR-CHK-340 — A value outside the set the format declares for a key is reported

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-09
```

Where a requirement carries a value outside the set the format declares for its key, the checker **shall** report it as an error naming the requirement, the key and the value.

**Rationale.** The rule has run since the first checker and no requirement obliged it: the two findings — a status that is none of the six, a verification method that is none of the four — stand outside every annotation in the file, whose own file-level annotations are about the Python floor, the checker's speed and git. So the behaviour was undescribed, and the register already had its twin in `FR-GND-390` while the specification had none.
It fires only where the key is there: an absent key belongs to `FR-CHK-170`, which exists so that the reader is not sent looking for a typo in a value nobody wrote.
`FR-SPEC-130` is this rule at the write, and both read the same declaration rather than two lists of the same words.

### FR-CHK-350 — A value without the form the format states for a key is reported

```yaml
status: implemented
verification: T
derives_from: [IF-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-09
```

Where the format states the form of a key's value rather than a set of values, the checker **shall** report as an error a value of that key that does not have that form.

**Rationale.** The date is the only such key today: the standard's table of the block states `YYYY-MM-DD` for `created`, and no rule of the checker ever read it, so `created: not-a-date` passed every check this repository runs.
A refusal only at the write would leave the read disagreeing with it — `FR-SPEC-130` refuses the value the moment somebody writes it with the command, and a record edited by hand would still pass, which is the asymmetry this closes.
It is a rule of its own rather than part of `FR-CHK-340` because a set and a form are two things the format declares differently, and the keys they cover do not overlap.

### FR-CHK-360 — An open question that breaks its own form is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-11-16
```

The checker **shall** read the document a project keeps its open questions in and report a question that lacks a key the format requires, carries a value the format does not define, or names in its links a record the project does not hold.

**Rationale.** The document is one of the three the checker reads no record out of, which was the right answer while it held prose and is the wrong one the moment it holds records: a question could then name a requirement that does not exist, carry a status nothing defines, or lose the date it was found, and nothing would say so. The same three holes are closed for a requirement by the rules the standard already names, and a record kind the checker does not read is a record kind that drifts until somebody reads the whole file.

A question is reported and the run goes on, because a malformed question stops nothing: unlike a requirement, nothing is built against it, and the severity a project prices this rule at is its own, as every rule's is.

### FR-CHK-370 — A requirement a suite asserts with a recorded measurement is reported

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-310]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-12-03
```

The checker **shall** report a requirement the specification verifies by
test that the verification document's table of recorded measurements holds
a row for, naming the requirement and how many rows the table holds for
it.

**Rationale.** This is the table's second reader. `FR-SPEC-310` resolves
the requirement at the write precisely because nothing read the table
afterwards, and that is how three rows of this repository's own document
stood through every gate of two releases: the operation that wrote them
had no rule to break, and no checker opened the file. The rule catches
what the refusal beside it will not — a row an older version of the
operation wrote, and a row somebody wrote by hand, which is every row in
every project installed before the refusal shipped.

The reading is the same field read as the refusal's, in the other place:
the identifier comes off the row, the method off the record the
specification holds. The table is found by the shape of its rows, as the
operation that writes them finds it, so a document in the project's own
language is read as readily as this one.

It arrives at `report`. A rule that arrives at `warn` fails `--strict` in
every project on the upgrade that brings it, this one reddens this
repository's own gate on arrival, and the cure for what it reports is an
operation nobody has built yet. `FR-CHK-160` leaves the price to the
project, which may raise it once its own table is clean.

The count rather than a finding per row, because the rows of one
requirement are illegitimate for one reason and are taken out together.
