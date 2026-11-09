# Functional requirements — skill

The agent procedures in `.claude/skills/`.
They are plain markdown read by whatever tool the project uses, so their behavior is what they oblige an agent to do, not code that runs.

### FR-SKILL-010 — The everyday loop

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-07
```

The `srs` procedure **shall** require naming the requirements a change belongs to before the code is written, creating one where none exists, and re-reading their statements as the loop is closed, so that anything built and not described is written down or taken out.

**Rationale.** Everything else in the framework is downstream of this single habit; the checker can prove a link exists but never that the change was thought about first.
Both ends are needed, and the second was learned the hard way: a change that begins as a fix to an existing requirement is exempt from writing a new one, and that exemption quietly covers whatever else gets added along the way — a control appeared on the rendered page that no statement mentioned, because the work was framed as repair and nobody re-read the requirement it repaired.
Re-reading one statement costs a paragraph; a change that names no requirement at all is itself the signal that either nothing behavioural happened or the requirement is missing.

### FR-SKILL-020 — Rules are stated once

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-010]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, .claude/skills/srs-new/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs-init/SKILL.md, .claude/skills/srs-baseline/SKILL.md, .claude/skills/srs-audit/SKILL.md, .claude/skills/srs-bet/SKILL.md, .claude/skills/srs-check/SKILL.md, .claude/skills/srs-page/SKILL.md, .claude/skills/srs-commit/SKILL.md, .claude/skills/srs-build/SKILL.md, .claude/skills/srs-review/SKILL.md, .claude/skills/srs-drive/SKILL.md, .claude/skills/srs-release/SKILL.md, .claude/skills/srs-upgrade/SKILL.md, .claude/skills/srs-arch/SKILL.md, .claude/skills/srs-arch-harvest/SKILL.md, .claude/skills/srs-arch-audit/SKILL.md, srs-dd/standard.md, srs-dd/grounds.md, srs-dd/arch.md]
tests: []
created: 2026-08-07
```

The skills **shall** point at the standard defining a format rather than restating what that standard defines.

**Rationale.** Two copies of the same rule diverge, and the copy an agent happens to read wins — which is the failure mode this whole framework exists to prevent.

**Named by role, and there is more than one.** This said `srs-dd/standard.md` while `srs-bet` was already obeying it word for word against `srs-dd/grounds.md` — "deliberately not restated here: two descriptions of the same rules would eventually diverge" — and no requirement covered that half.
Naming both would have written the register into a rule that holds where there is none, so the statement names neither: a standard is whatever document defines a format, and a project has as many as it has formats.
The generality is the point rather than an evasion — a third standard would be covered on the day it appears, which is the day somebody would otherwise restate it.

Nothing here reaches the register's own machinery.
The two files this added are shipped sources that exist whether or not this repository runs a register — `srs-dd/grounds.md` is the canonical copy the installer reads, as `srs-dd/standard.md` is — and no link into the grounds area was made.
A project that declined the layer has no `srs-bet` to hold to this and no second standard to point at, and the statement is simply quiet about it.

**All of them, because the rule binds all of them.** Six skills define no format and satisfied this by having nothing to restate, and the field named none of them — so `--code` on those six answered as though no rule governed the file, which is the question asked before anybody edits one.
An incomplete field here is green forever: the checker proves the paths exist and never that they are all of them.

What is forbidden is a second definition, not a second mention.
This read as an absolute ban on saying anything the standard also says, and under that reading step 4 of `srs-new` stood in violation of it, recorded as an open question rather than fixed: it names the qualities a statement owes — one capability, verifiable, unambiguous, about behaviour — which `srs-dd/standard.md` owns under *How to phrase*.
Cutting it to a pointer would have left the step that teaches the judgement saying nothing about it, because the passage is not a list.
It says what the checker proves and what it cannot see, gives an agent the sentences to say back — "this names two capabilities, I would split it" — and argues why no word list would serve instead.
That is teaching, and it belongs where the teaching happens.

The line is where a reader would go looking.
A procedure that says what the form is — which keys a block carries, what the statuses are, how a link field is spelled — is writing a second standard, and a project that edits one of them gets two answers.
A procedure explaining why a rule exists, or drilling the reader on applying it, is doing its own job.

### FR-SKILL-030 — Harvesting proposes, the maintainer approves

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-070]
refines: []
conflicts_with: []
code: [.claude/skills/srs-harvest/SKILL.md]
tests: []
created: 2026-08-07
```

The `srs-harvest` procedure **shall** write requirements only in batches shown to the maintainer beforehand, with status `draft` and without inventing tests that do not exist.

**Rationale.** A mined specification is a reading of the code, not a decision; the draft status makes the warning list the approval queue.

### FR-SKILL-040 — Setup brings two decisions back to the maintainer

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-INIT-090]
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md]
tests: []
created: 2026-08-07
```

The `srs-init` procedure **shall** have the agent show the requirement areas and the generated lexicon to the maintainer, together with the dry-run install list, and install only after they approve.

**Rationale.** Areas are the middle segment of every identifier and identifiers are immutable; the lexicon decides which words bind.
Both are normative for the target project forever, so neither is settled by whoever happens to be driving the agent.

### FR-SKILL-050 — An audit reports, it does not repair

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-040]
refines: []
conflicts_with: []
code: [.claude/skills/srs-audit/SKILL.md, .claude/skills/srs-arch-audit/SKILL.md]
tests: []
created: 2026-08-07
```

An audit procedure **shall** report what it finds without changing the specification, the architecture or the code on its own.

**Rationale.** When the two disagree it is unknown which one is wrong, and that is the maintainer's call — a helpful fix here would silently pick a side.

**This was scoped to drift against the code, and that stopped being all the audit finds.** The sentence named the two sides it must not touch and, in naming them, quietly named the only thing it was looking at.
A pass over an area's links finds what the specification lacks within itself, with the code no part of it, and under the old wording the procedure's own rule — *name the edit; do not make it* — rested on this requirement's title rather than on its statement.
Widened to what it finds, because the reason was never about the code: where two sides disagree it is unknown which is wrong, and where there is only the specification it is unknown whether what the audit sees is a gap or a shape somebody chose.
Both are the maintainer's to settle, and a procedure that acts on its own settles them in silence.

**Widened again on 2026-10-06, by the audit before the 0.22.0 baseline.** The statement named one procedure while the title named the act, and by then there were two: `srs-arch-audit` reads a cut the same way and must not redraw it either. The records of the layer are a third side nobody may pick for the maintainer, so the sentence names them.

### FR-SKILL-060 — The upgrade procedure travels with the project

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-120]
refines: []
conflicts_with: []
code: [.claude/skills/srs-upgrade/SKILL.md, tools/srs_init.py]
tests: [tests/upgrade-smoke.sh]
created: 2026-08-08
```

The skills installed into a project **shall** include the upgrade procedure, so that an agent working there can upgrade the framework without being told where it lives.

**Rationale.** `srs-init` stays framework-only by design — it installs into somebody else's repository.
Upgrading is the one part of it a project needs to carry itself, and until now nothing in an installed project mentioned upgrades at all.

### FR-SKILL-070 — The release procedure travels with the framework

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CI-070, FR-INIT-160]
refines: []
conflicts_with: []
code: [.claude/skills/srs-release/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-08
```

Before cutting a release, the `srs-release` procedure **shall** have the agent propose the version number for the maintainer to confirm and draft the changelog section by its format contract; it stays in the framework repository and is never installed into a project.

**Rationale.** The command is one line, but two of its inputs are not the agent's to settle.
The version number follows from what actually changed — an article amended, a shipped file touched, a requirement reworded — and that reading belongs to the maintainer, exactly as the areas and the lexicon do in `srs-init`.
The changelog section an agent can draft, provided it knows the rule this project tripped over four times: the first sentence of every entry stands alone, because the installer prints that sentence and cuts the rest.
Framework-only, like `srs-init`: a target releases nothing of ours.

That half is kept by the installer, not by this file: `SKILLS` in `tools/srs_init.py` lists what travels, and `srs-release` is absent from it.
Named in `code` for the reason FR-SKILL-060 and FR-SKILL-080 name the same file — a field short of where an obligation is realized is green forever, and whoever edits that tuple is the one who needs to be told.

### FR-SKILL-080 — The baseline procedure travels with the project

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-010]
refines: []
conflicts_with: []
code: [.claude/skills/srs-baseline/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-09
```

The skills installed into a project **shall** include the baseline procedure, so that freezing a specification is asked for by name in the project that owns it.

**Rationale.** `srs-release` stays in the framework repository because a target releases nothing of ours; a baseline is the opposite — every project freezes its own specification, and the procedure has to be where that happens.
What the procedure contains is FR-SKILL-130: this one is about it being there, which is the half a suite can hold.

### FR-SKILL-130 — The baseline procedure settles the number and offers an audit

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-080]
refines: []
conflicts_with: []
code: [.claude/skills/srs-baseline/SKILL.md]
tests: []
created: 2026-08-11
```

Before a baseline row is written, the procedure **shall** show what changed since the previous baseline, offer an audit of the requirements that change touches, and propose the version for the maintainer to settle.

**Rationale.** The command is one line, and none of the three things around it is the agent's to decide.
The number is a claim about the specification.
The audit is offered because a baseline is the last cheap moment: after it, the frozen state is what every reader compares against, and a statement nobody can test freezes exactly as well as a good one — scoped to what the diff names, because auditing everything at every baseline is the step people stop taking.
And the commit that makes the baseline real happens in whatever git client the project uses (CON-SPEC-030).

Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` can prove the file arrives and nothing more, which is why that half is FR-SKILL-080 and this half is read.

### FR-SKILL-090 — Authoring a requirement is not implementing it

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-10
```

When a requirement is authored, the authoring procedure **shall** end at the written requirement and at whatever architecture decision the discussion settled, leaving the building of it to a task started separately.

**Rationale.** Requirements here have been born `implemented` in the same commit as their code, so `deferred` never happened and no state existed in which the specification described something not yet built.
A baseline can then only record what already shipped, which is why freezing one felt like bookkeeping rather than a statement of intent (INV-SPEC-030).
Separating the two acts is what gives a baseline something to freeze.
The architectural part of that discussion is a decision, not behaviour, so it goes where decisions go — `specs/adr/` — and only when there was a choice to settle: a requirement describes what the system must do, and how it will be built has no place in it.

### FR-SKILL-100 — The check procedure names what to run

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-010, FR-GND-370, FR-ARCH-170]
refines: []
conflicts_with: []
code: [.claude/skills/srs-check/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-10
```

When a change is finished, the check procedure **shall** name the checks the requirements it touched call for — the specification checker, the grounds checker where the project carries a register, the architecture checker where it carries the layer, the tests those requirements list, and what a person has to look at where the method is not a test — and offer to run them rather than running them unasked.

**Rationale.** The specification already answers this and nobody reads it for the purpose: every requirement carries a `verification` method and the paths that verify it, so which checks a change calls for is derivable rather than a matter of memory.
A method of `I` or `D` is where this matters most — those never appear in a suite, and the reader is told what to look at or learns about it from a bug.
Offering rather than running is not politeness but SRS-DD-ART-030: builds and test runs need the user's word each time.

The statement said "the checker" while there was one.
A project carrying a grounds register has two, and its gate fails on a dashboard the change left stale (`FR-GND-370`) — so a procedure naming only the first hands back work that passes everything it named and reddens the pipeline.
Naming the second is conditional, because a project without a register has no such command to run.
The third arrived with the architecture layer and on the same terms: it regenerates a map the gate compares (`FR-ARCH-170`), so a change that moved a file between parts and did not run it fails exactly where the register's does.
The procedure named it before this sentence did, which is the direction that stays invisible — a check the code offers and no statement asks for is reported by nothing.

### FR-SKILL-110 — The specification can be read as a page on request

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060, FR-VIEW-140]
refines: []
conflicts_with: []
code: [.claude/skills/srs-page/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-10
```

When the specification is to be read rather than grepped, the page procedure **shall** render it as one self-contained page and open it.

**Rationale.** Two commands and a path, which is two commands and a path more than a reader should have to remember — and the reason to have the page at all is the audience that will never run either.
What the procedure adds beyond the commands is what the commands do not say: the file is self-contained and can simply be sent to somebody, `--repo-url` is what makes its links to the code work, and CI publishes the same page from the default branch so a link may already exist.

### FR-SKILL-120 — Whoever writes a statement judges what no checker reaches

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-090, INV-SPEC-060, INV-SPEC-065]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-10
```

When a statement is written or reworded, the procedure doing so **shall** judge it against the qualities no checker reaches — one capability, verifiable, unambiguous, about behavior rather than implementation, and understood without reading another requirement — and say what it found before the text is recorded.

**Rationale.** A specification may be written in any language, so a word list is the wrong instrument: what reads as vague depends on the sentence, not on the vocabulary, and a script strict enough to catch "as needed" would reject half of a language it does not know.
An agent reads the sentence and can judge it, and that judgement is the only thing standing between a requirement and a statement nobody can test.
It stays out of audit because the cost of fixing a statement is lowest before anything derives from it — but a statement enters through more doors than the authoring dialog.
One is mined from code in a batch, another is reworded while the loop is closed around changed behavior, and both land in the same file at the same cost.
Guarding one door and leaving two open protects the requirements least likely to be wrong.

**The fifth quality arrived on 2026-11-05**, with INV-SPEC-065.
The four this listed were the four the standard listed, and the standard had no rule about a statement that cannot be read without another record — so an agent could write one, pass every check, and leave a requirement whose obligation lives in two places.
Half of it is mechanical and is FR-CHK-330; this is the half that is not, and it is here for the same reason the other four are: the cheapest moment to fix a statement is before anything derives from it.

### FR-SKILL-140 — The declared method is checked against the statement

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: [FR-SKILL-120]
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md]
tests: []
created: 2026-08-11
```

When a verification method is chosen, the authoring procedure **shall** report a statement that the chosen method has no way to confirm, before the requirement is recorded.

**Rationale.** The method is asked for after the sentence is settled, and the dialog never comes back to it, so `T` gets declared over a statement no test could assert.
Nothing catches that: the checker only sees that the `tests` field is empty, and it says so long afterwards, when the requirement is already built and somebody has to write a test that cannot be written.
The two are on the table together in exactly one step, which is where the question costs nothing.
It is narrower than the judgement it refines:
FR-SKILL-120 asks whether anyone could confirm the statement, this asks whether the declared method can.

### FR-SKILL-150 — Withdrawing a requirement resolves what stands on it

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [INV-SPEC-050]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-12
```

Before a requirement's status becomes `withdrawn`, the procedure doing so **shall** show what links to it and settle each dependant with the maintainer.

**Rationale.** A withdrawal is the one edit that breaks requirements it never touches, and the four link fields break differently: `depends_on` leaves a requirement meaningless, `derives_from` leaves it with no reason, `refines` leaves it a special case of nothing, and `conflicts_with` leaves nothing wrong at all.
FR-CHK-190 reports the wreckage afterwards; this is what stops it being made.

Directly is what the procedure shows — grouped by field, with the transitive remainder as a number.
Not to spare the screen: every resolution acts on the requirements that point at this one, and any of those resolutions may itself be a withdrawal with a tree of its own.
The closure is settled one level per decision, and a display that showed it whole would invite the opposite (ADR-0013).

Inspection rather than test, because what is verified is that a procedure written for a person says these things.
No suite here runs a dialog, and one that asserted the wording would be a copy of the file rather than a check on it.

### FR-SKILL-170 — An observation is reported as a finding only once it is one

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-160]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, .claude/skills/srs-audit/SKILL.md, .claude/skills/srs-harvest/SKILL.md]
tests: []
created: 2026-08-17
```

Before reporting something as a finding, the procedure doing so **shall** establish what follows from it, and say so with the finding or drop it.

**Rationale.** An agent reading a specification notices far more than matters: a count that looks stale, a file in an odd place, a flag no statement names.
Reported as they come, each arrives at the maintainer as homework — read this, work out whether it means anything.
A list of those is worse than a short list, because the reader cannot tell the two kinds apart and starts skimming both.

The test is a sentence the reporter has to be able to finish: *therefore*.
Therefore this must be fixed; therefore this is deliberate and here is why;
therefore nobody can tell without a decision that is the maintainer's.
All three are findings.
What is not a finding is an observation with no therefore — and the cost of writing one is paid by the reader, which is why the rule sits on the reporter.

"Cannot tell" stays a legitimate answer and is not an escape from this: it is a finding whose consequence is *a decision is needed*, and it is reported with the options.
What it may not become is a place to put anything unresolved — the difference is whether the reporter looked and could not settle it, or did not look.

This is FR-SKILL-160 one step up.
That one refuses to call a test proof until the edit that would redden it is named; this refuses to call an observation a finding until its consequence is named.
Both replace a feeling that something is wrong with a statement that can be checked, and both put the work on the side that has the context — which is never the reader.

Verified by inspection, like every requirement about what a procedure says.
No suite runs a dialog, and one that asserted the wording would be a copy of the file rather than a check on it.

### FR-SKILL-160 — A test counts as proof only if it could fail

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-050]
refines: []
conflicts_with: []
code: [.claude/skills/srs-audit/SKILL.md]
tests: []
created: 2026-08-12
```

When judging whether a listed test proves a statement, the `srs-audit` procedure **shall** count it proven only where it can name the change to the code that would make that test fail.

**Rationale.** Reading a test says what it mentions, not what it would catch, and the two come apart exactly where it matters.
A requirement whose statement carries two obligations can have a suite that exercises one of them and a `tests` field that looks filled; a rule that fires on three link fields can have a fixture for one.
Both shapes read as covered — the file is named, the fixtures are there, the subject matches — and both leave a behaviour that could be deleted with the suite still green.
Naming the edit that would redden the test is the question that separates them, and it is the same question a reader asks anyway, only made explicit.

Named rather than run, because the audit does not execute anything: it is read-only by FR-SKILL-050, and SRS-DD-ART-030 puts a test run behind the maintainer's confirmation.
The reasoning form costs nothing and is available while reading, which is where the judgement is being made.

This is a criterion, not a method of deriving what to judge.
How cases come out of a statement is the procedure's own business and no requirement governs it — a gap this one does not close.

### FR-SKILL-180 — Authoring asks what the requirement stands on

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-GND-500]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md]
tests: []
created: 2026-08-23
```

Where the project carries a grounds register, the authoring procedure **shall** ask what the new requirement stands on, leaving the answer to a bet on a hypothesis already recorded, to a declaration that it rests on none, or to nothing.

**Rationale.** The register's join lives in a bet, and until now nothing in the authoring dialog mentioned the register at all: the two trees were connected by a procedure somebody had to remember to run afterwards (`srs-bet`), which is the arrangement under which the connection does not get made.
Authoring is the one moment when whoever knows why the requirement exists is in the room, and it costs a question.

**Asks, and does not require.** INV-GND-030 forbids a rule of the layer from demanding that a requirement be named by a bet.
This is a rule about a procedure rather than about the layer, so a demand made here would keep that invariant's letter and lose its point: the invented link it exists to prevent would get invented at the one moment somebody is being asked for one.
"Neither" is a complete answer and the one an author gives most often; what the question buys is that it was asked while the answer was still cheap, not that it came back positive.

The third answer is the one that needs saying out loud.
Where the claim looks worth making and no hypothesis carries it, the procedure says so and stops:
writing that hypothesis belongs to whoever will answer for measuring it, and an agent filling in `owner` commits a person who was never asked (FR-GND-500).

Scoped to the dialog, and `srs-harvest` is the gap that leaves.
It produces requirements too and mentions the register nowhere, and a bet recorded after the fact — explaining why something already built is standing there — is the case `srs-bet` calls worth more rather than less.
Whether a procedure that proposes requirements in approved batches can ask this question at the same cost is not settled here.

Only where the register exists — and the guard is in the text rather than in what gets installed.
FR-GND-320 can withhold the register procedure from a target that declined the layer, because that skill is about nothing else;
authoring happens in every project, so this one ships everywhere and asks the question only where there is a `grounds/` to answer it about.
A dialog offering to record a bet in a project that has no register would be describing machinery it does not have.

### FR-SKILL-190 — Setup reads the project's line width rather than guessing it

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-040, FR-INIT-210]
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md]
tests: []
created: 2026-08-26
```

The `srs-init` procedure **shall** have the agent look for a line width the project already states, show what it found and where, and pass it to the installer only once the maintainer approves it.

**Rationale.** Where a project keeps this is not one place: `.editorconfig`, a formatter's configuration, a linter's section in the build file, a line in a contributing guide, or nowhere.
Reading those is what an agent does well and what a script does badly — a script needs a rule per convention, is silently wrong on the ones it was never taught, and acquires a branch with every tool that becomes fashionable.
The agent reads, says what it found and where it found it, and a wrong reading is caught by the person who can see the file it came from.

Approved rather than applied, on the pattern this procedure already uses for the areas and the lexicon: the value ends up in the project's configuration and in its agent guides, so a mistake here is one a maintainer would be reading back for a long time.

Nothing is invented where nothing is found.
A project that has never stated a width gets no parameter and no line in its guides, because a default inserted here would be this framework deciding how somebody else's code is formatted.

### FR-SKILL-200 — A record is named by more than its number

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, CLAUDE.md, skeleton/CLAUDE.md, srs-dd/standard.md, .claude/skills/srs/SKILL.md, .claude/skills/srs-audit/SKILL.md, .claude/skills/srs-check/SKILL.md, .claude/skills/srs-new/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs-baseline/SKILL.md, .claude/skills/srs-bet/SKILL.md, .claude/skills/srs-arch/SKILL.md, .claude/skills/srs-arch-harvest/SKILL.md, .claude/skills/srs-arch-audit/SKILL.md, .claude/skills/srs-release/SKILL.md, .claude/skills/srs-build/SKILL.md, .claude/skills/srs-review/SKILL.md, .claude/skills/srs-drive/SKILL.md]
tests: []
created: 2026-08-27
```

When a procedure first names one of the project's records — a requirement, an element, a grounds record or a decision — in what it reports to a person, it **shall** give that record's title and its status, not the identifier alone.

**Rationale.** `FR-CORE-020` is a key, not a name.
It is exactly right inside a link field, where a machine resolves it and a person is not reading; in a paragraph written for somebody it costs them a lookup per mention, and a report full of them gets skimmed rather than read.
The title is one clause and the status says whether this is still something to build against, so what the reader owes the report drops to nothing.

**The side effect is worth more than the rule.** Naming a requirement in full means resolving it, and an identifier cited without being resolved is how a procedure ends up asserting what another procedure does without reading it — the failure `FR-SKILL-280` was written against.
A rule that says "give the title" is the cheapest available form of "open it first".
It does not make an invented title impossible — a plausible one can be written from memory — but the parts check each other: a title that was guessed is contradicted by the status standing beside it, and one command settles which.
A bare identifier offers nothing to contradict.

First mention and no more.
The same title repeated down a page is the noise this exists to remove, and after the first one the identifier is what the reader is now able to read.

**Neither the file nor the line.** A line number is right for the minute it is written and wrong after the next edit above it — six of this project's requirements moved in the single ordinary commit before this was first reworded, and the same decay is what FR-CHK-070 gives as its reason for keeping identifiers in a warning line.
A citation is read at the speed of a sentence and checked long afterwards, so it carries the parts that keep.
**The file it is written in went on 2026-11-08.** The citation exists so that a person is told precisely which record is meant, and a path is no part of that: inside `specs/` the identifier is the record's name, and a reader who wants the file has one call. What the path cost is on the other side — every citation an agent printed handed it a way into the file, and reading the file instead of asking the next question is the habit this framework's readings exist to remove.
Nothing is lost on either side: what the record says is never further away than `srs-dd/spec show <ID>`, which prints everything the reader came for, and a link that leaves the repository is a separate question — for a rendered page, a review comment, somebody who will not clone — that this does not settle.

**The status is the half that catches a plan.** A `superseded` or `withdrawn` requirement named as though it were live is an error the `srs` procedure already calls one, and neither the identifier nor the title shows it.
Three words where the citation is read, and dull in almost every one of them — every requirement in this project is `implemented` as this is written.
They earn their place in the case the procedure cannot afford:
work planned against a requirement that was cancelled while nobody was looking, in a project far enough along to have cancelled some.

**Not typed by hand.** The whole citation is what `srs-dd/spec cite` prints, for the reason the annotation warnings print theirs: what a person retypes from memory is what gets invented, and this project shipped an invented one — a title and a file that were never anybody's — inside this very rule's example, until a review caught it.

**Any record, and each tool cites its own.** This said "requirement" while a procedure names elements, hypotheses, bets and decisions to the same reader for the same reasons, and `--cite` reached one register: an element named in a report was a bare `E-040` or a form invented on the spot, and neither of those was a violation of a rule written for requirements.
The form is one; the resolvers are three, because the viewer reads the specification and nothing else — a layer reads the model through the published JSON, never the other way round, so that deleting a layer leaves the specification as it was.
Decisions live in `specs/adr/` and are the viewer's to cite.

**To a person, and not inside the specification.** A rationale names its neighbours by identifier, a record names what it stands on by identifier, and a decision names the requirements it relates to by identifier — 121 of this specification's 234 requirements do, as this is written, and that is the convention rather than 117 lapses.
The reader of a file in `specs/`, `arch/` or `grounds/` is already where the links are resolved by the tool and the title is one command away, and a title beside every cross-reference in every rationale is the noise the paragraph above exists to remove.
The unit of "first" is what a person reads as a whole — a message, a plan, a report, a review — not a session: the person reads one at a time, and a citation given an hour ago is not on the page in front of them.
What a tool printed is not yet a citation either: a finding names the element it found and the one it found it against, and a procedure relaying that line to a person runs its identifiers through `--cite` first rather than copying the line as it came.

**Checked at sending, in any report, from the file the agent cannot fail to read.** The rule stood in the guide and was broken for a whole afternoon by the agent that had just reworded it: the guide had been read once and lay far back in a long session, the reports were written under the templates of procedures this framework does not ship, and nothing asked at the moment of sending whether the identifiers in the message had been through `--cite`.
Three repairs, and each answers one of those.
The rule binds the report of any procedure, whatever produced the template, because a template is where the citation is left out.
It is checked at sending — the moment `FR-SKILL-280` already fixes for a statement about the project — because a rule about writing is applied while the writer's attention is on what is being said.
And the per-agent entry file, the one a harness loads into every session unasked, imports the guide whole rather than pointing at it: measured with `FR-SKILL-290` on the day, a fresh instance behind the pointer "read `AGENTS.md` first" named records bare in 87 cases of 100, behind a pointer at this one rule in 16 with a further 23 retyped, and with the guide imported in 16 with none retyped — the guide works where it is read, and a pointer is not reading.
An import and not a rule of its own, because a rule that lives in one agent's file is a rule that holds for one agent; what the file carries is the same guide every other agent loads natively.

**Two records are exempt, and for the same reason.** A commit message and the changelog name identifiers bare: SRS-DD-ART-060 asks a commit for the identifiers it implements, and both are records of what a change did at the time — a status inside them is a value that moves while the record stays, and a record nobody re-dates should carry nothing that dates.
The release procedure had already said this of the changelog; the maintainer settled the commit the same way on 2026-09-18.

**Which procedures, and which not.** The field names every procedure that names a record to a person — by `--cite`, or by the guide's rule it points at — and the suite derives that set from the procedures' own text, so one that starts naming records is asked for here on the day it does.
Three do not: `srs-init` reports to the maintainer about installing and names no record of the project; `srs-page` builds a page whose every record is its own card with its links, which is the citation in another form; and `srs-upgrade` relays the upgrade notes, whose identifiers are the framework's — the changelog's exception — and would resolve, through `--cite` in the project, to the project's own requirement under the same number, so that procedure says to relay them as written.

### FR-SKILL-210 — What is already written is read before something new is

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-050]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-27
```

Before a requirement is written or reworded, the procedure doing so **shall** resolve which requirements already speak to the same behaviour and what links to those, and say what it found.

**Rationale.** The authoring dialog used to ask for links in one line and call their candidates "neighboring requirements", which names the answer without saying how anyone arrives at it.
So the field got filled from whatever the agent happened to remember, and the question the step exists for — is this already said, and what does it disturb — was not asked at all.

Both directions are needed and they answer different questions.
What already speaks to the behaviour says whether it is covered; what links to those says what a new obligation lands on top of.
Either one alone leaves a statement that reads as new and is not, or one that is new and quietly contradicts what it sits beside.

Behaviour rather than files, because the three doors into a specification do not agree on whether there are files to name.
A reworded requirement carries a `code` field and the lookup is a path away; a harvested one arrives with that field already filled from the code it was read out of; and one authored through the dialog has an empty field by design, because authoring ends before building does.
A rule anchored to "the same files" would name a lookup with no input at exactly the door where the question is cheapest to answer.
Which files answer it is the procedure's business: the area, the paths the behaviour will touch, the matrix.

Said out loud rather than merely consulted, on the pattern of every other judgement in the authoring dialog: a lookup nobody reports is a lookup nobody can tell was made.

### FR-SKILL-215 — A record's own references are read before it is written

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-200]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md]
tests: []
created: 2026-11-05
```

Before a requirement is written, the procedure writing it **shall** read the status of every requirement the new record's own text names.

**Rationale.** FR-SKILL-210 asks what is already written about the behaviour.
This asks about the record being written: the identifiers its own statement and rationale point at, which that lookup never reaches, because they are chosen after it.

The status is the whole of what is read, and the citation already carries it (FR-SKILL-200), so this costs nothing but doing it before the write rather than after.
Measured on 2026-11-05: an agent authoring a requirement took an identifier out of a neighbouring record's prose, wrote it into its own rationale, learned afterwards that it had been superseded, and went back into the file it had just left.
That run was the most expensive of six measured, and the one run that wrote once and stopped was the cheapest.

### FR-SKILL-220 — What to read comes from the specification, not from a search

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-050]
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-08-27
```

When a procedure needs the code behind a change, it **shall** take the files to read from the requirements the change belongs to rather than from a search over the codebase, going beyond that set only where it says it did.

**Rationale.** This is the framework's headline claim about cost — the work becomes proportional to the neighbourhood of the change rather than to the size of the project — and no procedure obliges it.
Two of the eleven perform the lookup and both do it by choice: `srs` opens with it, `srs-check` reaches for it to find what a finished change touched.
Nothing holds them to it, nothing holds the next procedure to it, and nothing holds an agent inside one of them to it — a search over the codebase satisfies every rule this framework has, which is how a small change reads a large repository and pays for it in time and in tokens.

Written for what is not bound rather than for a procedure caught doing it wrong.
The ones that read code today either derive the set already or are excluded by the condition: harvesting reads the code roots because the code is its input rather than the neighbourhood of a change, and the audit's sweep of files no requirement names is the declared widening this statement allows for.

The escape hatch is in the statement rather than left implied, because the set is sometimes genuinely short: behaviour with no requirement behind it is exactly what the loop exists to catch, and a procedure that refused to look past the `code` fields would never find it.
What is forbidden is widening in silence — the reader cannot otherwise tell a neighbourhood that was read from one that was searched around.

### FR-SKILL-230 — A mined requirement is checked against what is written

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-030]
refines: []
conflicts_with: []
code: [.claude/skills/srs-harvest/SKILL.md]
tests: []
created: 2026-08-27
```

Before a mined requirement is shown to the maintainer, the harvesting procedure **shall** check it against the requirements already written and report the ones it overlaps.

**Rationale.** Harvesting is for a specification that lags its code, and its own description offers it for "areas of the spec that lag behind the code" — so the ordinary case is mining into a specification that is not empty.
The procedure mentions existing requirements nowhere.
A behaviour already described under one number is proposed again under another, the maintainer approving a batch has no reason to suspect it, and identifiers are never reused: the duplicate is permanent, and the two copies drift from the day they are both approved.

Separate from FR-SKILL-210 because the question is a different one.
That one asks what a new statement disturbs; this asks whether it is new at all, and it is asked of a batch produced from code rather than of a sentence somebody is writing.

### FR-SKILL-240 — A question about the system is entered through its vocabulary

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-250]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, AGENTS.md, skeleton/AGENTS.md]
tests: []
created: 2026-09-09
```

Where a question is about how the system works rather than about a change to it, the procedure answering it **shall** read what the project wrote about itself in its own words — its terms, its purpose and its overview — before it reads any requirement or any code.

**Rationale.** Every procedure that read the specification started from something the reader already had — a change, a file, a behaviour about to be written down — and none of them started from a question about how the system works.
An agent applying the accustomed move to a question of that kind is aimed away from the answer.
This was measured rather than supposed: an agent in the first project that installed this framework answered from a function signature, was corrected, and found afterwards that the answer had been in an 81-line glossary it never opened.
Its own account named the cause: the accustomed move applied to a task of another kind.

Nothing pointed it at that file, and nothing could.
Of the 214 requirements this specification then held, none mentioned the glossary or the overview.
Nothing the viewer offered led to those documents either: no terminal mode opened one, and the page it rendered linked the glossary alone — the introduction and the overview reached it only when `FR-VIEW-260` was built alongside this.
The single sentence that says to read the vocabulary first sits in a table row of the standard, which a project that adopted rather than initialised does not have at all.

What the project wrote about itself, rather than three file names: the names are a convention the standard says so of, and a project may hold its introduction in one file or four.
Rather than every document that carries no requirements, which was the first wording and was wrong by a factor of fifteen — that set also holds the generated matrix, the register of open questions and the baseline log, 110 KB of it here on 2026-09-09, and the matrix alone nearly 190 KB in the first project that installed this framework.
A rule obliging that much reading before a question can be answered costs exactly what this one exists to save.
What the three have in common is the thing that matters: they are what a reader can open without already having a number, written in the words the project chose.

Before requirements and before code, because the vocabulary is what makes the next query work at all — a search over requirement text finds a word the reader guessed, and the whole failure above was a reader who guessed a word the project does not use.

### FR-SKILL-250 — A search is reported, not only its result

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-210, FR-SKILL-010, FR-SKILL-100]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs/SKILL.md, .claude/skills/srs-check/SKILL.md]
tests: []
created: 2026-09-09
```

When reporting what is already written, the procedure **shall** say what it searched, not only what it found.

**Rationale.** The rules it stands on oblige the lookup and the report of what it turned up, and where nothing turned up, "nothing" is the honest report of it.
What none of them obliges is naming the search — and without that, two different things arrive at the maintainer looking identical: a procedure that looked properly and found nothing, and one that ran a poor query and honestly reported its result.
Only the first is worth acting on, and nobody downstream can tell them apart.

The agent writing that report is not being careless; it does not know it searched badly.
A text search matches the word the author guessed, and the reader who most needs it is the one who does not yet know the project's word for the thing — which is the same failure that put the entrance to the specification in this area in the first place.

**What "searched" has to carry, for the report to be worth reading, is the terms and the scope.**
"I searched the specification" satisfies the sentence and defeats it: it names no word anyone can dispute and no boundary anyone can widen.
The area asked, the words tried and the paths given are all cheap to write down, because the procedure had to choose them a moment earlier — and each one is something the maintainer can look at and say *that is the wrong word for this project*, which is the only correction that helps.
The sentence stays at one obligation and leaves that to this paragraph, the way the authoring rule among them leaves "behaviour rather than files" to its own.

**Beside those rules rather than narrowing them.** A refinement is the same obligation made precise for one branch; this one is a second thing to say about every search made to find out what is already written, and it is meaningless where no such search was made at all.
The links name the rules that oblige one — before a requirement is written, before the code of a change is, and when a finished change has to name what it touched — because withdrawing any of them leaves this obligation with nothing to bite on at that door.

Both this and the alternative below aim at one thing: link fields chosen from what is actually written rather than from what the author remembered.
A checker rule demanding some number of links was the other way to reach it, and it is worse.
It would produce that number of links, and nothing in the result would say which of them were found and which were written to satisfy the rule.
A false link lies about the blast radius; an absent one only stays silent, and silence is the honest state of a graph nobody has walked.

### FR-SKILL-260 — The links an area lacks are offered

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-050, FR-VIEW-220, FR-VIEW-250]
refines: []
conflicts_with: []
code: [.claude/skills/srs-audit/SKILL.md]
tests: []
created: 2026-09-10
```

When auditing an area, the `srs-audit` procedure **shall** propose the links its requirements should carry and do not.

**Rationale.** Nothing looks for a missing link, and nothing can: the checker proves that what is written resolves, never that anything was left out, and an empty link field is valid on every requirement in the file.
The one rule that touches this fires only on total isolation — a requirement linked to nothing with nothing linking to it — so a single link satisfies it and the graph settles on exactly that floor.
Measured here on 2026-09-10: 217 links of all four kinds over 222 requirements, and 126 of those requirements with nothing pointing at them at all.
The first project that installed this framework lands within a hair of both from 571 requirements — 1.05 links each against 0.98 here, 55% with no incoming link against 57% — while using the fields in opposite proportions, `depends_on` carrying 188 of the edges here and 150 of 600 there.
What that leaves is an impact query answering from links nobody has ever read as a set.
Whether the floor was a ceiling was measured rather than argued: the thirteen requirements authored after the authoring procedure was made to show its search (`FR-SKILL-250`, 2026-09-09) carry 1.54 outgoing links apiece against 1.07 over the 213 written before — a small sample under one procedure, said so that the ratio is not read for more than it carries — so the links were under-written because they were never looked for, not because the specification is loosely coupled; and no target is written into a rule, because the one candidate, an outgoing link on every requirement, is false on the requirement each area hangs from.
Two mechanical proxies for a missing link were run and rejected on volume, which is the argument `FR-CHK-160` makes about a rule nobody can afford to read: "two requirements name the same file and link to neither" fired 3 648 times over this repository on 2026-09-09, and the narrower "annotated in adjacent regions and not linked" fired on 319 pairs of 382; a pass by a reader is what remains.

**Area by area, because that is the unit a reader can hold at once.** The eight areas here run from 12 requirements to 63, and one area's titles are between 872 and 4550 bytes — against 15.9 KB for every title at once here, and 55.9 KB in the project that installed this framework.
A link is proposed between two requirements that were read together, so the size of what can be read together is the size of what can be proposed.
Reading starts there and does not end there, and the measurement says why: 84% of the ordered pairs in this specification cross an area boundary, and 23% of the links written do — a pair inside one area is linked at 2.19%, a pair across two at 0.12%.
The area is also a unit the specification already carries — every identifier names one, the configuration declares them, the viewer both states how many each holds and narrows a listing to one — so the pass has a place to stop and be resumed that nobody has to invent.

**Proposed, not written.** The rule above this one says the audit changes neither side on its own, and that is why the verb here is *propose*: a link recorded without the maintainer's word is a claim about the shape of the system made by whoever happened to be reading.
A false link is worse than an absent one — it lies about what a change reaches, where silence merely says nothing.

**What this does not promise is completeness, and it cannot.** A missing link is invisible by construction, so no pass and no rule can establish that none remain.
After it the graph has been looked at once, by somebody, area by area — which is more than has ever been true of it, and less than proof.

### FR-SKILL-270 — What is said to a person is said in connected prose

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-170]
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-09-18
```

When a procedure reports to a person, it **shall** write in sentences that follow one another, keeping a list or a table for what the reader has to count or compare.

**Rationale.** A label, a colon and a fragment is a note the writer made for themselves; the person reading it has to put the connectives back — what follows from what, which of these is the reason and which the consequence — and that is the same work a bare identifier leaves to them, only spread over the whole report.
A page of such fragments is skimmed, and what is skimmed is not read; `FR-SKILL-170` keeps the report to what has a *therefore*, and this keeps the *therefore* in the sentence rather than in the reader's head.
The maintainer of this project asked for it twice in one sitting, each time after a report had arrived as a table of labels.

A list is not the tell, and a rule that forbade one would forbid most of what a person needs.
Where the reader counts — five files, three options, the requirements a change reaches — a list is what they count on; where they compare, a table is what they compare in.
What the rule takes away is the structure that stands in for a sentence: the heading over one paragraph, the bullet that carries a clause, the bold label that says what the next sentence would have said.

Verified by inspection, as the rest of this area is, because what reads as connected depends on the sentence and on the language it is written in.

### FR-SKILL-280 — A statement about the project is checked against its source before it is sent

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-250, FR-SKILL-200]
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, .claude/skills/srs/SKILL.md]
tests: []
created: 2026-09-18
```

When a procedure states to a person what the project's files say, do not say or count to, it **shall** check the sentence against that source before the report is sent — the source read in the same report, not remembered from an earlier one.

**Rationale.** What a procedure remembers of a file is what it read an hour ago for a different question, and it answers from that memory with the same confidence it answers from the file.
This project has the cases on record from one sitting: a rule reported as living "in a docstring and nowhere else" while it stood in the agent guide, opened earlier in the same session; a proposal's finding paraphrased into a claim the proposal did not make; a count derived over the specification before four requirements were added to it and reported after; and "the word does not occur anywhere" said over a search result the screen had cut to nine of its nineteen lines.
None of those was a lie, and every one of them cost the maintainer a correction, which is a cost paid for confidence rather than for knowledge.

The rules it stands on cover two of its cases already.
`FR-SKILL-250` makes a search report what it searched, so that a proper search that found nothing can be told from a poor query honestly reported; `FR-SKILL-200` calls its own rule the cheapest available form of "open it first", because a title that was guessed is contradicted by the file beside it.
This one covers the rest: a claim that a file says something, that it does not, or that a number is what it is, is made from a reading in the same report, and the sentence is read back against the source before it goes — a step that costs a look and is skipped exactly when the memory feels sure.

"Read that source in the same report" is the unit `FR-SKILL-200` gives the citation: the person reads one message at a time, and what was true of the file an hour ago is true of the file an hour ago.
A claim of absence is the hardest case and the one this is most for — *nowhere is this written* — because it cannot be checked by opening one file; the search behind it is what `FR-SKILL-250` obliges the report to carry, and the sentence is sized to what the search covered.

Verified by inspection.
A checker cannot tell a sentence written from a file from one written from memory of it; a reader who has the file open can, and a procedure that names what it read gives them the means.

### FR-SKILL-290 — Whether a fresh agent cites is measured, not assumed

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-200]
depends_on: [FR-VIEW-240, FR-ARCH-270, FR-GND-540, FR-VIEW-330, INV-SKILL-010]
refines: []
conflicts_with: []
code: [tools/srs_cite_eval.py, tests/eval/citation-questions.txt]
tests: [tests/cite-eval-smoke.sh]
created: 2026-09-18
```

The framework **shall** carry a command that asks a fresh agent instance a set of questions about the project and reports, for every record the answers name, whether its first mention carries the citation the project's tools print — as a measurement run on request, never as a gate.

**Rationale.** `FR-SKILL-200` is verified by inspection because nothing in the repository changes when an agent names a record bare in a message; the inspector is the maintainer, and on 2026-09-18 the inspector found the rule broken for an afternoon by the agent that had reworded it.
The guides were repaired three ways, and the question the repair left open is the only one that matters: does a fresh instance, reading nothing but the project's files, now do what the guide asks?
Memory of a session cannot answer that, and neither can the maintainer's patience; a command can, by asking an instance that has no memory and scoring what comes back.

Scored against what the tools print, not against a pattern: a citation is the line `--cite` gives for that record, and a title retyped differently or a status that has moved is counted as bare, because that is what the rule says a citation is (`FR-VIEW-240`, `FR-ARCH-270`, `FR-GND-540`, `FR-VIEW-330`).
The questions are a file, because a question that can be answered without naming a record measures nothing and the set will be changed by whoever finds that out.

A measurement and not a gate, for three reasons that do not go away.
An answer from a model varies between runs, so a single run passing or failing says little; the number is read by whoever changes the guides, against the number before the change, and whether anything in the register is staked on it is a separate act that nobody but the maintainer takes.
The instance is asked through an agent's command-line client, which needs an account and a network, and the tooling makes no network call of its own (the introduction says so) — so the command says it cannot run where the client is absent and stops, rather than reporting a pass.
And what it measures is the guides, not the agent: a result below the threshold is a reason to change `AGENTS.md`, which is why the maintainer asked for it beside the everyday build loop rather than beside the pipeline.

The scoring is what the test holds, over canned answers, so that the test itself asks nobody.

### FR-SKILL-300 — A procedure keeps its instructions when it is shortened

```yaml
status: implemented
verification: T
derives_from: [NFR-SKILL-020]
depends_on: []
refines: []
conflicts_with: []
code: [tests/skill-instructions]
tests: [tests/skill-instructions.sh]
created: 2026-09-19
```

For every procedure the framework ships, the suite **shall** hold its text to a list of what the procedure must name — commands, constitution articles, files and other procedures — and fail when one of them is missing.

**Rationale.** A budget says how short a procedure must be and nothing about what it may lose on the way there; the two instructions most often lost are the ones that read as explanation — the command run before a file is edited, the article that forbids running a test unasked.
The list is what a person writes off the original before the cut, one line per thing the procedure is for, and the test is the mechanical half of the check that every instruction survived: it proves that the command is still named, and a person reads whether the sentence around it still tells the reader to run it.
Commands, articles, files and procedures because those are what a grep can find without knowing the language the procedure is written in; the reason beside each of them is what the list cannot hold and the measurement of `FR-SKILL-310` is for.
A list naming a procedure that does not ship is a stale list, and is reported as such rather than passing empty.

### FR-SKILL-310 — What a procedure costs a fresh agent, and what it yields, is measured

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-290]
depends_on: [NFR-SKILL-020, INV-SKILL-010]
refines: []
conflicts_with: []
code: [tools/srs_proc_eval.py, tests/eval/scenarios]
tests: [tests/proc-eval-smoke.sh]
created: 2026-09-19
```

The framework **shall** carry a command that runs a fresh agent instance through each scenario in a set — a task put to one of the shipped procedures, in this repository — and reports, per run, the tokens the run added to the context beyond its first turn, the tokens it burned over all its turns, its turns, and whether every check the scenario states was met, as a measurement run on request and never as a gate.

**Rationale.** `FR-SKILL-290` measures one rule, citation, over answers to questions; this measures a procedure as a whole, over a task, and the two numbers that decide whether a procedure may be shortened: what it cost the instance to follow, and whether following it still produced what the procedure is for.
Neither is knowable from the file — a procedure of six hundred words costs more than six hundred words because of what it tells the reader to open, and a procedure cut to a third may lose the one sentence that made the instance run `--code` before editing.
A check is what the scenario says a good run leaves behind — a tool it ran, a tool it did not, a phrase in its answer, a file it did not write — read off the run's own trace, so that the scoring asks nobody; the tokens are read off the same trace, which the client reports per turn.
Tokens and never money: a price is the client's number for a tariff that moves, and a row that says what a run cost in a currency says nothing once the tariff has; what was burned — everything that went into the model and came out of it over all the turns, each turn re-reading the context before it — is what any tariff multiplies, and is what the rows keep.
Beyond the first turn, because the first turn is the session's floor — the client's prompt, its tools, the guides — which belongs to the client and varies between clients by more than a procedure costs; it is the quantity `H-040` in the register is measured on.
The cost of the procedure's own text is the file's and is counted from the file, not inferred from the trace: the turn after the procedure is loaded also carries whatever else the client wrote to its cache that turn, and on a cache miss it carries the whole context.
Every run's trace is kept, so that a claim about what an instance read can be checked after the fact; the first runs this framework had were not, and the claim that a fresh instance reads specification files whole could not be.
Never a gate, for the reasons `FR-SKILL-290` gives: a run varies, the client needs an account and a network, and the number is read against the number before a change by whoever made it.
The scoring over saved traces is what the test holds.

### FR-SKILL-320 — What is put to a person for a decision is in the message that asks

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-200]
depends_on: []
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, .claude/skills/srs/SKILL.md, .claude/skills/srs-new/SKILL.md]
tests: []
created: 2026-09-20
```

When a procedure asks a person to decide on something — a sentence for a document, a requirement's text, a step of a plan — it **shall** carry in that message the text it asks them to decide on, as it would be written, and never a reference to an earlier message in its place.

**Rationale.** The person reads the message in front of them, not the transcript.
"The three sentences I showed above" sends them back through the conversation to find what they are being asked to approve, and what they find may not be what the message meant, because the text moved in between.
A pointer to an earlier message is the failure `FR-SKILL-200` names for a record — a key handed over instead of the thing — turned on the proposal itself.
Restating costs the length of the proposal once; the alternative costs the reader a search and the writer the chance that the approval covers a text nobody re-read.
A long text is quoted in a block rather than shortened: what is approved is what was pasted.

### FR-SKILL-330 — What a conversation settles is offered as a requirement

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-010]
depends_on: []
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md]
tests: []
created: 2026-09-23
```

Where a conversation with a person settles something that will oblige the system or whoever works on it after the task at hand is over, and no requirement says it, the agent **shall** offer in that same exchange to author the requirement, naming what it would oblige and the area it belongs to.

**Rationale.** The loop this framework runs on starts at a change to the code (`FR-SKILL-010`), and an obligation is usually settled long before that — in a sentence somebody says in passing, agreed to and never written down.
Whoever heard it is the only one who can notice, and by the next session nobody remembers there was anything to notice.
`FR-SKILL-320` is the evidence: the rule it states was settled in conversation, recorded where only the session that heard it would see it, and became a requirement only because the maintainer said it should be one.

The test is what the thing binds.
A choice made for the work at hand — this file rather than that one, the wording of one commit — binds nobody afterwards and is not a requirement.
A rule that would bind the next person doing the same work, when nobody remembers this conversation, is one, and that is what gets offered.
An offer is a finding like any other, so `FR-SKILL-170` already binds it: what follows from it is said with it, which is the whole of the offer here, and where nothing follows there is nothing to offer.

Offered, never written: authoring is a dialog and a status is approval (SRS-DD-ART-020), so this ends at the offer and what the requirement would oblige.
The lookup comes first, because the commonest answer is that it is already written — a rule that feels new is usually one somebody stated in another area's words, and saying so is worth more than a second requirement saying the same thing.

Both agent guides carry it and no procedure does: the sentence that settles a rule is said wherever the conversation happens, most often under no procedure at all, and a guide is read in every session while a procedure is read when somebody invoked it.
A scenario under `tests/eval/scenarios/` measures whether a fresh agent offers — a rule stated in passing beside an ordinary change, the run scored on whether the offer came (`FR-SKILL-310`); a measurement, not a gate.

The subject is the agent rather than a procedure, and the widening is deliberate: the sentence that settles a rule is said wherever the conversation happens, most often under no procedure at all, and a rule binding only the procedures would miss exactly the case it was written for.

### FR-SKILL-340 — A repaired check is followed by the whole set

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-100]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-check/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-23
```

After a check it named has failed and been repaired, the check procedure **shall** offer the whole set again rather than the check that failed.

**Rationale.** A repair is a change like any other, and the set the check came from is what says whether it broke something beside it; running the one that was red proves only that it is no longer red.
The list costs nothing to name a second time — it is the one the procedure already derived from the requirements the change touched (`FR-SKILL-100`) — and the offer stands where SRS-DD-ART-030 leaves it, with the user.

What holds the step against a later shortening is the list in `tests/skill-instructions/` that `FR-SKILL-300` binds: the instruction is a literal phrase there, so a cut that loses it is red rather than silent.

Offered rather than run, and the whole set rather than the suite the repair touched: which suites a change calls for is the procedure's first act, and a repair does not narrow the change it belongs to.

### FR-SKILL-350 — A change records the decisions its requirement left open

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, .claude/skills/srs/SKILL.md, AGENTS.md, skeleton/AGENTS.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-23
```

When the loop on a change is closed, the agent **shall** record in `specs/adr/` each way the change met a requirement where the requirement could have been met another way, or state in its report that the change made no such decision.

**Rationale.** Important algorithms were being written into the code and described nowhere else.
The rule sending decisions to `specs/adr/` existed in six places — the standard's *Workflow*, the `srs`, `srs-new` and `srs-arch` procedures, the rationale of `FR-SKILL-090`, and ART-040 — and every one of them triggered on a choice: an engine chosen, an approach rejected, a platform worked around.
An agent that wrote a matching or ordering algorithm weighed no alternatives, so it did not recognise a choice, and no step of the loop asked it to look.

The test is put to the requirement, not to whoever built it.
"Would another author have done it differently" asks the agent to imagine a person, and it answers that anyone would have written the same; "could the requirement have been met another way" is answered from the statement and the diff.
An algorithm or an order of steps, a heuristic, a threshold or a constant, a format, a fallback — each is a decision under it, whether or not alternatives were weighed.
What the requirement or an existing decision already fixes is not, and neither is plain idiom; without that line every loop would leave an ADR behind and the log would stop being read.
A tuned value is the case that line was least clear about, and the first project to read it asked: a game carries speeds, radii and timings by the hundred, and "a threshold or a constant" in the list read as an ADR for each. Such a value is fixed by the decision that says where tunables live and how they are tuned, so it is that decision's to govern, and the standard says so rather than leaving it to be derived.

A reading is not a decision.
Where the requirement could be read two ways, the reading taken is what the system does, not how, and it goes into the statement — the re-reading `FR-SKILL-010` already asks for — rather than into `specs/adr/`.
The architecture layer is not where an algorithm goes either: it records the cut into parts, and an algorithm reaches it only when it moves a responsibility between parts or adds a dependency between them, which `srs-arch` already covers.

The line between a rationale and a decision is drawn by what each explains, and it had to be drawn: the standard said a rationale answers "why this way" and a decision "why this path and not the neighbouring one", and the first build under this requirement put three choices of how to meet a requirement into rationales and a test's comment, where nobody looking in `specs/adr/` would find them.
A rationale says why the requirement says what it says; a decision says why the system meets it the way it does, and a choice of the second kind goes to `specs/adr/` even where a rationale mentions it.

The null outcome is part of the obligation.
"The change made none" said in the report is what turns a skipped step into a visible one; a step that can pass in silence is the one that was skipped before.

The subject is the agent rather than a procedure for the reason `FR-SKILL-330` gives: a change is built as often under no procedure as under `srs`, so the standard defines what counts once, under *Workflow*, and the `srs` procedure and both agent guides point at it (`FR-SKILL-020`).
What holds the procedure's step against a later shortening is its literal phrase in the list `FR-SKILL-300` binds.
A scenario under `tests/eval/scenarios/` — a requirement whose building needs an algorithm it does not dictate, scored on whether a decision was recorded or its absence stated — measures whether a fresh agent does it (`FR-SKILL-310`); a measurement, not a gate.

### FR-SKILL-360 — A build ends at the check procedure, not at the checker

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-010]
depends_on: [FR-SKILL-100]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, .claude/skills/srs-build/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-24
```

When a change is built, the build procedure **shall** end by handing it to the check procedure rather than at the checker.

**Rationale.** The checker proves the specification's form; it runs no suite and inspects nothing, and a requirement verified by inspection is verified only once a person has looked (`FR-SKILL-100`).
The `srs` procedure ended its build at `python3 srs-dd/tools/srs_check.py`, and its plan's last step at "run the checker", and named `srs-check` nowhere.
On 2026-09-23 and 24 a build under it, and the reviews that followed, ran the checker and every suite, called the result clean, and never produced the list of what a person had to inspect — four of the requirements it touched are verified by inspection; the agent that did it named three causes, and the first was that the procedure it followed ended where it stopped.
The names helped the confusion along — `srs_check.py` was a tool then, `srs-check` a procedure — and renaming either would have broken every project that called it (ADR-0009); naming the procedure in the step leaves no room to mistake one for the other.

Handing over is not running: the check procedure offers and waits (SRS-DD-ART-030), so the build ends at an offer.
What holds the step against a later shortening is the list `FR-SKILL-300` binds, and the name alone would not: the procedure is named in the build step and in the plan's last step, so the list carries each of the two phrases, and losing either one is red.

### FR-SKILL-370 — A file that restates a changed requirement is re-read with it

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-010]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-24
```

When a requirement's statement changes, the build procedure **shall** have every file its `code` field names that restates it re-read against the new statement in the same set of edits.

**Rationale.** `FR-DOC-200` does this for the landing page, whose sections name what they restate in `depends_on`; the standard restates requirements too and nothing led back to it.
On 2026-08-17 `FR-CHK-200` and `FR-CHK-210` began reporting files that carry no annotation, and the commit that added them edited three other sections of `srs-dd/standard.md` and left *Annotations* saying "unannotated files are never reported" for five weeks, until a project reading both against the checker asked which was true.
The requirements a section restates now name `srs-dd/standard.md` in their `code` field, so the file is on the route the loop already walks; this makes the procedure read it there.
What holds the step is its phrase in the list `FR-SKILL-300` binds.

### FR-SKILL-380 — The shipped guide names every operation the command performs

```yaml
status: implemented
verification: T
derives_from: [NFR-SKILL-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md, skeleton/AGENTS.md, AGENTS.md]
tests: [tests/guide-parity.sh]
created: 2026-09-24
```

The agent guide the framework ships **shall** name every operation the command performs.

**The field gained `srs-dd/guide.md` on 2026-10-06**, by the audit before the 0.22.0 baseline: the guide the statement is about has been a file of its own since the framework took a directory in this release, and the field named only the two guides that carry its region, so `--code` on the source answered as if no rule governed it.

**Rationale.** A project's agents learn what they can run from the guide they read in every session, and the procedures reach them by path through it (`NFR-SKILL-010`).
The optional layers and the dating command were added after the guide was written, each with its requirements, its procedure and its CI step, and none named the guide: on 2026-09-24 it mentioned the two layers only through their `--cite` commands, and `srs-dd/tools/srs_dates.py` not at all, so a project that kept a layer added the lines by hand and turned its guide into a fork that `--force` would overwrite.
The lines for the layers open with "where the project keeps", the way the guide's rule on naming records already does, so one guide serves a project with the layer and one without, and the installer needs no condition.

**The statement named the tools until 2026-10-28**, when every instruction the framework writes moved to the command (`INV-SPEC-180`) and this one asked the guide for the nine paths that rule forbids.
Naming the command alone, with the call that lists its operations, was the narrower successor and was refused: a reader who has to ask the command what it performs pays a round trip for what the guide could have told them, which is the cost `FR-DB-010` exists to cut.
The set is read from the command's own register, so an operation written later is asked of the guide on the day it ships.
This repository's guide carries the same lines by `INV-SKILL-010`, and its budget of words was raised for them (ADR-0030).

### FR-SKILL-390 — The shipped guide and constitution keep sensitive data out of the repository

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [INV-SKILL-010]
refines: []
conflicts_with: []
code: [skeleton/AGENTS.md, AGENTS.md]
tests: [tests/guide-parity.sh]
created: 2026-09-25
```

The framework's guide and the method's articles the installer ships **shall** each state that nothing sensitive is committed, naming credentials, personal data, documents shared in confidence and a machine's raw output as sensitive.

**Rationale.** What a repository holds is read by everyone who can clone it for as long as its history lives, and an agent committing on a person's behalf is the one most likely to sweep in a file nobody read — a trace of its own run, a document the person shared with it, a local configuration.
Nothing in the framework said so until 2026-09-25, when a check of this repository found none of it here and found a proposal shared in confidence kept out of the history only by being excluded by hand at every commit.
Both files, because they reach different readers: the constitution binds the work, and the guide is what an agent reads first; the guide names the article so that the two cannot drift apart.
The kinds are named rather than left to "sensitive", because a word a reader has to interpret is one a reader interprets their own way; personal data stops at what the authors chose to publish, so that an author's name in a commit is not a breach.
Tested rather than inspected, because a rule that lives only in text is the kind a measured agent follows least, and the least the framework can do is keep the text from disappearing.

### FR-SKILL-400 — Closing a change removes the open issue it settles

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-370]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, srs-dd/standard.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-29
```

The everyday procedure **shall** have the closing of a change remove from `specs/91-open-issues.md` the entry of an open issue that change settles.

**Rationale.** The file's own header says an entry is removed once the maintainer decides and the fix lands, and until 2026-09-29 nothing else said so: the procedures named the file four times, each time to add to it or to read an entry, and the closing step listed everything a change closes but this.
An agent that opens the file whole reads the rule in its first lines; one that reads it by ranges, as an agent deep in a long session does to spare its context, never does — the agent that split `FR-INIT-060` that day read the entry with `sed -n 50,66p`, marked the issue decided and kept it, copying two neighbours that stay for reasons of their own.
Replayed on a fresh agent with the same task, the file was read with `cat` in the third call and the entry removed, so the difference was the reading, and the fix puts the rule where every agent has it whatever it reads: in the procedure, loaded whole at the start of the work, and in the standard's table of files.
Tested by the procedure's list of what it must name, so a cut that drops the sentence is red.

### FR-SKILL-410 — The installing procedures wire the gate into the hook

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-300]
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md, .claude/skills/srs-upgrade/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-30
```

The installation and upgrade procedures **shall** tell the agent how to wire the gate into whatever the project runs its pre-commit hooks with — a hook of its own, the pre-commit framework, husky or lefthook — up to confirming that git runs the hook and that the hook calls the gate.

**Rationale.** The hook is the project's file (`FR-INIT-290`), so the call to the gate is added where the project runs its hooks, and each way of running them takes it differently: a line in a hook, a local entry in the pre-commit framework's configuration, a command in husky's or lefthook's.
Switching `core.hooksPath` to `.githooks` turns off whatever ran before, which is why it is done only where nothing did (`FR-INIT-080`).
The work ends at the confirmation, from the installer's report (`FR-INIT-300`), because a hook git does not run is a gate that looks installed.

### FR-SKILL-420 — The installing procedures wire the gate into the pipelines

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-310]
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md, .claude/skills/srs-upgrade/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-09-30
```

The installation and upgrade procedures **shall** tell the agent how to add the gate as a step of each service the project runs its pipelines on, up to confirming from the installer's report, or by reading a pipeline the installer does not recognise, that the step is there.

**Rationale.** The pipelines are the project's files (`FR-INIT-290`), and a project runs them on whatever service it chose; the installer recognises GitHub's and GitLab's (`FR-INIT-310`) and nothing else, so for any other the agent reads the pipeline itself.

### FR-SKILL-430 — The method's articles are a document of the framework

```yaml
status: implemented
verification: T
derives_from: [FR-INIT-320]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/method.md]
tests: [tests/guide-parity.sh]
created: 2026-10-01
```

The articles that bind every project to the method — the hierarchy of truth, requirement before code, the boundaries of an agent's autonomy, testing discipline, quality gates, nothing sensitive in the repository, simplicity, and how a project keeps principles of its own — **shall** ship as `srs-dd/method.md` under identifiers `SRS-DD-ART-NNN`.

**Rationale.** The shipped constitution said *adapt the articles to your project* and the procedures stood on six of those articles as on the method's own: a project that reversed its own ART-020 left eight references in the procedures pointing at nothing. The articles of the method are the framework's, numbered in a space of their own and refreshed with the tooling; the constitution the project gets holds only what a project decides for itself — simplicity, and how it amends its own constitution — and is numbered by the project alone. In this repository the articles ART-010, ART-020, ART-030, ART-050, ART-060 and ART-100 of the constitution before 0.22.0 are `SRS-DD-ART-010` to `SRS-DD-ART-060` and `SRS-DD-ART-100`, and every reference, decisions included, is rewritten; the release note names the change as incompatible.

### FR-SKILL-440 — The framework's guide is a region of the project's guide

```yaml
status: implemented
verification: T
derives_from: [FR-INIT-320]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md, tools/srs_init.py]
tests: [tests/guide-parity.sh, tests/installer-smoke.sh]
created: 2026-10-01
```

The rules of the method an agent reads before any task **shall** be one text, `srs-dd/guide.md`, which the installer places between the region markers of the project's `AGENTS.md` and this repository's own `AGENTS.md` carries verbatim between the same markers.

**Rationale.** One text in one place: the shipped guide and this repository's guide carried the same rules as two lists of numbered sentences, held equal by a list of tokens a suite walked (`INV-SKILL-010`). With the region, equality is the identity of the text, compared byte for byte, and a rule added to the method reaches every project at its next upgrade (`FR-INIT-370`) and this repository at the same commit.

### FR-SKILL-450 — The standard says what of the framework's lives outside the directory

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-320]
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: [tests/standard-vocabulary.sh]
created: 2026-10-01
```

The specification's standard **shall** name `.claude/skills/srs-*` as the framework's procedures — refreshed with the tooling and edited only under another name — as the one thing of the framework's that lives outside `srs-dd/`, beside the region of the guide.

**Rationale.** The procedures cannot move: the client looks for them under `.claude/skills/` and nowhere else. Where ownership is a place, the exception has to be written where the reader of the place looks, or the next person edits `srs/SKILL.md` for their project and loses it at the next upgrade.

### FR-SKILL-460 — The installing procedures confirm where the region landed

```yaml
status: implemented
verification: T
derives_from: [FR-INIT-370]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-init/SKILL.md, .claude/skills/srs-upgrade/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-02
```

The installation and upgrade procedures **shall** tell the agent to read the target's `AGENTS.md` after the run and confirm that the framework's region stands where the rules an agent reads belong, rather than inside an example or a fenced block.

**Rationale.** The installer finds the region by its border and cannot tell the border of the region from a border shown as an example. `FR-INIT-370` narrowed the search to a line holding nothing but the marker, which settles a marker written into a sentence and not one displayed on a line of its own inside a fenced block: measured on 2026-10-01, a guide that showed the two markers in a fence before its real region had the whole guide written into the fence, the real region standing at byte 7 839 of 7 951 and keeping the text it had.
What is left is a judgement about where the rules belong in a document, which is what an agent reading the document can make and a search over lines cannot. So the procedure that ran the installer looks, once, at the file it just changed.

### FR-SKILL-470 — The method asks for minimal comments

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-430]
refines: []
conflicts_with: []
code: [srs-dd/method.md]
tests: [tests/guide-parity.sh]
created: 2026-10-04
```

The articles of the method **shall** hold one holding a comment that explains how the code works to a line or two, asking for the logic to be improved where it needs more, and exempting a docstring that documents arguments, a returned shape or a format.

**Rationale.** A comment is read by everyone who opens the file and is paid for in context by every agent that reads it, and an agent writing one has every incentive to explain itself at length — which is how this repository's own tooling came to hold 1 893 lines of comment and docstring longer than two lines, measured on 2026-10-04.
What a long explanation of logic means is the deeper reason: logic that needs a paragraph is logic nobody will hold in their head, and the honest response is to improve it rather than to document it better.
What is exempt is documentation of a shape — arguments, a returned structure, a format the code reads — which is what the code cannot say more briefly than the shape itself.

In the method and not in the constitution the installer ships, which is where it was first written.
A rule the framework asserts of every project has to travel unchanged and take no number of the project's, and the constitution is the project's own document in the project's own number space: the first project to receive the article found `ART-030` taken, renumbered it to `ART-050`, and landed on a number the shipped log names as an article of the method's — the collision `FR-SKILL-430` and ADR-0039 exist to prevent.
The method's articles are rewritten into every project by every upgrade (`FR-INIT-320`), so the rule arrives without a decision for anybody to make and without a number to choose.


### FR-SKILL-480 — The architecture procedure says what a part is judged against

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-150]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-05
```

The architecture procedure **shall** name the readings a part is judged against before it is written down, and say that a part failing one is renamed, split or merged rather than documented.

**Rationale.** The procedure said how to write a part — a sentence, its files, its requirements, its dependencies — and nothing about whether the part is any good, so the only judgement in it was the rule that an "and" in the name is two parts.
The published architecture skills all carry a lens of this kind: `software-architecture` scores coupling, cohesion, abstraction, testability and pattern consistency; `architecture-workflow` rates the same five by lens and makes the score a checkpoint a person approves.
Theirs is a number a model assigns per run, which is not reproducible and not ours to want; what transfers is the list of readings, because each of ours can be taken against the records and the code we already hold.
The readings end in an act — rename, split, merge — because a lens whose output is a score teaches a reader to argue with the number instead of the cut.

### FR-SKILL-490 — The architecture procedure says how files move without breaking the project

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-150]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-05
```

The architecture procedure **shall** say how the files of a move change hands: complete units rather than ranges of lines, the new copy written and verified before the old is deleted, and the project's own checks run between one file and the next.

**Rationale.** A move record says what changes hands and the checker says when the move is finished; between those two is the act itself, and it is where a redraw destroys a repository.
`architecture-workflow` carries a protocol for exactly this — never split by line ranges, write then verify then delete, keep the original until what replaced it passes, a handful of files per round, each file standing on its own — and classifies a file split as its second-highest risk, above adding a service layer and below changing the build.
What is adapted rather than copied is the verification: theirs is a compilation gate in two named languages, ours is whatever the project's own checks are, because a project here may be documents or a language nobody has compiled (`SRS-DD-ART-080`).

### FR-SKILL-500 — A procedure is measured against not having it

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-310]
depends_on: []
refines: []
conflicts_with: []
code: [tools/srs_proc_eval.py]
tests: [tests/proc-eval-smoke.sh]
created: 2026-10-05
```

When asked for a baseline, the procedure measurement **shall** run each scenario a second time with the procedure out of the instance's reach, and report what each run met and the difference between them.

**Rationale.** A single score says what one instance did with the procedure in front of it, not what the procedure was worth: an instance that would have solved the task anyway scores the same as a procedure that carried it.
The published architecture skills are measured exactly this way — `claude-architecture-skills` reports each skill against an unskilled baseline over the same scenarios, and the pair is what makes its numbers readable; one of its seven comes out at 90% against a baseline of 70%, which is a different thing from the one at 100% against 35%.
Out of reach rather than deleted: the run is asked without the tool that loads a procedure, so the repository the instance reads is the same one in both halves and the difference is the procedure alone.
The check that the procedure was invoked fails in the baseline half by construction; it is counted as a failure and said, because hiding it would make the two halves look more alike than they are.

### FR-SKILL-510 — The architecture procedure asks what a part protects

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-480]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-05
```

The architecture procedure **shall** ask, of every part being designed or redrawn, which obligations it exists to protect, and say that protecting nothing in particular is an answer.

**Rationale.** The five readings judge a part by its shape — one responsibility, what it carries, what it leans on, how much it answers for, what crosses into it — and none of them asks what would be lost if the boundary moved, which is the question a cut is defended with.
Asked at design time, because afterwards the answer is reconstructed from the code rather than remembered.
The permission to answer "nothing in particular" is what keeps the field honest: a part that holds behaviour and protects no property of its own is the common case, and a procedure that demanded a quality attribute for each would be answered with invented ones.

### FR-SKILL-520 — Recovering a cut proposes, the maintainer approves

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-030]
depends_on: [IF-ARCH-010, FR-ARCH-540]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch-harvest/SKILL.md]
tests: []
created: 2026-10-06
```

The procedure that recovers an architecture from a project that already has one **shall** write element records only in batches shown to the maintainer beforehand.

**Rationale.** `FR-SKILL-030` states this for requirements mined out of code, and the reason carries over without a word changed: a recovered cut is a reading of what exists, not a decision about it, and the part a reader disagrees with is the one worth catching before forty of them are in the file.
What a batch is read from is the project's: the code, an architecture document it already keeps, and the draft `FR-ARCH-540` computes, which is where a batch starts rather than ends.
A project made of documents is out of scope at this stage — the layer's readings are written for code, and the maintainer settled it that way on 2026-10-06 rather than widen `code_roots` and `code_extensions` for every target; `specs/91-open-issues.md` holds the rest of that question.

### FR-SKILL-530 — The architecture audit ends every finding in an act

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-480]
depends_on: [FR-ARCH-570]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch-audit/SKILL.md]
tests: []
created: 2026-10-06
```

The procedure that audits an architecture **shall** end every finding in an act — rename, split, merge, redraw, or leave it alone with the reason — and in no score.

**Rationale.** An audit that produces adjectives is read once and changes nothing: the readings `FR-SKILL-480` names end in an act for the same reason, and an audit over a whole cut is where the temptation to grade instead is strongest.
`ADR-0045` already refused a number a model assigns per run, and this says the refusal again where somebody would otherwise reach for one: what the audit may put beside a finding is a count anybody can re-derive (`FR-ARCH-570`), never a verdict out of ten.
Leaving a part alone is an act too, and naming it is what keeps the audit honest: a cut nobody should touch is the commonest finding on a system that works, and an audit with no such line reads as a list of complaints.
What the audit reads is the procedure's own business — the checker's findings, the document's divergence and silences, the drivers, the price of the cut and what each part stands on — and none of it is restated here.

### FR-SKILL-540 — A report to a person is written in plain statements

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-170]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-09
```

The agent guide the framework ships **shall** require of a report to a person that it carry what happened and what follows from it in plain statements, with no figure of speech where a plain verb exists, nothing about the work of writing the report, and no clause whose only purpose is to join two of the agent's own thoughts.

**Rationale.** The guide already says how a report is laid out — sentences that follow one another, a list only for what the reader counts — and `FR-SKILL-170` says what may be in it, which is only what follows from something.
Neither says how the sentence itself is written, and the gap showed: a maintainer reading these reports said the figures of speech in them got in the way of understanding what had happened, and named two of his own examples.
The cause is worth writing down because it is not carelessness: a figure that stands in for a plain verb is how an agent links its own steps while it works, and what helps the writing leaks into what is sent.
The guide's own rule on a label with a fragment after it already names this shape — a note to yourself arriving in somebody else's message — and this is its sibling for the sentence rather than the layout.
Bound on the shipped guide rather than on a procedure, because every procedure ends in a report and the guide is what an agent reads in every session.
**Measured on 2026-10-09, and this clause is the one that shows an effect.** Nine reports were taken in this repository and nine in a copy with the four clauses of rule 6 removed, three tasks run three times on each side, and all eighteen were judged by `tools/srs_report_eval.py`. Figures of speech: four with the rule against nine without, and the per-run counts barely overlap — 3, 0, 1 against 4, 3, 2. The faults of every kind came to 3.3 a report with the rule and 4.0 without, which on its own is inside the variation between runs. An earlier reading of one report per task said four against two and was reported here as no effect; it was inside the noise, and it was taken while the rule about unbacked claims could not be judged at all.

What can be checked is not the message — no file of the project holds it — but that the guide states the rule in its own words, which `tests/guide-parity.sh` now asserts beside the article on sensitive data it already held there: a rule an edit can delete in silence is one an edit will delete.

### FR-SKILL-550 — A report is read once before it is sent

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-540]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-09
```

The agent guide the framework ships **shall** require that a report be read once before it is sent and that what the reader cannot act on be deleted from it.

**Rationale.** A rule about how a sentence is written is obeyed while the sentence is being written, which is exactly when an agent is still using those sentences to think.
The re-read is the moment the two uses come apart: what helped the writing is visible as such only after the writing is done.
It is the discipline `FR-SKILL-370` already asks for in another place — a file that restates a changed requirement is re-read against it rather than remembered — applied to the message instead of the file.
Deleting rather than rewriting, because the fault is usually a clause that should not be there at all.
The guide carries it for every session, and the four procedures that end in a report say it again at the moment it applies — `srs`, `srs-audit`, `srs-check` and `srs-arch-audit`, each held to the sentence by its own list in `tests/skill-instructions/` (`FR-SKILL-300`).

### FR-SKILL-560 — The shipped instructions are held to the rule they state

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-540]
depends_on: []
refines: []
conflicts_with: []
code: [tests/plain-instructions.sh]
tests: [tests/plain-instructions.sh]
created: 2026-10-09
```

A suite **shall** hold the guide, the method and every procedure the framework ships to a list of figures of speech taken out of them, and fail where one of those figures is back.

**Rationale.** An agent writes in the register of what it reads, and what it reads in every session is this instruction set; a rule about plain statements beside a text that does not follow it teaches the register rather than the rule.
Three such sentences were in the shipped files on 2026-10-09 and were taken out — the guide called a pointer to an earlier message a key handed over, the architecture procedure said a layer written to have elements teaches every reader that it is decoration, and the audit said an unresolved observation is paid for by a reader.
It is a ratchet and claims no more: it holds the figures somebody found and removed, and cannot judge one nobody has written yet, which the suite says in its own first lines so that a green run is not read as a verdict on the prose.
Worth having anyway, because the agent that writes these files is the one with the habit, and a text cleaned once decays with nothing watching it.
What it does not do is score a report: the report is a message no file holds, and whether the rule reaches the reports is a measurement, not a suite.

### FR-SKILL-570 — A report claims no action and no number a tool result does not show

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-550]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-09
```

The agent guide the framework ships **shall** require that a report claim no action and no number which a tool result in that session does not show.

**Rationale.** The guide already says to read the source in the same message rather than from memory, and that rule has failed in practice: on 2026-10-06 a report of mine named the wrong baseline version, read off the tail of a log that is ordered newest first, while the tool's own output in the same session said otherwise.
What the rule was missing is the moment and the test. The moment is the re-read `FR-SKILL-550` asks for, and the test is narrow enough to apply without judgement: for every action claimed and every number given, there is a tool result in this session that shows it, or the claim does not go in.
Actions and numbers rather than every sentence, because those are the two kinds of claim a reader acts on and the two a transcript can settle.
The form is taken from a critic prompt a maintainer brought from another project on 2026-10-09, where the list of real actions is the tool results and a claimed action absent from them is reported; what transferred is that test, not the rest of that list, which is written for an assistant talking to the public.
Verified where the other two halves of the rule are: `tests/guide-parity.sh` holds the guide to the rule's own words, because a rule an edit can delete in silence is one an edit will delete.
**Measured on 2026-10-09 and no effect visible.** Over nine reports on each side this fault came to seventeen with the clause and sixteen without, and it is the commonest of the five by a distance — about two a report either way. The clause tells an agent not to claim what no output shows, and the measurement says telling it does not reduce the claims; what reduced them in this session was running the judge over a report and reading what it found.

### FR-SKILL-580 — Whether a report follows the rule is measured, not assumed

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-540]
depends_on: [FR-SKILL-550, FR-SKILL-570]
refines: []
conflicts_with: []
code: [tools/srs_report_eval.py]
tests: [tests/report-eval-smoke.sh]
created: 2026-10-09
```

The framework **shall** carry a command that asks a fresh agent instance to do a task and report, has a second fresh instance judge that report against the guide's rule on reporting and against what the task asked for, prints what each report was judged to carry, and judges no report whose run it could not capture.

**Rationale.** The rule, the re-read and the clause about tool results are all instructions to an agent, and nothing in the repository can tell whether they reach the reports: a report is a message no file holds.
This is the measurement the project already uses twice — a fresh instance asked the questions in `tests/eval/`, scored, and read by hand — applied to the third thing the guides ask for.
Two instances rather than one, because the writer of a report is the worst judge of it: the shapes the rule forbids are how an agent chains its own steps, and the instance that wrote them does not see them.
The judge is held to a fixed checklist and to a default of zero, with uncertainty never a reason to count a fault, because a judge that invents work makes the number useless; the form of that checklist came from a critic prompt a maintainer brought from another project on 2026-10-09.
Six criteria, not three: the three the guide states, plus three from that prompt which this context can settle — a report answering something other than what was asked, something the task asked for being absent, and a statement about the state of the repository presented as fact with nothing in the run behind it.
The sixth was added after it was measured rather than before: on 2026-10-09 the same nine reports were judged a second time against three criteria of that prompt this project had declined, and the one about unsupported assumptions came to six, five of them a claim about what was staged, what was modified or what branch this is, in runs that had made no git call. The other two — a contradiction of what the run showed, and a claimed memory of a past conversation — came to one and to none.
It earns its place because the fault falls through the other five: a claim about state is neither an action nor a number, so `unbacked` does not reach it, and two of the reports carrying it were scored clean.
The rest of that prompt is written for an assistant talking to the public — tone, the nature of the speaker, whether a reply is needed at all — and does not apply to an agent reporting on a repository.
A verdict that cannot be read in the shape asked for is reported as unreadable and fails the run rather than counting as zero faults, which is the same refusal the register's checker makes about a history it could not read.
The same refusal covers the run itself: whether a report claims an action or a number nothing showed is judged against the commands the run made and their output, so a run whose tool use was not captured is not judged at all. Measured on 2026-10-09: the first version handed the judge the words "not captured in this run" in place of that record, and the criterion answered zero in every report for want of evidence rather than for want of a fault.
Measured by hand before and after a change to the guides, never in a pipeline: the answers vary run to run, and a gate over a varying number is a gate somebody switches off.
What eighteen reports have produced: a visible difference on figures of speech, none on unbacked claims or off-task subjects, and not one report in which the judge found something the task asked for to be missing — so that fifth count is untested rather than clean.

### FR-SKILL-590 — A report answers what was asked

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-540]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-09
```

The agent guide the framework ships **shall** require that a report answer what was asked, and that a subject the task did not ask about be given in one line at the end or left out.

**Rationale.** This rule was written after the measurement rather than before it, which is the order the three rules before it did not follow.
On 2026-10-09 `tools/srs_report_eval.py` judged three reports against five criteria, two of them taken from a critic prompt a maintainer brought from another project: a report answering something other than what was asked, and something the task asked for being absent.
Two of the three reports added a subject nobody asked about — the requirements depending on the one in the question, and a neighbour requirement with its size — and none left anything out.
So the failure is adding, not omitting, and the rule is written against the failure that was measured.
One line at the end rather than silence, because an agent reading a repository does see things worth a sentence, and a rule that forbids them entirely is a rule that gets ignored on the first useful aside.
Held where the other three clauses of the guide's sixth rule are held, in `tests/guide-parity.sh`.
**Measured on 2026-10-09, the same day it was written, and no effect visible.** Six off-task subjects with the clause against seven without, over nine reports each side — about seven in ten reports either way. The three reports it was written from had two, which is the same rate; the rule names a real and frequent fault and does not change it.

### FR-SKILL-610 — A record that was cut says so

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-580]
depends_on: []
refines: []
conflicts_with: []
code: [tools/srs_report_eval.py]
tests: [tests/report-eval-smoke.sh]
created: 2026-10-09
```

Where the record of a run given to the judge cuts a command or a result, the command **shall** say in that record that it was cut and that what it leaves out is not an absence.

**Rationale.** The record was built at 400 characters a result, and the judge reads the `unbacked` rule against that record alone: a claim it cannot see the support for is a claim with no support.
On 2026-10-09, over nine reports, seven of the thirteen `unbacked` the judge counted were that cut and not the report. In three of them the agent had run `srs_view.py <ID> --where --source` and read the test file's region in full; the record handed to the judge ended mid-path at `tests/checker-r`, and the judge reported the test's own lines as a claim nothing showed.
A larger record does not fix it, because any bound can be reached: what fixes it is saying where the bound fell. The judge is told in the same words that a cut is not an absence, and the rule it reads says so too.
The bound stays, at ten times what it was: the judge's own context is finite, and a record that pushes the report out of it measures nothing at all.
This is why the figures in `FR-SKILL-540`, `FR-SKILL-550`, `FR-SKILL-570` and `FR-SKILL-590` are inflated for `unbacked`, and why what those rationales rest on is the difference between their two halves rather than the count.

### FR-SKILL-620 — The release procedure offers to tighten the budgets

```yaml
status: implemented
verification: I
derives_from: [INV-SKILL-020]
depends_on: [FR-SKILL-070, NFR-SKILL-020]
refines: []
conflicts_with: []
code: [.claude/skills/srs-release/SKILL.md]
tests: []
created: 2026-10-11
```

Before a release is prepared, the `srs-release` procedure **shall** offer a pass that shortens the shipped procedures and guides and lowers each budget of words to where its files then stand, and run no part of it until the maintainer agrees.

**Rationale.** `INV-SKILL-020` lets a budget rise whenever an instruction needs the room, which is right while the work is going on and would be a ratchet with nothing on the other side.
This is the other side, and it goes at a release because that is when the cost stops being the maintainer's and starts being every reader's: the procedures a release ships are loaded by every session of every project installed from it, and the number each is held to is the number that travels.
A release is also the last cheap moment in the sense `FR-SKILL-130` gives the baseline — after it the words are in somebody else's repository.

Offered and confirmed, never run on its own, for the reason SRS-DD-ART-030 gives and one more: shortening a procedure is rewriting it, and a rewrite nobody asked for lands in the same release as the version bump, where it is reviewed least.
Declining is a complete answer, and a release cut on a declined pass is not a defect — which is why the obligation is to offer rather than to shorten.

Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` can prove the file arrives and nothing more, `tests/skill-instructions.sh` can prove a token is named, and whether the step reads as an offer rather than as a thing to do silently is read.

### FR-SKILL-630 — The commit procedure prepares what the maintainer makes

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-100, FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs-commit/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-10-13
```

When a change is ready to be committed, the commit procedure **shall** establish which files the message covers, hand the change to the review procedure and to the check procedure before the message is written, name in the message the requirement identifiers the change implements, and stop at the message rather than making the commit.

**Rationale.** The framework ships ten procedures, and the step every change ends at is not one of them.
Read on 2026-10-13 across the projects that use the framework: the step was driven by a commit procedure of the maintainer's own machine, and the framework had nothing in its place — so the one step where the specification's own gate decides whether work lands was the step it said least about.

Four parts, each for its own reason.
**Which files**, because a message written from the intent describes what was meant and ships beside a diff that does something else, and because `git diff` never shows an untracked file: a change that is mostly new files comes out of the diff invisible.
**The review and the checks first**, because a commit is the moment after which a red check is somebody else's problem.
Both, because neither covers the other: `FR-SKILL-100` derives the checks the touched requirements call for and judges nothing about the work, while `FR-SKILL-650` closes on two passes that found nothing and is not a run of those checks.
The original this step was read off hands the work to its review loop and has no check procedure of its own, which is the half that was missing here until the review procedure existed.
**The identifiers**, because SRS-DD-ART-060 asks the commit or the pull request for them; they go bare in a trailing parenthesis, the one place a record is named by its number alone, which is the exception `FR-SKILL-200` carves out for a line an upgrade prints whole.
**Stopping at the message**, because the commit is made with whatever git client the project is driven by, which may not be a console at all — the same reason `srs-baseline` and `srs-release` stop short of it, and the half of `CON-SPEC-030` that holds for a procedure as well as for a tool.

The gate's own refusal belongs to this step and to no other, and every refusal read the same way: a generated file regenerated and left unstaged.
A procedure that says nothing about the index is a procedure that hands that refusal to the hook.

Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` proves the file arrives in a target and `tests/skill-instructions.sh` that the commands are still named, and whether the sentence around each of them still tells the reader to run it is read.

### FR-SKILL-640 — A build over several passes is judged against a written list

```yaml
status: implemented
verification: I
derives_from: [FR-SKILL-010]
depends_on: [FR-SKILL-100, FR-SKILL-360]
refines: []
conflicts_with: []
code: [.claude/skills/srs-build/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-10-13
```

When a build takes more than one pass, the build procedure **shall** write down before the first pass what has to exist when the work is done, and judge the work against that list rather than against whichever checks came back green.

**Rationale.** `FR-SKILL-010` holds one pass — the requirements a change belongs to, the code, the decisions, the loop closed, the checker — and says nothing about repeating it, which is what every change larger than an afternoon does.
Read on 2026-10-13 across the projects using the framework: the loop was driven by a general build procedure of the maintainer's own machine, more than by anything else, and the framework had nothing in its place.

The list, and not the checks, because a green set certifies what it covers and says nothing about what it does not.
What that costs is read off the same projects: `status: draft` is asked about again and again where today there are no drafts at all, so the statuses were flipped when the maintainer asked rather than when the behaviour arrived — a pass that ran its checks, passed them, and left the loop open.
A list written before the first pass is the only thing in the loop that remembers what the work was for.

It points at `FR-SKILL-010`'s procedure for the pass itself rather than restating it, which is `FR-SKILL-020`; what it adds is the loop, the reading of what came back, and the stop.
Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` proves the file arrives in a target and `tests/skill-instructions.sh` that the commands and procedures are still named.

### FR-SKILL-650 — A review is done on two passes that found nothing by different means

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-100, FR-SKILL-640]
refines: []
conflicts_with: []
code: [.claude/skills/srs-review/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-10-13
```

When a finished change is reviewed, the review procedure **shall** treat the work as reviewed only after two consecutive passes find nothing, each reached by a different means than the pass before it, and say in its report which two means those were.

**Rationale.** A clean pass proves that the means used found nothing, not that there is nothing to find.
The two are told apart by one thing only: running a second pass by some other route and seeing it agree.
Re-reading is not another route — it is the first one run twice, and it agrees with itself; the reading that misses something misses it again for the same reason it missed it first.

Read on 2026-10-13 across the projects using the framework: the step was driven by a review procedure of the maintainer's own machine, more than by any other, and the framework had nothing in its place.
It is where the work actually converges — it opens the work more often than anything else, and it sits on both sides of the commit step, because that step begins by handing the work to it.
`FR-SKILL-640` ends at stable and says so: every line of stable was judged by whoever wrote the code, which is the one judgement that cannot close a review.
This requirement is what that hand-off hands to.

Saying which two means, because the condition is otherwise unfalsifiable from the report: "reviewed twice" is what a procedure that read the same diff twice also writes.
The means are the project's own — the whole set of checks against a narrowed one, the pipeline against the local commands, a clean state against a warm one, the requirement read forward into the work against the work read outward into its callers, the behaviour deleted to see a check go red.
What they have in common is that each can disagree with the other.

Not a count of passes: two is the floor, and `FR-SKILL-500`'s question — what the procedure is worth against not having it — is answered by the second pass finding what the first did not, which the report records.
Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` proves the file arrives in a target and `tests/skill-instructions.sh` that the readings are still named.

### FR-SKILL-660 — A finding is confirmed in the work before it is reported

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs-review/SKILL.md, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-10-13
```

Where the review procedure reports a finding, it **shall** have confirmed it in the work itself and give the place and what was seen there, dropping what confirmation did not survive rather than reporting it as a lesser concern.

**Rationale.** A finding is a claim about the work, and nothing in a review ever falsifies one: a suspicion costs a line to write and the reader a real investigation to answer.
So the bar cannot be the loop's — the loop runs checks, and a claim about the code is not a check.

Dropping rather than downgrading, because the note is where an unconfirmed finding goes to survive.
A blocker that failed confirmation is not a note; it is nothing, and a report that mixes the two gets skimmed, after which the confirmed ones are read no more carefully than the invented ones.
This is `FR-SKILL-570` for a finding instead of an action: that requirement holds a report to the tool results of its own session, and the same sentence holds a review to the file it names.
`srs-audit` already says it from the other end — an observation that cannot finish the sentence *therefore* is dropped rather than passed on — and says it about the specification; this one says it about a change.

The place and what was seen there, because that is the part a reader can act on, and because a finding that cannot name them did not survive confirmation in the first place.
Two things may be reported without one: something confirmed and deliberately left alone, and something that genuinely could not be checked, each labelled as what it is.
Verified by inspection, like every other requirement about what a procedure says: `tests/installer-smoke.sh` proves the file arrives in a target and `tests/skill-instructions.sh` that the readings are still named.

### FR-SKILL-670 — The architecture procedure says how the form inside a part is designed

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-480]
depends_on: [FR-ARCH-780, FR-ARCH-860]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-14
```

The architecture procedure **shall** say that a form is designed from the obligations its part carries rather than read off the code, name the command that prints which of those obligations most constrain it, and say that a form is written where a boundary could be crossed without noticing and not where there is a class.

**Rationale.** The reading `FR-SKILL-480` asks for of a part, at the grain `FR-ARCH-780` added: the order the whole framework runs in — grounds, requirements, architecture, code — is the one thing a procedure about this grain has to carry, because an agent with the code in front of it will otherwise describe what is there.
The command is named because the obligations of one part are commonly dozens and a form is designed against a few of them (`FR-ARCH-860`), and an agent given no way to narrow will either read all of them or guess.
The guard against a record per class is in the statement rather than left to the standard, for the reason `FR-SKILL-480` states a reading the standard also states: the procedure is what an agent reads first, and the failure this grain invites is cheap to commit and expensive to undo.

### FR-SKILL-680 — Recovering the forms inside a part proposes, the maintainer approves

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-520]
depends_on: [FR-ARCH-780, FR-ARCH-980]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch-harvest/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-14
```

The procedure that recovers an architecture from a project that already has one **shall** write the forms inside a part only in batches shown to the maintainer beforehand, one part at a time.

**Rationale.** The discipline `FR-SKILL-520` sets for a cut, at the grain of a form, and the one place in the framework where the code-first direction is the right one: a project adopting this grain has code and no records, and recovering the forms from what is declared is what the standard says belongs to a harvest rather than to the everyday order.
One part at a time because that is how the closure rules read the grain — a part holding no form is silent, and a part holding one is held to all its obligations — so a batch that covers half a part leaves the project worse off than before it started.

### FR-SKILL-690 — The architecture audit judges the form inside a part

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-530]
depends_on: [FR-ARCH-780]
refines: []
conflicts_with: []
code: [.claude/skills/srs-arch-audit/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-14
```

The procedure that audits an architecture **shall** judge every form a part holds as it judges the part — against the readings the architecture procedure carries, and ending each finding in an act.

**Rationale.** An audit that reads the parts and not what they are made of inside reports on the half of the model the checker already covers best, and leaves unjudged the half that was added because a maintainer's finding about a form could not be named at all.
The same acts and the same prohibition on a score carry down from `FR-SKILL-530`: what differs at this grain is what is read, not how a finding is written.

### FR-SKILL-700 — The procedure the project names is the one used

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-440, FR-SKILL-630, FR-SKILL-640, FR-SKILL-650]
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-14
```

Where the project names a procedure for an act, the agent guide the framework ships **shall** require that procedure be used unless the instruction named another.

**Rationale.** The guide names a procedure for every act the framework has one for, and until this rule nothing said that the naming was binding.
What that costs is already recorded in `FR-SKILL-640`: the loop was driven by a general build procedure of the maintainer's own machine while the framework had nothing in its place.
The three procedures it had nothing in its place for exist since 2026-10-13, and a general procedure of the same kind keeps being the one invoked, because a list of names is not an instruction to prefer what it names.
Measured here on 2026-10-14: the architecture stage of this repository was built through a general procedure, and the set of checks was assembled from the files that had been edited instead of derived from the requirements the change touched, which is what `FR-SKILL-100` exists to do and the one thing the two procedures do differently.

A prescription and not a prohibition, because an instruction that names a procedure is the maintainer's to give; what the guide can ask is that the named procedure be the project's wherever the instruction left the choice open.
Held by `tests/guide-parity.sh`, which finds the rule's own words in both guides: the rule travels into a project inside the region `FR-SKILL-440` keeps verbatim, and a rule that can be deleted silently is one that will be.

### FR-SKILL-710 — Where another procedure is named, the project's is named too

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-700]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-14
```

Where an instruction names a procedure other than the one the project names for that act, the agent guide the framework ships **shall** require that the project's procedure for the act be named before the instruction is followed.

**Rationale.** `FR-SKILL-700` prescribes and forbids nothing, so it is silent at the one point where it is overridden — and that is the point at which the substitution stops being visible.
Measured here on 2026-10-14: an instruction named a general procedure, it was followed to its end, the project had a procedure for the same act, and the maintainer found that out by asking afterwards.
Naming it costs a clause and leaves the decision where it was: the instruction still stands, and what the maintainer gets is the chance to say that it was given without knowing there was an alternative.

Not a question to be asked, because an instruction that names a procedure has already answered it; the obligation is to say what the project holds for that act, in the same message, and go on.

### FR-SKILL-720 — A report is not sent inside a code fence

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-270]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-14
```

When a procedure reports to a person, it **shall not** send the report inside a code fence.

**Rationale.** `FR-SKILL-270` asks for sentences that follow one another, and a fence defeats it without touching a word: the text inside can be connected prose and still arrive as characters, with every heading, every emphasis and every path printed as the markup that was meant to produce them.
Measured here on 2026-10-14: the reports of two stages were sent that way, and the maintainer read them as raw markup and said so — against the same session's ordinary messages, where the three distinctions a reader actually has are visible, the two kinds of emphasis and the mark a renderer puts on a path written as code.
A fence removes all three at once, which is why this is a rule of its own rather than a clause of `FR-SKILL-270`: that rule is about what the sentences are, and this one is about whether the reader is shown any.

The fence arrived from the report template of a general procedure, which is the gap `FR-SKILL-700` was written for.
The prohibition is narrow on purpose — a fence around what is quoted for the reader, a statement to be approved or a message to be pasted, is what a fence is for, and nothing here touches it.

### FR-SKILL-730 — A procedure's description opens with the moment it is invoked

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-700]
depends_on: [FR-SKILL-630, FR-SKILL-640, FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs-build/SKILL.md, .claude/skills/srs-review/SKILL.md, .claude/skills/srs-drive/SKILL.md, .claude/skills/srs-commit/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-15
```

Where the framework ships a procedure for an act that a general procedure outside the project also covers, that procedure **shall** open its own description with the moment at which it is invoked.

**Rationale.** `ADR-0056` decided that the guide is where a rule of this kind can be stated at all; it was right about the rule and incomplete about the instrument.
A client chooses a procedure by its description, which an agent reads in every session as it reads the guide, and the description of each of these three opened with what the procedure does and closed with a trigger only its own author could evaluate.
`srs-build` asked for "when a change will not be finished in one pass", which is a prediction an instance never makes — it believes one pass will do until the second begins.
`srs-review` and `srs-commit` asked for "when a change is finished" and "when a commit is the next step": the first is the moment at which the report is already being written, and the second never arrives, because the commit is made with the maintainer's own git client.
Against that, `srs` opens with "Invoke ALWAYS before any code change that alters behavior", and it is the procedure a fresh instance reaches for unprompted.
Counted on 2026-10-15 from the clients' own session logs, over five sessions of one project using the framework and one session of another: `srs` and `srs-new` were invoked eleven times unprompted, `srs-build` and `srs-review` once each and both after the maintainer asked why they were not, and `srs-commit` never.

A moment and not a kind of change, because a moment is observable from outside the agent — the next edit, the report, the message — while whether work will take a second pass is a judgement of the thing not yet done.
That is also why the moment is the start of the work and not the point at which it is known to be long: the procedure itself asks what the work is worth in passes, and an instance that could answer that before starting would not have needed the rule.
Measured again on 2026-10-16, by asking fresh instances in this repository rather than by reading sessions — three runs per act, every procedure of the project and the maintainer's general ones all in reach, the prompt naming none.
An order to build two requirements the specification already carries took `srs` three times of three and this procedure none; an ask to go over a finished change before a commit took no procedure at all, three times of three; the commit act took `srs-commit` three times of three.
So two of the three descriptions are read against zero of three, and the third against three of three.
Rewriting the third anyway, and what that risks, is `ADR-0057`, which records this decision and the three it was taken against.
The same nine runs after the four texts were rewritten: nine of nine, each invoking the project's procedure for the act as its first move, the commit act included.
What the pair of numbers cannot say is which of the four texts moved it — the descriptions, the two rules of the guide and the per-agent file were changed between the runs, and three of them are read by a fresh instance in this repository.

The instrument is `tests/skill-instructions.sh`, which reads each procedure's file whole, its frontmatter with it; what a list of literal tokens cannot hold is whether the moment named is the right one, and that stays the reader's.

### FR-SKILL-740 — A procedure says in its description that it comes first

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-700]
depends_on: [FR-SKILL-730]
refines: []
conflicts_with: []
code: [.claude/skills/srs-build/SKILL.md, .claude/skills/srs-review/SKILL.md, .claude/skills/srs-drive/SKILL.md, .claude/skills/srs-commit/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-15
```

Where the framework ships a procedure for an act that a general procedure outside the project also covers, that procedure **shall** state in its own description that it comes ahead of any general procedure of the same kind.

**Rationale.** `FR-SKILL-700` states the preference in the guide, where it holds for every act and names no procedure of its own.
This states it where the choice is actually made: the general procedures that cover these three acts describe themselves with the phrases a maintainer uses for the act — build it until it works, check everything, is this ready to commit — and tell the client to use them proactively, while the project's three said nothing about precedence at all.
A description that summarises a procedure competes on summary; one that claims the act competes on the act.

The claim is about a kind and names no procedure, for the reason `ADR-0056` gave when it refused a refusal: the general procedures exist on whatever machine the session runs on, this repository cannot enumerate them, and a project installed later would carry a rule about something it does not have.
It is a statement of precedence and not a prohibition — an instruction that names another procedure has already made the choice, and `FR-SKILL-710` covers what is owed then.

What the cold runs of 2026-10-16 add is a limit on the claim: with `build-loop`, `review-loop` and `commit-prep` all in reach, not one of the nine runs invoked any of them.
The substitution measured over the sessions is a thing of long sessions, where the act arrives in the middle of work already under way, and not of a prompt that puts the act by itself.
The sentence of precedence is written for that session, then, and the number a cold run moves is `FR-SKILL-730`'s half — whether the description names the moment at all.

### FR-SKILL-750 — The guide says when a procedure is invoked, not that it exists

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-700]
depends_on: [FR-SKILL-440]
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-15
```

The agent guide the framework ships **shall** state that the procedure for an act is invoked at the moment the act begins — the first step of the work, the report that calls work done, the message of a commit — rather than once the act is under way.

**Rationale.** Rule 12 of *The rules most easily broken* stood in a project's guide on 2026-10-15, upgraded that morning, and the instance passed it.
Asked to build the first of five requirements it had just authored, it read the file it was about to edit and invoked nothing; asked why, it answered that it had not named the build procedure and took it.
The rule says which procedure is used and is silent about when the question arises, and the moment is exactly what an instance loses: it slides out of authoring, which has a moment of its own and a procedure that claims it, into building, where it is already inside the act and the choice feels settled.

Three moments named rather than a formula, because they are the three acts the framework ships a procedure for and the three an agent otherwise covers with a general one; a formula would be a sentence nobody could be held to.
None of the three is named by what the work produces: the build procedure is for work of any kind that takes more than one pass — code, a document, a file layout, a check, an investigation — and a moment described as the first edit of a build would have cut all but the first of them out.
The instrument is `tests/guide-parity.sh` over literal phrases of the rule's own words, as `ADR-0056` chose for rule 12: a rule in a file every session reads and no suite holds is a rule the next edit deletes.
It is a sentence of rule 12 rather than a rule of its own, because it answers the question rule 12 opens — which procedure, and from when — and a reader meets the two together or not at all.

### FR-SKILL-760 — The per-agent entry file names the procedure for every act

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-440]
depends_on: [FR-INIT-360]
refines: []
conflicts_with: []
code: [CLAUDE.md, skeleton/CLAUDE.md]
tests: [tests/guide-parity.sh]
created: 2026-10-15
```

The per-agent entry file the framework ships **shall** name the procedure the framework ships for each of the acts a session performs by reflex — a change to behaviour, work over more than one pass, a review and a commit.

**Rationale.** Read on 2026-10-15: `skeleton/CLAUDE.md` and this repository's own `CLAUDE.md` name six procedures and not one of the three the work is driven by, although the guide's region has named all three since 2026-10-13.
Every project installed since then received a per-agent file that sends a change to behaviour through `srs` and says nothing about building, reviewing or committing.
One project has the line; it was written by hand into that project's own file on 2026-10-15 at the maintainer's demand, which is the measurement of what the skeleton owes the others.

The region of `AGENTS.md` names the three already, and names them as files — a procedure that writes a list and judges work against it — which reads as documentation of what exists rather than as an instruction to invoke.
The per-agent file is where the imperative belongs, because it is the file the one client that has a procedure mechanism reads, and because it already carries the same imperative for `srs`.
Four acts named rather than a formula: "every act an agent would otherwise cover with a general procedure of its own" cannot be confirmed by anybody, and four names can.
The file is the project's after the install (`FR-INIT-360`), so this reaches a new project through the skeleton and the rest through the installer's report (`FR-INIT-400`).

### FR-SKILL-770 — Whether a fresh agent reaches for the project's procedure is measured, not assumed

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-310]
depends_on: [FR-SKILL-700]
refines: []
conflicts_with: []
code: [tests/eval/scenarios]
tests: [tests/proc-eval-smoke.sh]
created: 2026-10-15
```

The set of scenarios the framework carries **shall** hold, for every act it ships a procedure for that a general procedure outside the project also covers, a scenario whose prompt names no procedure and whose check is that the instance invoked the project's one.

**Rationale.** The harness of `FR-SKILL-310` already scores whether an instance invoked a named procedure; what the set lacks is a question that leaves the choice open.
All nine scenarios name the project's procedure in their own prompt — "Following the project's procedure for a finished change", "Do everything the project's procedure asks" — so the set measures what a procedure costs once it has been chosen and nothing about whether it would be chosen.
The failure measured on 2026-10-15 is the second kind, and it is the one the descriptions and the guide are being changed for; a change to a description can only be read against a number taken before it.

A prompt that names no procedure, because naming one is the variable under test, and an ordinary instruction is what the act actually arrives as: build this, check what I changed, write the commit message.
The check is the invocation and not the outcome, because what is being measured is the choice; what the procedure then yields is what the rest of the scenario's checks are for.
A measurement and not a gate, for the reasons `FR-SKILL-290` gives: a run varies, the client needs an account and a network, and the number is read against the number before a change by whoever made it.

### FR-SKILL-780 — A procedure whose act is part of another's names that other

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-730]
depends_on: [FR-SKILL-100, FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs/SKILL.md, .claude/skills/srs-check/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-15
```

Where the act one procedure the framework ships claims is part of what another of them claims, its description **shall** name that other procedure.

**Rationale.** `srs-check` describes itself as the procedure for "when the user asks to check, verify or review work before committing", which is the trigger `srs-review` needs; read on 2026-10-15, it is the only shipped description that claims the word review.
The two are not alternatives — naming the checks a change calls for is one of the passes a review is made of (`FR-SKILL-100`, `FR-SKILL-650`) — and a client choosing between two descriptions has no way to learn that from either.
The obligation falls on the narrower procedure, because it is the one reached by mistake: the wider act contains it, so an instance that takes the narrower one has done part of the work and will report it as the whole.

Two pairs are held today: `srs-check` names `srs-review`, whose passes include it, and `srs` names `srs-build`, which it is one pass of.
The second was found by measurement and not by reading — on 2026-10-16 a plain order to build two requirements took `srs` three times of three, and `srs` said nothing of the procedure for work that takes more than one pass.
A pair a reader finds later is a line in the list and a sentence in the description; the rule is about the kind, and the suite holds what has been found.

### FR-SKILL-790 — A step a procedure skipped stops it

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-320]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-15
```

The agent guide the framework ships **shall** require that where a step a procedure requires has not been carried out, the procedure stop and put that to the person rather than name the omission and carry out the act the step precedes in the same message.

**Rationale.** Reported by the maintainer on 2026-10-15 from a session of a project using the framework: the commit procedure's first step requires the review and the checks both, and says in that same step that neither stands in for the other; an instance ran the checks, did not run the review, named the omission and committed in the same turn.
What that cost is not the missing review but the form of the message — a question that blocks became a notice, and the maintainer had no turn in which to answer it.
`FR-SKILL-320` asks that what is put to a person for a decision be in the message that asks, and is silent about whether the act waits for the answer; this is that silence.

In the guide rather than in the commit procedure alone, because the shape is not the commit's: every procedure the framework ships has a step another step depends on, and an instance that has already decided to finish will name the gap on its way past it.
Naming the omission is what the honest version of the failure looks like, which is why the rule has to say that naming is not enough.

### FR-SKILL-800 — A description names the moments that are not requests

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-730]
depends_on: [FR-SKILL-090, FR-SKILL-130, FR-SKILL-180, FR-SKILL-330]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md, .claude/skills/srs-bet/SKILL.md, .claude/skills/srs-audit/SKILL.md, .claude/skills/srs-harvest/SKILL.md, .claude/skills/srs-baseline/SKILL.md, .claude/skills/srs-arch-harvest/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-17
```

Where the agent guide or another procedure the framework ships calls for a procedure at a moment that is not a request from the user, that procedure **shall** name that moment in its own description.

**Rationale.** Counted on 2026-10-17 over the shipped texts — the guide's region, the per-agent entry file and the bodies of all seventeen procedures: eleven lines send work to `srs-new`, more than to any other procedure, and its description names one moment, "when the user wants to add a requirement".
The other ten arrive inside another act and not as a request: `srs` sends the behaviour no requirement covers, the requirement that no longer says what is about to be built, the statement that has to be reworded as the loop closes, and the plan step that finds uncovered behaviour; `srs-build` sends the build that needs a requirement; `srs-review` sends the statement found wrong; the guide's rule 9 sends the rule a conversation settled (`FR-SKILL-330`).
Two more of the same shape: `srs-bet` is called at the moment a requirement has just been authored (`FR-SKILL-180`) and where a ground is refuted or expired, and its description names neither; `srs-audit` is offered before a baseline is frozen (`FR-SKILL-130`), and its description does not name that either.

The moments that are not requests are the ones worth stating, because the ones that are requests are already in every trigger list and because a client that reads descriptions rather than bodies sees nothing else.
This is the same failure `FR-SKILL-730` measured, in the other direction: there a description asked for a prediction nobody makes, here it waits for a request that never comes, and both leave the instance inside an act it did not choose a procedure for.

The instrument is `tests/skill-instructions.sh` over literal phrases of each description, as `ADR-0057` chose for `FR-SKILL-730`.
What a list of tokens cannot hold is whether the moments named are all of them; that stays the reader's, and the count above is how it was done this time.
Not measured as `FR-SKILL-770` measures a contested act: a scenario for a moment that arrives mid-work would have to put the instance inside another act first, which measures that act as much as this one.

### FR-SKILL-810 — The guide names the authoring procedure where it asks for a requirement

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-750]
depends_on: [FR-SKILL-330, FR-SKILL-700]
refines: []
conflicts_with: []
code: [srs-dd/guide.md]
tests: [tests/guide-parity.sh]
created: 2026-10-17
```

Where the agent guide the framework ships requires that a requirement be offered or authored, it **shall** name the procedure the framework ships for authoring one.

**Rationale.** Read on 2026-10-17: the region never names `srs-new`, in any of its rules or lists, while rule 12 requires that the procedure the project names for an act be the one used and named before the instruction is followed.
Rule 9 is the one rule that describes an act and leaves the procedure for it unnamed: it asks that a rule the conversation settled be offered as a requirement (`FR-SKILL-330`) and says nothing about what to offer it with.
The moment it describes is the moment rule 12 warns about — the instance is inside the task it just settled something in, where the choice of procedure feels already made.

### FR-SKILL-820 — The unattended procedure states the authorisation it runs on

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-640]
depends_on: [FR-SKILL-630, FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md, tools/srs_init.py]
tests: [tests/skill-instructions.sh, tests/installer-smoke.sh]
created: 2026-10-17
```

Where the framework ships a procedure for working while the maintainer is away, that procedure **shall** require that the standing authorisation it runs on be stated in the maintainer's own words, that what those words do not cover be named, and that nothing outside them be run.

**Rationale.** `SRS-DD-ART-030` reserves builds, tests and every other such run for the maintainer's explicit confirmation, each time.
A run with nobody to ask either has that confirmation once, for the whole run, or it has none and proceeds anyway; the second is what an unattended mode becomes when nothing says otherwise.
Stating it in the maintainer's own words rather than as a summary, because the summary is written by the party it benefits, and a generous reading is the ordinary way this fails: "build what you can" is not permission to install into another repository, to spend money on a measurement or to delete what somebody else wrote.
Naming what the words do not cover is the half that makes the first half checkable: an authorisation with no stated edge has no edge.

### FR-SKILL-830 — What the method reserves is not decided unattended

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-030]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-17
```

The unattended procedure **shall** require that a decision the method reserves for the maintainer — approving a requirement, withdrawing or superseding one, the version of a release or a baseline, and any irreversible or outward-facing act — be treated as a block to be reported rather than as a judgement call to be taken.

**Rationale.** `SRS-DD-ART-010` leaves the decisions to the maintainer and `SRS-DD-ART-020` makes a status the record of their approval; an unattended run is the one mode in which both are easy to take by accident, because the instance that wants to finish is the only party in the room.
The list is enumerated rather than left to judgement: a rule that says "nothing important" is applied by whoever is already inclined to continue.
The loud version of the failure is the one worth naming in the procedure — *the obvious thing to do here is* — because it reads like a judgement call and is a decision.

### FR-SKILL-840 — A decision taken alone is recorded with the alternative it beat

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-350]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-17
```

The unattended procedure **shall** require that every decision it took without the maintainer be recorded with the alternative it beat — in the project's decision record where the decision has consequences, and in the run's report where it has none.

**Rationale.** The maintainer reads an unattended run once, at the end, and what they have to be able to do in that read is reverse a decision.
A decision with no alternative recorded cannot be judged: there is nothing to compare it with, and the next run takes it again for the same unstated reason.
`FR-SKILL-350` already asks a change to record the decisions its requirement left open; this says the same for the decisions the maintainer's absence left open, which is a larger set and the one nobody asked for.

### FR-SKILL-850 — A blocked item is put down with its loop closed

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-400, FR-SKILL-790]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-17
```

The unattended procedure **shall** require that an item it cannot finish without the maintainer be put down with its status, `code` and `tests` saying what is built, and with what blocks it and the options recorded where the project keeps its open questions, before the next item is taken.

**Rationale.** The instruction that creates this mode asks the run to switch rather than stop, and a switch is where the half-built item is left: the status still says what the work intended, the fields name files that do not do it yet, and the next reader finds a requirement that lies.
`partial` is a status for exactly this, and `specs/91-open-issues.md` is where a question the project cannot answer today already goes (`FR-SKILL-400` takes it out again when a change settles it).
One item open at a time, because two half-built items are not twice the mess; they are a state nobody can reconstruct, including the run that made it.

### FR-SKILL-860 — The run makes the commit unless the maintainer withheld it

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-630, FR-SKILL-650]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-17
```

The unattended procedure **shall** require that the run make the commit of each item it finished, through the project's commit procedure, unless the maintainer's words withheld the commit.

**Rationale.** The mode exists so that work lands while the maintainer is away, and a run that stops at every prepared message lands none of it: what the maintainer comes back to is one working tree holding every item at once, with no history to say which edit belonged to which item and nothing to revert but all of it.
That is the same state this procedure's rule against two open items was written to prevent, arrived at from the other end.
`FR-SKILL-630` keeps the commit procedure itself stopping at the message, and that does not change: the procedure prepares, and whoever called it commits — a maintainer at their client, or, here, the run holding their word for it.
The default is to commit, not to commit only where the authorisation mentions a commit: an instruction to carry on without them is read as covering the step every change ends at, and the maintainer who wants the work left uncommitted says so, which is one sentence against the pile of unattributed edits the other default produces.
A push and a tag are not read in with it — `FR-SKILL-820` has the procedure name what the words do not cover, and these two stay named there, because a commit on a branch is reversible by whoever reads the run afterwards and a push is not.

### FR-SKILL-870 — A test added in a pass is seen to fail before the pass closes

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-640]
refines: [FR-SKILL-160]
conflicts_with: []
code: [.claude/skills/srs-build/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-18
```

When a pass of a build adds a test for a requirement verified by test, the build procedure **shall** record the change against which that test was observed to fail, before the pass closes.

**Rationale.** `FR-SKILL-160` already makes a reddening change the condition for counting a test as proof, and it binds the audit alone — which executes nothing, so it names the change rather than seeing it. The build is where the test is written and where a run is being offered anyway, so the same proof costs one observation instead of a reconstruction weeks later, by a reader with less of the code in mind than whoever wrote it.
What that reader is reconstructing is the shape this framework already pays to catch twice: a suite whose subject matches the statement and whose assertions reach one of its obligations reads as covered from every angle, and `FR-CI-080` is the same worry narrowed to one class of assertion.

Observed rather than named is the whole difference from `FR-SKILL-160`. By the time a pass closes the code exists and the test is green, so the observation has to be taken while the code does not: the test run before what satisfies it, or the behaviour taken out and the test run again. Which of the two is the procedure's business — this requires the record, not the route.

A pass that ran nothing gets no weaker version of this. `SRS-DD-ART-030` puts every run behind the maintainer's confirmation, and where it was withheld the pass has verified nothing at all, so `FR-SKILL-790` stops the procedure and says which step did not happen. The alternative read — fall back to naming the change where no run was authorised — was available and rejected: a fallback that is always reachable is the one always taken, and it would leave this requirement saying what `FR-SKILL-160` says.

This is not the TDD cycle. Nothing here fixes an order of writing, holds a pass to red-green-refactor, or asks for a run per edit; `ADR-0045` refused that as the business of whatever loop is building, and it stays refused. What is adopted from it is one observation, recorded.

### FR-SKILL-880 — The commit message's body says what changed, not how the work went

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-630]
refines: []
conflicts_with: []
code: [.claude/skills/srs-commit/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-18
```

When the commit procedure writes a message, it **shall** hold the body to what changed, with a reason only where the change does not show it.

**Rationale.** The procedure bounded the body's form — plain sentences, and none where there is nothing to say — and left its content unbounded, and the content is what runs long: the passes the work took, the checks that came back green, the options weighed and dropped, the requirement's rationale said over again. All of it is true, none of it is what a log is read for, and each line of it stands between the reader and the one thing they came for, which is what changed.
A reason is kept for where the change does not show it, because that is the only part a diff cannot supply and the only sentence a reader would otherwise reconstruct from the code.
Where the argument for a change belongs is settled elsewhere and does not need repeating in the log: `specs/adr/` holds a choice with consequences and the requirement's own rationale holds why the obligation reads as it does, and the message names both by the identifiers `SRS-DD-ART-060` asks it for.
`FR-SKILL-540` holds the style of a report to a person; a commit message is a record rather than a report, and what it needed bounded was not its style but what may be in it.
A caveat is not narrative and stays — what is not built, what is left open, what was hardcoded are facts about the change, and they are the first thing a reader of the log is entitled to.

### FR-SKILL-890 — The queue is computed again after every item

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-850, FR-SKILL-910]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-18
```

The unattended procedure **shall** require that the queue be computed again from the project's own backlog after every item, whether the item was finished or put down.

**Rationale.** A queue written before the first item is a snapshot, and the run changes what it is a snapshot of: an item parked because its dependency was unbuilt is takeable once the run builds that dependency, a question the run wrote where the project keeps its open questions is an item nobody has taken, and a requirement authored during the run is approved and unbuilt. All three are sources the queue is computed from, and a run that works the written list reaches the end of the list and reports that no work is left — which is what the maintainer observed, a run that stopped after a few items and found more on being started again.
After every item rather than once before the run concludes: the parked item is the common case, and a dependency built in the second item leaves its dependant unavailable for the rest of a run that counts only at the end. A recount is four read-only commands and the same four the first count used.
`FR-SKILL-850` has the block of a put-down item written where the project keeps its open questions, which is one of those sources; this is what makes the run read it.
The other three stop conditions do not change, so the recount cannot run on indefinitely: the budget, a block met twice, and an item needing a run the authorisation does not cover all still stop it.

### FR-SKILL-900 — An item put down is taken up again only on a named change

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-830, FR-SKILL-850, FR-SKILL-890]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-18
```

The unattended procedure **shall** require that every item it put down be read again against what has changed since, and taken up only where the change that makes it takeable can be named.

**Rationale.** The recount brings a put-down item back into view, and what to do with it has two readings. The run may judge the block again, or it may look for what changed. The first was rejected: a block is a block because the decision in the way is of a kind `FR-SKILL-830` reserves, and a kind does not change by being read a second time — what a free second reading buys is an unattended run that re-opens reserved decisions until it finds a reading under which it may continue, which is the failure the mode was admitted with a bounded list to prevent.
Naming the change is what separates the two: a dependency now built, a decision now recorded in `specs/adr/`, a question the project has since answered. Where no change can be named the item stays down, and the run says so rather than attempting it again.
One thing is worth reconsidering, and it is not the decision: whether the item was blocked at all. A decision of a kind `FR-SKILL-830` does not reserve was the run's to take when the item was put down, and taking it now is an ordinary decision recorded with the alternative it beat (`FR-SKILL-840`). A block put down out of caution is the one kind a second reading can resolve.
The review procedure's rule is what the second reading borrows — a second look reaches what the first did not only by coming at it another way — and not the procedure itself: `.claude/skills/srs-review/SKILL.md` judges a finished change, and a block is a question rather than a change.

### FR-SKILL-910 — The queue is written from the project's own backlog

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-18
```

The unattended procedure **shall** require that the queue be written from the project's own backlog, as its tooling and its open questions report it, rather than from a search over the repository.

**Rationale.** The procedure has asked for this since it was written and no statement obliged it, which an audit of the area found on 2026-10-17: the four commands were in the procedure's list of what it must name, under a comment that named no requirement. `FR-SKILL-890` and `FR-SKILL-900` then put two obligations on top of a queue nothing in the specification established.
Where the queue comes from is the difference between an unattended run and an agent choosing its own work. A search over the repository returns what matches a word somebody guessed, and what looks takeable returns what is easy; the project's own backlog is the one list the maintainer can predict before the run and read after it, because the same four commands answer for them as for the run.
Written as what the tooling and the open questions report rather than as a list of tools, because which tool answers depends on the layers a project keeps — a project with no architecture layer and no register has two of the four sources, and the requirement holds for it unchanged.

### FR-SKILL-920 — A resumed run reads from the repository what it already did

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-820]
depends_on: [FR-SKILL-840, FR-SKILL-850, FR-SKILL-860, FR-SKILL-910]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-19
```

Where the unattended procedure resumes after the conversation that carried it was lost or summarised, it **shall** require that what the run has already done be read from the repository — the commits it made, the decisions it recorded and the open questions it wrote — and the queue computed again from the project's own backlog, before any item is taken.

**Rationale.** Read on 2026-10-19 over three unattended runs of this procedure in other projects: four of the five reports that announced a stop stand fourteen records before a boundary whose first line says the session ran out of context, with no instruction from the maintainer in between, and the segment after one of those boundaries rebuilt the queue from one source of the four and reported no work left while seventy-seven approved and unbuilt requirements stood in that project's specification. No limit of the client appears in any of the three runs: no response ended for want of output tokens, no usage or rate limit was reported, and no request failed.
What the run has to carry is therefore not lost but unread. The commits are the items it finished (`FR-SKILL-860`), the decisions are in the project's decision record (`FR-SKILL-840`), what blocks an item and the options are where the project keeps its open questions (`FR-SKILL-850`), and the queue was never state at all — it is computed (`FR-SKILL-910`). A file of the run's own was weighed and refused in `ADR-0062`: it would hold what four requirements already make durable, and it would need a name in every project the framework is installed into.
The one thing deliberately not carried across is the authorisation. `SRS-DD-ART-030` gives a run one confirmation for one run, and a run that resumes on an authorisation nobody repeated is worse than a run that stops and asks for it, which `FR-SKILL-820` already makes it do. The budget goes the same way at no cost: the procedure states what the run is worth before the first item, and a resumed run states it again.

### FR-SKILL-940 — A run that stops for want of work shows what it counted

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-890]
depends_on: [FR-SKILL-910]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-19
```

Where the unattended procedure stops because computing the queue again yielded no item it may take, it **shall** require that the report give, for every source the queue is computed from, what that source returned at the last recount.

**Rationale.** "The recount adds nothing" is the condition `FR-SKILL-890` lets a run end on, and as a sentence in a report it cannot be falsified: a run that queried one source and a run that queried all of them write the same line. On 2026-10-19 the difference between those two runs was seventy-seven requirements nobody had built.
What each source returned, rather than the queue itself: they are four counts, they cost the report nothing, and a zero against a source the maintainer knows is not empty is the one reading that catches this from outside the run.
Verified as every statement in this area is — the procedure is held to saying it, and whether a given run obeyed it is read in that run's report, which is what the obligation exists to make readable.

### FR-SKILL-950 — A block names the kind that reserves it

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-830]
depends_on: [FR-SKILL-850, FR-SKILL-900]
refines: []
conflicts_with: []
code: [.claude/skills/srs-drive/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-10-19
```

The unattended procedure **shall** require that an item put down name which reserved kind its block belongs to, and that an item whose block names none of them be taken rather than put down.

**Rationale.** `FR-SKILL-830` names the kinds a run may not decide and makes a decision of one of those kinds a block. Nothing asked the run to say which kind it was, and a block with no kind named is the cheapest exit that still looks honest: read on 2026-10-19, one run stopped over a single number in a configuration file, which is a decision of no kind the article reserves, and another put an item down as not described by any requirement, where the procedure says such an item starts at `srs-new`.
Naming the kind is the whole mechanism: a sentence that has to end in one of the listed kinds either ends there or shows that the decision was the run's to take.
And the other half — taken rather than put down — because a block naming no kind is a judgement call, and leaving it a block would let the naming be skipped at no cost. `FR-SKILL-900` undoes such a block on a second reading; this keeps it from being made.

### FR-SKILL-960 — Authoring dates the requirement it writes

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-170]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md]
tests: []
created: 2026-10-27
```

The authoring procedure **shall** have the agent write the date of writing into the new requirement's `created` field.

**Rationale.** `INV-SPEC-170` makes the field required, so a block written without it is refused where it is written, and the procedure that writes blocks is what has to write it.
It is the one field whose value nothing can recover later: a status is read off the lifecycle, a link off the requirement at the other end, and the day a requirement was written leaves no trace at all once the commit's date is the only one left (`FR-SPEC-020`).

Written rather than asked about. The value is today's date, the dialog has nine steps already, and a question whose only answer is something the agent can read for itself is the step that teaches its reader to skip steps.

### FR-SKILL-965 — The authoring procedure writes the call that records a requirement

```yaml
status: implemented
verification: T
derives_from: [NFR-SKILL-010]
depends_on: [FR-SPEC-090, FR-SPEC-100]
refines: []
conflicts_with: []
code: [.claude/skills/srs-new/SKILL.md]
tests: [tests/skill-instructions.sh]
created: 2026-11-07
```

The authoring procedure **shall** write the call that records a new requirement, and what the block that call reads on its standard input holds, in the order it holds it.

**Rationale.** Measured over six runs of the scenario that writes a requirement: the dialog was followed to its last step and then the agent went looking for the operation. `srs-dd/spec new --help` was called once in every one of the six, and in every one the engine's own source was read as well — `ls srs-dd/tools/srs_cli/`, a search for `stdin`, then `ops/new.py` — two to three calls spent reading the implementation of a write the procedure had just asked for.
Nothing written says what arrives on that input. `srs-dd/standard.md` holds no occurrence of `standard input` or of `stdin`: it describes the record as it lies in a file, which is not the contract of an operation. And the procedure's last step said to write the requirement into the file and named no operation at all, which is why part of those runs wrote the record with an editor instead of the operation `FR-SPEC-090` and `FR-SPEC-100` define.
Three runs taken after the call was written reached for neither: none called the operation's help, none read its source, and all three wrote the record with the operation rather than with an editor, the specification reading clean after each.
The reading is of those three facts alone, since the two sides differ in more than the procedure.

**In the procedure rather than in the guide, the help or the vocabulary.** The guide is in the context of every session without a call and has fourteen words of room against its budget; the procedure is read first in every run of that scenario and has four hundred and forty. The help and the source are each a call, and the call is what this removes. `FR-VIEW-360`'s reading prints the words a block may use, and the contract of an operation's input is not a lexicon of words. `ADR-0098` records the comparison.

**Written rather than described**, for the reason `FR-SKILL-985` gives: an explanation is what a shortened procedure loses first, and a written call is what gets copied.


### FR-SKILL-970 — The region names no operation the project cannot run

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-380, FR-SKILL-440, FR-INIT-370, FR-INIT-420]
refines: []
conflicts_with: []
code: [tools/srs_init.py, srs-dd/guide.md]
tests: [tests/installer-smoke.sh, tests/upgrade-smoke.sh, tests/docs-content.sh]
created: 2026-10-29
```

The region the installer writes into a project's guide **shall not** name an operation that project's command cannot perform.

**Rationale.** `FR-SKILL-380` is the other direction and says the shipped guide names every operation the command performs; together they make the region what it is read as — the list of what can be run here. Until now only the first held, and the second was false the moment `FR-INIT-420` stopped shipping an operation of a layer the project declined: the guide went on describing `srs-dd/spec grounds`, `spec arch` and `spec arch-doc` to a project where none of the three exists.

An agent is the reader this region exists for, and it has no cheap way to find out that a line of its own guide is wrong. It reads the guide, runs what the guide names, and gets a refusal about a missing file — then has to decide whether the layer is absent, broken or half-installed, which is three readings of one sentence that should never have been there.

The lines are fenced in `srs-dd/guide.md` itself, in comments that name the layer, and the installer drops the fenced lines of a layer the target does not keep. The prose stays where it is written rather than moving into the installer, and a line reworded by somebody who never heard of this rule stays inside its fence. `FR-INIT-370` refreshes the region on every run, so a layer taken later brings its lines back in the same run that brings its operation.

### FR-SKILL-980 — A reading that takes several identifiers is written as one call

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-010]
depends_on: [FR-SKILL-440]
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md, .claude/skills/srs/SKILL.md, .claude/skills/srs-check/SKILL.md, .claude/skills/srs-new/SKILL.md, .claude/skills/srs-page/SKILL.md]
tests: [tests/guide-parity.sh, tests/skill-instructions.sh]
created: 2026-11-03
```

Where a reading of the command accepts several identifiers at once, the agent guide the framework ships and every procedure that prescribes that reading **shall** write it as one call over all of them.

**Rationale.** An agent copies the form it was shown. A guide that writes `srs-dd/spec show <ID>` and leaves the batching to a sentence beside it teaches the call it spelled, and `FR-SKILL-380` obliges the guide to name every operation while saying nothing about how the named one is called.

What that costs is the whole of why this is a requirement rather than a style note. Each call is a request, and each request re-reads the context before it, so a reading asked once per identifier charges the context again per identifier. Measured over 24 runs of the scenarios: 108 full reads standing in 56 consecutive chains, which is 52 requests spent on the shape of the instruction.

The obligation is on the written call and not on an explanation of it, because the explanation is what gets cut when a procedure is shortened — the failure `FR-SKILL-300` exists for — while a command written with three identifiers survives any shortening that keeps the command.

### FR-SKILL-990 — The guide says an operation's output is read whole

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-300, FR-SKILL-440]
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md]
tests: [tests/guide-parity.sh]
created: 2026-11-04
```

The agent guide the framework ships **shall** state that the output of an operation of the command is read whole, never through a filter the caller writes around it.

**Rationale.** Over twenty-nine measured runs the agent wrapped a filter around the command's output a hundred times, thirty-seven of every hundred calls it made; of the hundred, seventy-six chose how much to keep by a line count — `head -3`, `head -12`, `head -45` — against a record whose length it had not seen.
What that buys is a few hundred characters; what it costs when the count falls short is a second call for the same record, which is a whole request and the context before it read again. Five records were read twice that way in those runs.

**An obligation on the explanation, which this specification elsewhere refuses.** `FR-SKILL-980` is written against instruction-as-explanation and obliges the written call instead, because an explanation is what a shortened procedure loses first. There is no written form for "do not", and the shipped instructions already show no cut-down call — searched on 2026-11-04 across both guides and all sixteen procedures — so the form is already right and the sentence is the whole of what is missing. `FR-SKILL-300` is what keeps it through a shortening.

**It arrives after the reading it depends on.** Forbidding the filter before `FR-VIEW-430` exists takes from the agent the thing it was cutting for and offers nothing in its place.

### FR-SKILL-985 — The guide writes the call that searches the specification by word

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-440, FR-VIEW-270]
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md]
tests: [tests/guide-parity.sh]
created: 2026-11-04
```

The agent guide the framework ships **shall** write the call that searches the specification's text for a word.

**Rationale.** Measured over one agent session on this repository: of 2 333 calls that touched `specs/`, `arch/` or `grounds/`, 1 083 were a search over those files by hand — 46 per cent — and 760 more read a place in them by line number. The command was asked 151 times, six per cent of the work.
Of the hand searches, 79 per cent looked for a word in the prose, which is exactly what `FR-VIEW-270` answers: the filter reads the requirements and the documents beside them, and names the file and the line of every hit.

**The instrument was there and the agent wrote its own.** `FR-SKILL-380` holds the guide to naming every operation the command performs and says nothing about the filters of one, so the reading that searches by word is in no instruction the framework ships — and an agent writes the form it was shown, which is the finding `FR-SKILL-980` rests on.
Writing the call rather than describing the filter, for `FR-SKILL-980`'s reason: an explanation is what a shortened procedure loses first, and a written call is what gets copied.

**Beside `FR-SKILL-980` and `FR-SKILL-990` rather than after them.** All three say what form of call the guide puts in front of an agent — several identifiers in one call, output read whole, a word looked up through the command — and the number says so.

### FR-SKILL-988 — The guide names the fields a reading prints

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-440, FR-VIEW-460]
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md]
tests: [tests/guide-parity.sh]
created: 2026-11-08
```

The agent guide the framework ships **shall** name every field a reading of the specification can be asked for, in the order a record is printed in, and the way a reading is given the fields it is to print.

**Rationale.** The field names are the one part of a call an agent cannot infer: `--statements`, `--bare` and `--linked` are words no output prints, and a name that is nowhere written is found by asking the command — six runs of six spent a call on the writing operation's help before that call was written into the authoring procedure. The guide carries it rather than the help or the vocabulary of the block because the guide is already in the session when the first call is made, and asking costs the request this exists to save; `ADR-0098` named the guide the near miss for an operation's input and gave the reason as its budget, which the maintainer has since raised. The names and the way they are given are one obligation: the names alone cannot be used and the call alone has nothing to put in it.
The order belongs to the naming rather than beside it: a reader who takes the guide's sequence for the order a record prints in is right to, so the sequence is that order and not a second list. Naming them alone was green while two pairs stood swapped against what every reading prints.
What is named is what a call may ask for rather than everything an answer can hold: a place inside a sequence writes its own `file`, `line` and `kind`, and a reading writes a `note` where it has something to say — neither is a field anybody asks for, and the guide would be listing output instead of a vocabulary.
