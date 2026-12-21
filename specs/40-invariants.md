# Invariants and constraints

`INV-*` — properties that hold at all times · `CON-*` — constraints imposed on the project rather than chosen by it.

### INV-SPEC-010 — Identifiers are immutable and never reused

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-010]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py]
tests: []
created: 2026-08-07
```

A published requirement identifier **shall** keep its meaning forever: a cancelled requirement is retained in a status that says it was cancelled, and its number is never given to anything else.

**Rationale.** References to requirements outlive the requirements — in commit messages, review threads, and other projects' documents.
A reused number turns every one of them into a lie that reads as truth.

Which status that is belongs to the lifecycle rather than here.
This sentence named `superseded` and its pointer while that was the only way a requirement could be cancelled; there are two now (INV-SPEC-050), and listing them in both places is the second source of truth the standard warns against.

### INV-SPEC-020 — Links are stored in one direction only

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-030]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py]
tests: []
created: 2026-08-07
```

The specification **shall** record a link between two requirements in one direction only, leaving the reverse relation to be computed.

**Rationale.** A link written at both ends is a link that will one day disagree with itself, and nothing would say which end was right.

Between two requirements, and not between a requirement and a file.
This said "only forward links" while annotations were optional and could be read as a second opinion rather than a record; making them obligatory (ADR-0014) would have put the sentence in the way of its own tooling.
The two cases are not alike.
The reverse of `derives_from` is computed, carries no information the forward link lacks, and storing it creates a second copy of one fact.
The reverse of `code` is not computed and is not a copy: the field is the specification's claim that a requirement is realized in a file, the annotation is that file's own claim about why it exists, and they are made by different people at different times.
Their disagreement is something to report, not corruption to prevent — and it is reported on every run, which is the condition this rationale is really about.

### INV-SPEC-030 — A baseline and a release are separate acts

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/baseline.py, tools/srs_release.py, srs-dd/standard.md]
tests: [tests/baseline-smoke.sh, tests/release-smoke.sh]
created: 2026-08-09
```

A specification baseline and a release **shall** be cut as separate acts, neither creating the other's tag nor constraining the other's number.

**Rationale.** They answer different questions — a baseline freezes what the system must do, a release ships what it does — and they move at different rates: a specification can be frozen mid-development, and a release can ship with no requirement touched.
One command doing both made every release mint a baseline, including one whose own row records that nothing had changed.

### INV-SPEC-040 — The log defines the baselines

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-030]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/ops/baseline.py, srs-dd/standard.md]
tests: [tests/baseline-smoke.sh]
created: 2026-08-09
```

The baseline log **shall** define the specification's baselines, a `spec/v*` tag naming the revision of one only where such a tag was made.

**Rationale.** Making a tag from a script needs a git client configured for it, and many developers drive git through an application that keeps its own credentials and signing; a process resting on the tag is a process resting on the client.
A row is a file, and committing files is the one thing every client does.
Where a tag exists it names the revision — rows have been written a release late for this project's whole history, so their own commit is not what those tags froze — and where none exists, the commit that added the row is the baseline.

### INV-SPEC-050 — A requirement can be withdrawn as well as replaced

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [INV-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-12
```

A requirement cancelled with no successor **shall** be retained with the status `withdrawn`.

**Rationale.** The lifecycle ended at `superseded`, which the standard defines as cancelled *with a successor* and the checker enforces to the letter, so a requirement dropped because the behaviour itself was abandoned had nowhere to go.
What happened instead was worse than a dead end: it stayed `deferred`, where it reads as approved and merely late — and nothing here measures lateness, because a requirement carries no date and no rule counts how long one has stood.

FR-CHK-060 argues the opposite case, that a cancelled requirement without a successor is a dead end for whoever follows the reference.
A reference that arrives at *withdrawn, and here is why* is not a dead end; it is the answer.
The dead end is the one that arrives at a promise nobody intends to keep.

A sixth status rather than `superseded_by` made optional, because the two facts are different and both are worth counting: replaced by that one, and dropped with nothing in its place.
Collapsed into a single status, the dashboard's census, the baseline row and the graph all lose the ability to tell them apart.

The cost is a change to a released format, and not of the cheap kind.
The metadata block was built to gain a key without breaking anyone: one the format declares neither required nor optional is no error (IF-SPEC-010).
The status field has no such cushion — a value it does not know is a hard error — so a checker already installed in another project rejects a specification written against this standard until it is upgraded.
What it buys is a state the framework has never had; the alternative was to keep writing as though requirements are never abandoned.

What the status leaves open — what happens to requirements standing on the one being withdrawn — is settled in ADR-0013 and carried by FR-CHK-190 and FR-SKILL-150.

### INV-SPEC-060 — A requirement states one obligation

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: []
created: 2026-08-17
```

A requirement **shall** state exactly one obligation.

**Rationale.** A compound requirement leaves "it passes" undefined.
FR-VIEW-060 named six things under a single verb — search, filters, a dashboard, a graph, links in both directions, nothing over the network — and three of the six went unverified across several releases while the requirement stood `implemented` and its `tests` field stood filled.
Nothing was wrong on paper, because there was no paper to be wrong: one slot cannot record the state of six obligations.
The same reading is INCOSE's rule R20, which treats a combinator as the signal to split and names this exact consequence at verification time.

The mechanical half is FR-CHK-020: two bolded verbs are two requirements, and the checker says so.
The other half is out of its reach and always will be.
A single verb carrying a list of objects is as compound as two verbs, and what reads as a list depends on the sentence and on the language it is written in — the argument FR-SKILL-120 makes against word lists applies here word for word.
So this is held by the procedures that write statements and by whoever reviews them, exactly as INV-SPEC-010 is: nothing can prove a number was never reused either.

**A list is not by itself a second obligation**, and reading it as one would condemn three quarters of this specification.
FR-CHK-030 reports a link that does not resolve or that points at its own requirement; FR-CHK-090 takes three word lists from the configuration; IF-CI-020 gives three exit codes.
Each is one act stated over the cases it covers, and splitting them would produce requirements that cannot be read apart — worse, for an exit code table, it would destroy the only thing a caller binds to, which is that the codes are these and no others.

What makes a list compound is that its items are separable: each could be built, shipped and called done while the others were missing, and a reader told "that one is implemented" would have no way to notice.
That is the state FR-VIEW-060 was in — search, filters, a dashboard, a graph and links in one sentence, three of them verified, the requirement standing green for three releases while the rest were discovered one at a time.
The question to ask of a list is therefore not how long it is but whether the sentence could be half true without anybody being able to say so.

The price is more requirements.
FR-VIEW-060 is six of them, each with a number that can never be reused, its own links and its own `tests` field.
That is the point rather than the cost: a `tests` field is worth reading only when what it answers for is one thing.

Written after the passage in `srs-dd/standard.md` that carries it, which is the shape FR-SKILL-090 warns about — the rule was sharpened first and only then noticed to have no number to be cited by.
Recorded that way rather than backdated.

### INV-SPEC-065 — A statement is read without reading another requirement

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: []
created: 2026-11-05
```

A requirement's statement **shall** be understandable without reading another requirement.

**Rationale.** This is `C4 - complete` of the guide the standard takes its phrasing rules from, which asks a statement to describe what it obliges "without needing other information to understand the requirement".
A statement that sends its reader to another number is not one obligation anybody can verify: it is two records read together, and when the behaviour turns out wrong there is no answer to which of the two was.

What a statement may still do is delegate a set another requirement defines — the sections a page carries, the gaps a reading reports — because the alternative is the same list written in two places, and a copy drifts (INV-SPEC-110).
The reference is then carried by a link field as well, and FR-CHK-330 is where that is checked: the sentence may name it, the link bears the weight.
A relationship between two requirements is data, and the guide keeps it in an attribute of its own rather than in a sentence.

Measured on 2026-11-05: four of this project's 516 live statements name another requirement, three of them carried by a link field and one not; of the 226 in the project its suites run against, none.

### INV-GND-010 — Hypothesis identifiers are immutable and never reused

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/grounds.md, srs-dd/tools/srs_cli/read/grounds.py]
tests: []
created: 2026-08-20
```

A published register identifier **shall** keep its meaning forever: a cancelled entry is retained in a status that says it was cancelled, and its number is never given to anything else.

**Rationale.** `INV-SPEC-010` makes this promise for requirements and gives the reason: references outlive what they refer to.
Here it matters more, not less.
A refuted hypothesis is cited in the decision that removed the feature standing on it, and a declined one exists precisely so that the same question returning in six months is answered from the record.
A number handed to something else turns both citations into quiet lies.

Stated for the register rather than inherited from the requirement invariant because the two registers are separate and nothing makes a promise about one apply to the other.

### INV-GND-020 — A bet is recorded in one direction only

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-020]
depends_on: [IF-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/grounds.md, srs-dd/tools/srs_cli/read/grounds.py]
tests: []
created: 2026-08-20
```

The register **shall** record which requirements rest on a hypothesis in the bet alone, leaving what a requirement rests on to be computed.

**Rationale.** The same rule `INV-SPEC-020` states for links between requirements, and here it is not a preference but the only available shape:
the subsystem never writes into a requirement file, so the requirement cannot carry its half.
Computing the reverse is what the published model already does for requirements, and the register does it for bets.

### INV-GND-030 — An unclaimed requirement is a reading, not a defect

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [INV-GND-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/grounds.py]
tests: [tests/grounds-rules.sh]
created: 2026-08-20
```

A rule of the grounds layer **shall not** require that a requirement be named by a bet.

**Rationale.** The load-bearing detector of this subsystem is the requirement no hypothesis stands behind.
It is the signal that the product acquired something nobody can say why it has — and every traceability practice that has met this problem destroys the signal by demanding completeness.
Where a link is mandatory it gets invented, and an invented link is worse than an absent one, because it looks like knowledge.
The observation reported from the field is blunt: once every element traces to a goal, the tracing no longer clarifies anything and merely confirms that somebody drew a line.

So the absence is protected rather than forbidden.
What may be asked of an author is a declaration with a reason — one line saying this requirement rests on no hypothesis and why — and the declaration retires itself when a real bet appears.
What may never be asked is the bet.

Verified by inspection, not by test: this forbids a rule from existing, and what a suite can assert is that today's rules do not require a bet, which is a reading of the rule set rather than of behaviour.
The same position `INV-SPEC-010` is in.

### INV-GND-040 — A hypothesis states exactly one claim

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-060]
depends_on: [IF-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/grounds.md]
tests: []
created: 2026-08-20
```

A hypothesis **shall** state exactly one claim about the world.

**Rationale.** `INV-SPEC-060` gives the argument for requirements and it carries over without change: a compound leaves "it holds" undefined.
Here the undefined thing is sharper, because a hypothesis carries a single threshold and a single verdict.
"Studios need time roll-up and will pay for reporting" has one `refuted_if`, and a measurement that settles half of it settles nothing while the record says `supported`.

Held by whoever writes the statement and by whoever reviews it, as the requirement invariant is.
No script can tell a second claim from a list of cases, and no word list will, for the reason `FR-SKILL-120` gives about the qualities no checker reaches.

### CON-SPEC-030 — The tooling does not write git history

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-040]
depends_on: []
refines: []
conflicts_with: []
code: [tools/srs_release.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/grounds.py, tools/srs_init.py, srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/arch.py, tools/srs_cite_eval.py, tools/srs_proc_eval.py, tools/srs_report_eval.py, tools/ci_selftest.sh, srs-dd/tools/srs_cli/read/arch_doc.py, srs-dd/tools/srs_cli/read/view.py, tools/srs_eval_lab.py]
tests: [tests/baseline-smoke.sh, tests/release-smoke.sh]
created: 2026-08-09
```

The framework's commands **shall not** commit, tag, or push; each prepares files and reports what is left to do.

**Rationale.** A command that commits is a command that fails for whoever has no console git set up, and one that silently bypasses the signing and identity their application configures.
Preparing files leaves the history to the tool the project already trusts with it, and makes every command safe to run twice.

Every command is named, not only the two that prepare a release or a baseline.
The temptation to commit belongs to whichever command has just written something — the installer that created a project, the dating command that touched every requirement, the checker that regenerated the matrix — and a constraint listed against two files is a constraint the everyday question "what governs this file" never mentions for the other six.
The engine's `parse.py` is absent because it is a library with no entry point: it is not a command.

### CON-SPEC-040 — What the framework asks of a project's files means the same for every kind of them

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: []
created: 2026-09-25
```

A rule the standard sets for the files that realize or verify a requirement, and what the tooling reports from them, **shall** mean the same whatever those files are — source in any programming language, a document, a diagram, configuration or data — and a tool that reads one kind more closely reproduces that meaning more precisely, never a meaning of its own.

**Rationale.** The framework was meant from the start for any project where agents do the work — code, documents, diagrams, anything someone must answer for — and its first consumer is not written in the language of its tooling; ART-080 states it as a principle, and this is the constraint each rule is read against.
On 2026-09-25 the rule for where an annotation stands was designed around Python's parser, the language every tool here happens to be written in, with every other kind of file served by a window; it would have been precise where the tooling is and approximate where the projects are.
The same leaning is older than that rule: the default `code_extensions` name only programming languages, the default `code_roots` is `src`, the standard never says what `code` and `tests` hold when the files are not code, and a format that takes no comment cannot carry an annotation at all — each is recorded in `specs/91-open-issues.md` as work this constraint asks for.
Inspection, as `FR-SPEC-040` is: whether a rule means the same for a diagram as for a function is read off the rule, and no suite can enumerate the kinds of file it would have to hold for.

### INV-SPEC-070 — A line in markdown breaks where the meaning breaks

```yaml
status: implemented
verification: I
derives_from: [NFR-SPEC-020]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, CONTRIBUTING.md, AGENTS.md, skeleton/AGENTS.md]
tests: []
created: 2026-09-02
```

In markdown this project authors, a generated file aside, a line **shall** break where the meaning breaks and nowhere else.

**Rationale.** It stands on `NFR-SPEC-020`: the specification is stored as markdown a review tool diffs line by line, which is the only reason where a line ends matters at all.
Width is not a meaning.
A break inside a paragraph renders as a space — `srs-dd/tools/srs_cli/read/view_page.py` joins them with `p.replace("\n", " ")` — so a break placed to keep a line short says nothing to any reader and shows up only in `git diff`.
Wrapping is the renderer's work and the terminal's, and neither asks the author to do it in advance.

**Inside a sentence, never.** That is the half a reader can point at: a line that ends mid-sentence was ended by a ruler rather than by the text.
Where the meaning does break — between sentences, between list items, between rows of a table, at the edge of a fenced block — the break is the author's and this rule leaves it alone.
So a paragraph may be one line or one line per sentence, and both are right for the same reason.

**Why it is written down rather than left to taste.** A convention nobody states is a convention every reader infers from how the files look, and each infers a different number.
This repository has the case on record: an agent read a "78-column limit" off the shape of the files, enforced it for a whole session and reported a violation of it as a finding, while `CONTRIBUTING.md` said in the first file it opened that markdown has no limit at all.
What the files look like will always be the loudest rule in the room unless a written one says otherwise.

Generated markdown answers to whatever generates it, not to this — the same line `FR-CI-100` draws around what the tools print, and for the same reason:
where a generated line ends is the generator's business.

**No gate goes with it.** Telling a break placed by meaning from a break placed by width is not decidable from the text: an abbreviation ends a line that is not a sentence, a link runs past any column, a list item continues without ending anything.
A rule enforced by a heuristic that is wrong a tenth of the time teaches its readers to ignore it, so this one is verified by inspection and says so.

### CON-SPEC-010 — The traceability matrix is generated

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CHK-050]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, specs/90-traceability.md]
tests: [tests/spec-check.sh]
created: 2026-08-07
```

The traceability matrix **shall** be produced by the checker and committed as generated output, never edited by hand.

**Rationale.** It is committed so reviewers can read it in a diff, which makes it the one file in the specification with two possible authors — and the gate exists to keep the human one out.

### CON-SPEC-020 — Nothing of the framework travels into a target

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-020]
refines: []
conflicts_with: []
code: [tools/srs_init.py, skeleton]
tests: [tests/installer-smoke.sh]
created: 2026-08-07
```

What the installer copies **shall not** cite a requirement identifier or a decision of this framework, carry an annotation naming one, or name as the project's own a path that exists only in this repository; which area an identifier is in makes no difference.

**Rationale.** ART-070 of the constitution in one sentence: what we ship has to be about their project, not ours.

The harm is not the one first written here.
A leaked identifier was said to fail a stranger's checker undiagnosably; it does not, because a checker reads requirement blocks and annotations and neither is what leaks.
What leaks is a citation in the prose of a procedure — and the areas are the project's to declare, so a target may have an `FR-SKILL-090` of its own.
Then the citation resolves: an agent told "writing a requirement and building it are separate acts (FR-SKILL-090)" looks the number up and reads a requirement of theirs about caching.
Not a dangling reference, a confidently wrong one, in the file whose whole job is to instruct.

So a shipped procedure explains itself instead of citing.
The reason a rule exists belongs in the sentence a stranger reads, not behind a number only this repository can resolve.
What may be cited is what travels with them:
the articles of the constitution they receive, and the sections of `srs-dd/standard.md`, which is the same document in every project.

Cite rather than contain, and whichever area rather than ours.
Both halves of that were read the other way once, by an agent working from this sentence.
The standards that travel carry identifiers inside the record examples that show the format, and a template carries one in a field waiting to be filled; neither asks anybody to look a number up, and a sentence in a procedure does.
Nor does it help to ask whose number it is:
`FR-CORE-020` belongs to no project here, and under the area a fresh install offers first it resolves in the reader's own specification more readily than one of ours ever would.

**Decisions, and paths, since 0.21.0.** A decision's number does the same harm as a requirement's: `ADR-0009` in a shipped comment points at nothing in a project, or at the project's own ninth decision. The installer takes the numbers out of the shipped tooling on the way (`FR-INIT-260`), the procedures and the standards state the reason instead of the number, and the suite scans the installed target for any.
A path is harmful the same way only where it is named as the project's: in a `code` or `tests` field, which the target's own checker refuses when the path is not there, and which the suite's run of it on a fresh install holds. A sentence saying the tooling was copied by the framework's installer, or telling the reader to re-run it from a framework clone, names the framework's file as the framework's, and stays.

### CON-GND-010 — The grounds layer writes nowhere else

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

The grounds layer's commands **shall not** write to any path outside the register.

**Rationale.** The subsystem is optional, and what makes an optional thing safe to decline is that declining it costs nothing and removing it leaves no trace.
A tool that edited requirement files, or a configuration outside its own, would make the register something a project cannot back out of.

It also settles the question the join raised: a bet names a requirement, and the temptation is to have the tool write that name back into the requirement so both ends agree.
It may not.
The requirement half is computed, never stored (`INV-GND-020`), and this is the constraint that keeps it so.

### CON-GND-020 — The dashboard is generated

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/grounds.py, grounds/90-dashboard.md]
tests: [tests/grounds-rules.sh, tests/grounds-check.sh]
created: 2026-08-20
```

The register's dashboard **shall** be produced by the grounds checker from the records and never edited by hand.

**Rationale.** `CON-SPEC-010` makes the same constraint for the traceability matrix, and for the same reason: a summary somebody can edit is a summary that will be edited into agreement with what its author wishes were true.
The readings this dashboard carries — how much of the system stands on refuted ground, how old the confirmations are — are exactly the numbers somebody under pressure would round.

Committed rather than generated on demand, so that a diff shows the readings moving and a gate can compare what is committed against what the records say now.

### CON-GND-030 — Records are authored, never written

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [CON-GND-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/grounds.py]
tests: [tests/grounds-check.sh]
created: 2026-08-20
```

The grounds layer's commands **shall not** modify a record in the register, except to append a measurement to a hypothesis's evidence.

**Rationale.** `CON-GND-010` draws the boundary of the register and says nothing about what happens inside it, which leaves the tool free to edit the entries themselves.
That freedom is one the subsystem must not have.
A hypothesis whose term has run out is reported and left alone, because expiry is not a verdict and a tool that changed the status would be answering a question only a measurement can answer.

The instinct is the framework's own: `FR-VIEW-080` forbids the viewer to modify anything under `specs/`, and the reason carries over unchanged — authored content belongs to whoever authored it, and a tool that improves it is a tool nobody can trust with the rest.

**The one exception, taken on 2026-11-17.** Evidence is appended and never rewritten, and appending it is the single act in this register where a tool is worth having: the row is five cells of data a measurement produced, the verdict is one of two words, and the moment it is written is the moment the hypothesis was won or lost — which is the one moment the register has to be right about. So that append is permitted, and nothing else is: no status, no field, no sentence of what somebody wrote, and no row already in the table, which `FR-GND-200` catches a person for and this forbids the machinery. A new record is still authored rather than written, which is what the title of this constraint says.

The dashboard is not a record.
It is generated output living in the register, governed by `CON-GND-020`, and writing it is the other thing these commands do inside `grounds/`.

### INV-ARCH-010 — An element is recorded in one direction only

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-020]
depends_on: [IF-ARCH-010]
refines: []
conflicts_with: []
code: [srs-dd/arch.md]
tests: []
created: 2026-09-02
```

The architecture layer **shall** record which requirements a part carries in the element alone, leaving what carries a requirement to be computed.

**Rationale.** The same rule `INV-SPEC-020` states for links between requirements, and the register keeps for bets:
a link written on both ends is a link that eventually disagrees with itself, and only one of the two copies is ever updated.
It also keeps the layer optional in the way that matters — a requirement file says nothing about elements, so removing `arch/` removes the layer and leaves the specification exactly as it was.

### INV-ARCH-020 — A path belongs to one part by one rule

```yaml
status: implemented
verification: T
derives_from: [INV-ARCH-010]
depends_on: [IF-ARCH-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-07
```

Wherever the architecture checker resolves a path to the element that carries it, the resolution **shall** be the same one: the element with the most specific claim on the path — the path itself before a directory above it — and no element where two claim it equally.

**Approved and built on 2026-10-07**, the rule read against what the field has already settled rather than chosen here. The module decomposition style of *Documenting Software Architectures* gives a child one parent and no loops; UML owns a named element in at most one namespace and admits a part into at most one whole; C4 makes a component part of one container. The hierarchical reflexion models this layer's conformance check descends from map a concrete entity either directly or "indirectly by way of its closest containing entity" — the most specific claim, which is what this states. Tools that partition by path answer the same way: a Bazel package holds everything beneath its directory "except those which themselves contain a BUILD file", and a dependency-structure matrix seats each atom in one leaf. The opposite convention — the last matching pattern wins, as `CODEOWNERS` and `.gitignore` have it — belongs to a file that is an ordered list of policy, which `arch/00-elements.md` is not: its records are ordered by identifier for a reader, so the order deciding anything was nobody's decision.

**Rationale.** `srs-dd/arch.md` says twice that an end is resolved "by the same rule that decides which part a file belongs to", and the checker has two rules.
One of them, the one the carrier findings and the project's own edges go through, prefers the most specific claim and refuses a tie.
The other, the one that maps every carried Python file to its part, assigns a file once per record that claims it, so the last record in the file wins — which was measured on 2026-10-07: the same two records, a directory and a file inside it, attributed `src/a.py` to the inner part when the outer record came first and to the outer part when the inner one did, and five rules read the code through that map.
Nothing in this repository nests a part inside another, so the two rules agree everywhere today and the disagreement is latent; it becomes a verdict that depends on the order of records the day a project nests, which is the day somebody adopts the layer on a code base where a boundary sits inside a directory.
Written as an invariant and not as a rule of the checker because there is nothing new to report: the claim is that one reading is used everywhere, the shape `INV-SPEC-090` has for the order of identifiers.
A `draft` because it was found by an audit of the layer rather than asked for (Lifecycle, `srs-dd/standard.md`): what it obliges is a change to how five existing rules read the code, and that is the maintainer's to approve.

### CON-ARCH-010 — The architecture layer writes nowhere else

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/tools/srs_cli/read/arch_doc.py]
tests: [tests/arch-rules.sh]
created: 2026-09-02
```

The architecture layer's commands **shall not** write to any path outside the layer.

**Rationale.** What makes an optional thing safe to decline is that declining it costs nothing and removing it leaves no trace.
A tool that edited requirement files, or a configuration outside its own, would make the layer something a project cannot back out of — and this one reads the requirement model precisely so that it never has a reason to write there.

### CON-ARCH-020 — The map is generated

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-ARCH-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/arch-check.sh]
created: 2026-09-02
```

The layer's map **shall** be produced by the architecture checker from the elements and never edited by hand.

**Rationale.** A hand-kept map is a second copy of what the records already say, and the copy that gets edited is never the one that gets read.
Generated, it is also diffable: a committed map that no longer matches what the records produce is a change somebody made without looking at the parts.

### CON-ARCH-030 — A shape is compared with its own part's code

```yaml
status: implemented
verification: T
derives_from: [INV-ARCH-020]
depends_on: [FR-ARCH-780, IF-ARCH-120]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-14
```

The architecture command **shall** compare the symbols a shape names only with what was read from the files the element that shape is inside carries, resolving which element a file belongs to as the rest of the layer does.

**Rationale.** A symbol is a name in a file, and a file belongs to one part by `INV-ARCH-020`; a comparison that pools every name a run read answers a question nobody asked — whether the project declares that name anywhere at all.
Measured on this repository before the narrowing: 44 names were declared in more than one part and `main` in thirteen modules, so a form naming `main` could not be falsified — delete it from the file the form is about and the neighbour's copy answers for it.
A constraint rather than a clause inside each rule, because four rules compare a shape with the code and a fifth will be written later: the one that forgets the clause is the one nobody reads twice.

### CON-ARCH-040 — An absence is concluded only where the code was read whole

```yaml
status: implemented
verification: T
derives_from: [FR-ARCH-710]
depends_on: [CON-ARCH-030, FR-ARCH-980]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/arch.py, srs-dd/arch.md]
tests: [tests/arch-rules.sh]
created: 2026-10-14
```

The architecture command **shall** say a symbol a shape names is absent only where every code file the element that shape is inside carries was read by the checker itself or the project supplied facts about its symbols.

**Rationale.** Every other rule of this layer concludes from what it saw — a dependency read, an entry read, a type read — and `FR-ARCH-710`, the one rule that concludes an absence, may do so because a project supplying facts about its units claims they are complete.
`FR-ARCH-930` lost that condition when the checker learned to read a language itself, and reading a language is completeness per file and not per part: on this repository one part carries thirty-two shell files, and a form naming two of its functions was reported twice for naming what is there.
The facts file is taken as the claim of completeness, as `arch/units.json` is, rather than a list of the files it was produced from: a project with nothing to supply has nothing to write, and a key naming the files a producer read can be added to `IF-ARCH-120` afterwards without breaking a producer, which the reverse order cannot.
A code file and not every carrier, because a part carries a standard, a procedure and a CI template as readily as code, and what counts as code is what the project already declared for the two-way check.

### INV-SPEC-080 — A number widens, and nothing is renamed

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/renumber.py, srs-dd/tools/srs_cli/read/arch.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/read/parse.py, tools/srs_cite_eval.py, tools/srs_init.py]
tests: [tests/checker-rules.sh, tests/grounds-rules.sh, tests/arch-rules.sh, tests/adopt-smoke.sh]
created: 2026-09-20
```

An identifier's number **shall** have three digits or more, written without a leading zero beyond the third, so that the thousandth requirement of an area, the thousandth record of a kind and the thousandth element follow the 999th without any identifier already written changing.

**Rationale.** Three digits were the grammar from the first day and nothing said what happens at the thousandth; the answer that keeps `INV-SPEC-010` is the only one — the number grows in width, forward, and what is written stays as it is.
A fixed fourth digit would rename every published identifier and was refused for that on 2026-08-12; mixed widths were refused the same day for sorting wrongly wherever a tool orders by string, which is the tools' fault and is the next invariant's to fix (ADR-0028).
No leading zero beyond the third digit, so that a number has one spelling: `0100` is not an identifier, `100` and `1000` are.
One rule for every grammar the framework reads — a requirement's, a register record's, an element's — because the three share the tail and would otherwise part at the thousandth.

### INV-SPEC-090 — Identifiers are ordered by their number wherever a tool orders them

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-080]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/parse.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/ops/dates.py, tools/srs_cite_eval.py, srs-dd/tools/srs_cli/read/arch_doc.py, srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/checker-rules.sh, tests/grounds-rules.sh, tests/arch-rules.sh, tests/dates-smoke.sh]
created: 2026-09-20
```

Wherever a tool of the framework orders identifiers — a listing, the matrix, the map, the dashboard, a finding — it **shall** order them by their prefix and then by their number compared as a number, so that `1000` follows `990` and not `100`.

**Rationale.** A number that widens sorts wrongly as a string, which is why mixed widths were refused before anything ordered by number (ADR-0028); the order is the tools' to compute and costs one key function apiece.
Every place a tool orders identifiers is bound, not only the ones a reader sees: a listing is read by a person, the matrix by a review tool, and a finding names "both occurrences" in an order somebody relies on.
The published model carries the identifier as written and no order of its own, so a consumer that orders it as strings is misplacing the number by its own choice, and this invariant does not reach it.

### INV-SKILL-010 — The framework's own counterpart carries what the shipped file carries

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [AGENTS.md, CLAUDE.md, .githooks/pre-commit, tools/srs_init.py, specs/adr/template.md]
tests: [tests/guide-parity.sh]
created: 2026-09-23
```

Where this repository keeps its own counterpart of a file the framework ships — an agent guide, the pre-commit hook — every rule the shipped file states **shall** hold in the counterpart as well, except what concerns a target alone.

**Rationale.** The framework is the first project it is applied to, and its own `AGENTS.md`, `CLAUDE.md` and `.githooks/pre-commit` are its instances of what `skeleton/` and `ci/` hand every target.
Nothing said so.
ADR-0004 recorded the opposite half — the root guides "became free to describe this repository" — and the map of the repository called the shipped guides "target-facing", so a reader took the two for independent files with two audiences, and an agent proposed taking a rule out of the root guide on the ground that a procedure covered it here.
The relation existed only as a habit in the `code` fields, decided afresh for each requirement, and nothing checked it: on 2026-09-23 the root guide lacked the constitution, the rule on the generated matrix, the one on SRS-DD-ART-030, and the lines on `srs-check`, `srs-page`, `srs-baseline` and the procedures being plain markdown; the root `CLAUDE.md` sent only changes to the checker, the viewer and the installer through `srs`; and the hook here did not print the bets a commit touches, although this repository keeps a register.

What rests on it is more than tidiness.
`FR-SKILL-290` and `FR-SKILL-310` run a fresh agent in this repository, with the root guides loaded, and read the result as a measurement of the guides a target gets — true only while each counterpart holds the rules its shipped file states.

The counterpart may say more — ADR-0004 still frees it to describe this repository — and may say it in its own words; what it may not do is lack a rule.
What concerns a target alone is excepted by name in the test, with its reason: a line the installer fills in, a procedure that exists only for a target, such as upgrading from a framework this repository is.
The starter files under `skeleton/specs/`, `skeleton/grounds/` and `skeleton/arch/` are of that kind as a whole: what they state teaches a project that has not started how to fill its first files — "define every word a newcomer would stumble on" — and this repository filled its own long ago, so they are no pair and the test holds none; the audit before baseline 0.20.0 asked, and this is the answer.

A file identical in every project is not a pair at all: it ships from this repository's own tree, as `srs-dd/standard.md` does under ADR-0004, and the decision template joined it when a rule went into the shipped copy that this repository, having none, never saw.
The constitution is not a pair either: its own text says the two copies diverge as either side is amended.

Two instruments hold it, because a rule reaches a guide by two roads.
A requirement naming the shipped file in its `code` field names the counterpart too, which catches a rule on the day it is written; and a list of literal tokens per pair, each found in both files, holds the rules no requirement carries, the ones the constitution and the standard put there.

### INV-SPEC-100 — A code field that claims a set names all of it

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-020]
depends_on: []
refines: []
conflicts_with: []
code: [tests/code-field-sets.sh]
tests: [tests/code-field-sets.sh]
created: 2026-09-25
```

Where a requirement's statement claims a set — every procedure, every Python tool, every command — its `code` field **shall** name every member of that set.

**Rationale.** The checker proves each path in a field exists and never that the field is complete, so an incomplete one stays green forever, and `--code` on a member it leaves out answers as if no rule governed that file.
On 2026-09-25 `CON-SPEC-030`, "the framework's commands shall not commit", left out `tools/ci_selftest.sh`; `FR-SKILL-200` names the procedures that name records, and which those are is now read off their text.
The suite derives each set from the repository and compares both ways; which requirements claim a set is its table, written beside the reason each set is what it is.
The suite is the gate this names as its code, the way `FR-CI-100` names its own: what carries the property is the fields, and the fields are the specification, which no part of the system carries.

### INV-SPEC-110 — A copy of a list another file defines matches it

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-100]
depends_on: []
refines: []
conflicts_with: []
code: [tests/standard-vocabulary.sh]
tests: [tests/standard-vocabulary.sh]
created: 2026-09-25
```

Where one file keeps a list of what another defines — the flags a tool accepts in its usage, an option's choices, the kinds a tool reads, the files a command edits or a guide calls generated, the prose a viewer expects — the copy **shall** match the definition.

**Rationale.** Every list the audits of 2026-09-24 and 25 found behind had this shape: a copy kept by hand in one file of a set another file defines, true on the day it was written and read by nothing afterwards.
The ones that still matched were copies all the same — the viewer's expected prose beside the standard's map, the two installers' `--period` choices beside the register's periods, the citation measurement's map of record kinds, the release procedure's list of what the command edits, the hand-written usage of the four tools that parse their own flags — and a copy that matches today is the one that is behind tomorrow.
The suite holds each to its definition; the tools built on `argparse` are not among them, because their usage is generated from the definition and cannot drift from it.
The suite is the gate this names as its code, as `INV-SPEC-100` does: what carries the property is the pairs of files, not one part of the system.

### INV-SPEC-120 — A path rewritten because a file moved still names that file

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md, CONTRIBUTING.md]
tests: []
created: 2026-10-01
```

Where a file moves, a path already written — in a requirement, a decision, the release notes, a guide — **shall** be rewritten to the new one only where it named the file that moved.

**Rationale.** A move is made once and the paths naming it are rewritten everywhere at once, which is the cheapest way to do it and the only way that misreads what it edits: the spelling of a path is not its meaning.
The move of 0.22.0 rewrote `specs/README.md` to `srs-dd/standard.md` through the decisions, the release notes and `CONTRIBUTING.md`, and in two of them — `ADR-0029` and the notes of 0.19.0 — that path had named a document the project itself wrote, the one adoption sets aside.
`ADR-0029` came out saying that adoption moves the framework's own standard into `specs/archive/`, the reverse of the decision it records, while `FR-INIT-230`, which that decision chose, kept the path it always had; the two then disagreed, and nothing reported it.
The release notes of 0.19.0 came out instructing a reader to `git mv srs-dd/standard.md specs/archive/README-before-srs-dd.md`.
The hazard is in every path a project and the framework can both own, which is what makes the spelling no guide: a sentence written several releases earlier is read by whoever is migrating, and a path that has quietly changed referent is worse than one left stale, because stale reads as history and wrong reads as instruction.

**No gate goes with it.** What a path named when the sentence was written is not in the text: both referents are spelled the same, and only the sentence around them says which was meant.
A script that guessed would be wrong wherever the guess matters, so this is verified by inspection and says so — the same reason `INV-SPEC-070` gives.
It extends `INV-SPEC-010` from the identifier to the path: what is published keeps its meaning, and an edit that preserves the spelling while changing the referent breaks that as surely as reusing a number would.

### INV-SPEC-130 — A page links the pages its caller named

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-050, FR-VIEW-060, FR-ARCH-520, FR-GND-580]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/arch_doc.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh, tests/arch-doc.sh, tests/grounds-rules.sh]
created: 2026-10-06
```

Wherever the framework prints a page `IF-SPEC-050` names, it **shall** carry a link to exactly the pages of that set its caller named.

**Rationale.** The pages are one document set for a reader, and a set whose members do not name each other is three files somebody has to be told about.
The caller names them rather than the page deciding for itself, because only the caller knows which pages it is about to produce: a page that chose its own links from what the repository holds — a `grounds/` directory, an `arch/` one — would promise a sibling nobody printed, and a page printed to stdout cannot even look beside its output to check.
So a link exists on exactly one ground: somebody said that file will be there. Where nothing was named the page carries no links, which is what a hand-run of a single page gets, and `FR-CI-190`'s step names all three because it is the one place that knows the whole set is being produced.
The names come from `IF-SPEC-050` and not from the caller's imagination: a name outside that set is a published URL nobody else writes, and the page would be the only thing pointing at it.

### INV-SKILL-020 — A budget rises before an instruction is cut

```yaml
status: implemented
verification: I
derives_from: [NFR-SKILL-020]
depends_on: []
refines: []
conflicts_with: []
code: [tests/skill-budget.sh, CONTRIBUTING.md]
tests: []
created: 2026-10-11
```

Where a procedure or an agent guide the framework ships must carry an instruction its budget of words has no room for, that budget **shall** be raised, with the reason written beside the number, rather than the room made by cutting an instruction the file already carries.

**Rationale.** The budget is a floor under what the procedures cost, not a design target, and `NFR-SKILL-020` says it "starts where the procedures stand and is lowered as they are shortened".
Nothing said which way to go when the floor is in the way of an instruction, and the expensive answer is the one that looks disciplined: squeeze the new rule in by spending the file's own words.
Measured once, on 2026-10-09: paying for the guide's sixth rule out of `AGENTS.md` itself took out the line that says to read `CONTRIBUTING.md` before reformatting anything, the one that makes the `srs-ignore` exemption unconditional, and the one that says this repository lives by the framework it ships.
All three went back and the number rose from 2 060 to 2 100 instead, which is the act this invariant makes the default rather than a recovery.
Raising is cheap to review and impossible to miss — the number sits in `tests/skill-budget.sh` with its reason above it, and the commit that moves it says why — while a sentence quietly spent to make room is invisible in a diff that also adds a section.

Three ways out of a full budget, and this one is first because the other two are not always available: a rule that belongs in a standard the procedure already tells the reader to open is moved there and pointed at (`FR-SKILL-020`), which is what `FR-ARCH-770` did for `srs-arch`; and a procedure that has genuinely grown slack is rewritten shorter, which is a pass of its own and is where `FR-SKILL-620` puts it.
So the numbers do not only ever rise: they rise while the work is going on and are read back down before a release.

**No gate goes with it.** A suite can see that a number moved and that a file is shorter; it cannot see whether the words that left were an instruction or a restatement of one, which is the whole question.
`FR-SKILL-300` holds the mechanical half — every command, article, file and procedure a list says the file must name is still named — and this is verified by inspection for what that list cannot hold: the sentence around the command that tells the reader to run it, and the reason beside it.

### INV-ARCH-030 — A shape is recorded in one direction only

```yaml
status: implemented
verification: I
derives_from: [INV-SPEC-020]
depends_on: [IF-ARCH-110]
refines: []
conflicts_with: []
code: [srs-dd/arch.md]
tests: []
created: 2026-10-13
```

The architecture layer **shall** record which requirements a shape answers for in the shape alone, leaving what answers for a requirement to be computed.

**Rationale.** The rule `INV-ARCH-010` states for a part, at the grain below it and for the same reason: a link written at both ends eventually disagrees with itself, and only one of the two copies is ever updated.
It is also what keeps the grain optional — nothing in `specs/` mentions a shape, so a project that writes none is described exactly as it was.

### INV-SPEC-140 — A directory a tool chose for its output ignores itself

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-070, FR-SKILL-310]
refines: []
conflicts_with: []
code: [tools/srs_proc_eval.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh, tests/proc-eval-smoke.sh]
created: 2026-10-19
```

Where a tool of the framework writes its output into a directory it chose rather than one its caller named, that directory **shall** carry a `.gitignore` that ignores itself, so that nothing need be added to the project's own.

**Rationale.** The page tool has done this since the page existed — `.srs-site/` carries a `.gitignore` of one line — and nothing in the specification obliged it, so it was one refactor away from being dropped without a test or a reader noticing. The same question arrived on 2026-10-19 from the other end, with the unattended procedure looking for somewhere to keep a file of its own: the cheapest place to put local output is a line in the project's own ignore list, and a framework that asks for one line per artifact asks every project it is installed into to carry a list that grows with its versions.
A directory the tool chose, not a path the caller named: writing an ignore file into a directory somebody asked for by name takes a decision that was theirs, and `srs-dd/tools/srs_view.py` has refused to do it since the default was introduced.
The rule is an invariant rather than a requirement of either tool because it binds whatever writes local output next, and the next such tool is the one that would otherwise ask for the second line.

### INV-SPEC-150 — A project writes every record in one language

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CHK-090]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, .claude/skills/srs/SKILL.md]
tests: [tests/standard-sections.sh]
created: 2026-10-23
```

Every word a project writes in `specs/`, and in `grounds/` and `arch/` where it keeps those layers — a statement, a title, a rationale, a decision, an open question, a baseline note, a register record, an element — **shall** be in the one natural language its lexicon defines, except where it quotes somebody else's words or names what the format or the code fixes: a field name, a status, an identifier, a path, a symbol.

**Rationale.** Nothing obliged it until now, and what looked like the obligation was two requirements that bind the tooling instead: `FR-CHK-090` makes the checker read the words carrying binding force from configuration, `FR-INIT-090` makes the installer ask for them rather than infer a language, and `ADR-0001` keeps the framework's own text English while leaving a specification free of it.
Free of the tooling is not free of the project. The decision that a specification may be written in any language was read as a decision that any one record may be, and a specification half in each language is one no audience can read whole: the maintainer who writes a decision in their own language and the statement it answers for in English has two documents, and a search over the prose finds whichever half the searcher guessed.
The nearest thing to this rule stood outside the specification, in a procedure — `.claude/skills/srs/SKILL.md` says statements, titles and rationales are written in the lexicon of `specs/srs-config.json`, whatever language that file is in.
Three parts of a requirement, and silent about a decision, an open question, a baseline note and the records of either layer; no line of `tests/skill-instructions/srs.txt` holds that sentence, so `FR-SKILL-300` does not keep it either, and it could be shortened away without a check or a reader noticing.

The language is the lexicon's and not a new configuration key. `specs/00-glossary.md` already calls the lexicon the only place a natural language is defined, and a `language` key beside it would be a second source of truth that nothing reconciles — a project could declare one language and bind its requirements with the modal verbs of another.

Both exceptions are in the statement because without them the rule is wrong rather than hard.
A quotation translated stops being a quotation and loses the only thing it was carried for, which is that somebody else said exactly that; and a field name, a status, an identifier and a path are fixed by the format (`IF-SPEC-010`), so a project that translated them would not pass the checker at all.
The framework's own shipped text is outside the subject rather than an exception to it: `srs-dd/`, the procedures and the region of `AGENTS.md` are not records the project writes, and they stay English in a project of any language.

**Inspection, and deliberately not a suite.** Measured on 2026-10-23 over this repository and six projects installed from it: of 379 decision records, one project's 23 are written throughout in a language other than English and the rest are English, with four records elsewhere carrying a phrase of another alphabet — each of them a quotation.
The first pass of that measurement classified those four as foreign records, because it asked whether any letter of the other alphabet was present.
Counting letters the other way round — a share of the whole — gets the rare quotation right and would still convict a record that quotes a paragraph, while missing a sentence of the wrong language in a long English record entirely.
Whether a passage is in the project's language is a judgement over prose, and the instrument that looked mechanical was the one that produced a wrong report.

### INV-SPEC-160 — A decision record is as short as judging it later allows

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, specs/adr/template.md, .claude/skills/srs/SKILL.md, .claude/skills/srs-drive/SKILL.md]
tests: [tests/standard-sections.sh]
created: 2026-10-23
```

A decision **shall** be held to what judging it later needs — the problem it answers, the options, the path taken and why it beat its neighbour, the mechanism where one was chosen, and the consequences — with whatever the requirement, the code or another decision already holds named by its identifier rather than said again.

**Rationale.** Measured on 2026-10-23 over this repository's own 61 records: 743 words on average, 713 at the median, twelve of them over a thousand words and the longest 1 439.
The shortest is 245 words and carries all four of the template's parts — the problem, the options, the outcome and the consequences — so the average is not what the form costs.
What it costs is that the cheapest words available to whoever writes a record at the end of a pass are the ones already written somewhere: the requirement's statement said again, its rationale said again, what the code shows, and the narrative of the attempts the pass made. All of it is true, none of it is what the record is read for, and every line of it stands between the reader and the choice.

Bounded by what may be in it rather than by a number, which is the fork `ADR-0060` settled for the commit message's body: a number is arbitrary, nothing can check it where the record is written, and a record cut to fit a count drops the caveat rather than the narrative, because the caveat is the shortest line in it.
Here a second reason stands behind the first — `FR-SPEC-030` obliges a record whose path was a mechanism to describe its steps, the invariants it keeps and the inputs where it stops working, which is the longest honest passage such a record has, and a word cap would be paid for out of exactly that.
What the bound permits is what `specs/adr/template.md` already asks for, so nothing new is learned to obey it; what it adds is that each of those things is said once, and that whatever has a home elsewhere is reached by its identifier from here.

`ADR-0060` also records what makes a rule like this fail: a rule that asks for brevity is read as asking for the same content in fewer words, and the narrative comes back as a summary.
So the obligation names what the record is held to rather than how long it may be, and the parts it does not name are the ones that go — which is also the whole of the inspection. Read a record paragraph by paragraph and name which of the listed parts each one serves: a paragraph that serves none of them, or that says what the requirement, the code or another decision already holds, is the finding. A word count cannot make that judgement, and a reader makes it in one pass.

### INV-SPEC-170 — A requirement carries the date it was written

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/tools/srs_cli/read/check.py]
tests: [tests/checker-rules.sh]
created: 2026-10-27
```

Every requirement **shall** carry a `created` date.

**Rationale.** The field was optional from the day the format was written, and the only obligation anywhere about it was the recovery: `FR-SPEC-020` dates a whole specification from its own history, run by a person on purpose.
Between an optional field and a command nothing calls, a requirement could be authored and never dated at all — nineteen of this project's own were, and the register set sixteen of those aside as falling in no period, which is how it was noticed.

The date a recovery can write is the one the identifier first carries in the history, which is the day the commit landed rather than the day the requirement was written; the two differ by however long the branch lived, and afterwards nothing tells them apart.
So the date is the author's to write — `FR-SKILL-960` asks that of the authoring procedure — and the field being required is what makes a missing one a refusal instead of something somebody notices a release later.

Required rather than reported as a rule a project can price down: a rule turned off is an optional field under another name, and this field has just been measured at nineteen (`ADR-0073`).
The recovery keeps the job it was written for and gains the migration: a specification written before this rule has undated requirements, each of them now an error, and one command dates the whole of it.

### INV-SPEC-180 — An instruction names the operation, not the tool behind it

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010, FR-INIT-420]
refines: []
conflicts_with: []
code: [srs-dd/guide.md, AGENTS.md, skeleton/AGENTS.md, srs-dd/standard.md, srs-dd/arch.md, srs-dd/grounds.md, srs-dd/method.md, .claude/skills, README.md, CONTRIBUTING.md, docs/install.md, docs/upgrade.md, .githooks/pre-commit, ci/pre-commit, ci/github-workflow.yml, ci/gitlab-ci.yml, .github/workflows/srs.yml]
tests: [tests/instruction-operations.sh]
created: 2026-10-28
```

Where the framework writes an instruction to run a tool the command reaches, it **shall** name the command's operation rather than that tool.

**Rationale.** `FR-DB-010` exists because the entry has to be the cheapest one: over five weeks of measured sessions the entry to a lookup chain was a guess in 60% of the long ones, and the funnel the procedures prescribe was the entry to 3.2% of them.
An instruction that names `srs-dd/tools/srs_view.py --cite` teaches the shape the command was built to replace, and keeps the reader choosing between nine scripts for as long as anybody reads it.
So the saving is not in the command existing; it is in every instruction naming it.

It is an invariant rather than a requirement of the procedures, because it binds everything the framework writes to a reader: the agent guide and the seventeen procedures, the three standards, the documents under `docs/`, the starter pipelines and the hook.
Nothing else makes them say the same thing: the lists in `tests/skill-instructions/` hold each procedure to the commands it names, and before this they were nine paths in seventeen files that nothing compared with the command's own set of operations.

What it does not reach: the framework's own commands that the command does not perform — the installer, the release cutter and the three evaluations, which `FR-DB-020` leaves outside the set because they are not in a target at all. Those are named as themselves.
Nor does it reach the specification: a statement about `srs-dd/tools/srs_cli/read/check.py`, or a `code` field naming it, names a file as its subject and instructs nobody.

### INV-DB-010 — One module of the command writes

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/output.py, ruff.toml]
tests: [tests/lint.sh]
created: 2026-10-30
```

Only one module of the command's package **shall** write to an output stream.

**Rationale.** The reason is the cost of changing how this tooling writes: with the calls spread over the modules, every such change begins by finding them, and a module added later is found by whoever misses it.
One module is also what makes the lint rule enforceable — the rule against printing is lifted for that file and for no other, so a `print` elsewhere is an error rather than a matter of taste.
What this obliges is where text leaves the process, and nothing about what a module may know.
An operation that has to put something in front of the person before its answer exists calls that module; reading this as a rule that an operation may not know what writes produced a published reach, a process-wide attribute and a window around every call, for one operation out of twenty, and `ADR-0095` is where that was reversed.
The lift is what the check reads, because the rule is switched off per file: a second file named there would pass the linter and break this statement, and nothing else would notice.

### INV-DB-020 — No module reads the package above it

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/__init__.py, srs-dd/tools/srs_cli/read/__init__.py, srs-dd/tools/srs_cli/ops/__init__.py]
tests: [tests/engine-imports.sh]
created: 2026-11-02
```

A module of the command's package **shall not** import from a package that encloses it.

**Rationale.** The direction is the whole of it: a module may read a sibling package and a package below it, and never the one it is inside.
What that forbids is the shape this package had — thirteen modules directly in `srs_cli/` and the operations under them, so that twenty-two of the twenty-four files beneath `ops/` reached up into the package they sit in, 41 import statements of them, and `srs_cli/ops/base/`, which exists so that a plugin does not reach upward, reached two levels up itself.
The statement is kept about the direction rather than about the layout, because the layout is one way of satisfying it and the direction is what anybody has to check: the modules are grouped into packages beside `ops/` — the command in `base/`, the readings in `read/` — and `srs_cli/` itself holds nothing a module could import.
What it does not oblige: which package a module belongs to, how many there are, and what a module may know of another. The published type is still named by every operation; it is a sibling now rather than a parent, and that is the only thing this changes about it.
It is checkable because an import is written in the file: the check resolves the package each import names against the package the importing file sits in, and refuses one that is an ancestor.
The grouping chosen is `ADR-0096`. A rule stated as a list of allowed paths would pass the day a fourteenth module was added at the top.
What the check does not read is an import composed at runtime, and nothing needs it to while the enclosing package holds no module: a name assembled for `importlib` resolves to the same nothing a written import would.

### INV-SPEC-190 — A write answers with the record, not the file it wrote into

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-080, FR-SPEC-090]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/arch.py, srs-dd/tools/srs_cli/ops/archive.py, srs-dd/tools/srs_cli/ops/article.py, srs-dd/tools/srs_cli/ops/ask.py, srs-dd/tools/srs_cli/ops/dates.py, srs-dd/tools/srs_cli/ops/decide.py, srs-dd/tools/srs_cli/ops/drop.py, srs-dd/tools/srs_cli/ops/grounds.py, srs-dd/tools/srs_cli/ops/measured.py, srs-dd/tools/srs_cli/ops/new.py, srs-dd/tools/srs_cli/ops/renumber.py, srs-dd/tools/srs_cli/ops/rewrite.py, srs-dd/tools/srs_cli/ops/set.py, srs-dd/tools/srs_cli/ops/setting.py, srs-dd/tools/srs_cli/ops/unmeasured.py]
tests: [tests/set-smoke.sh, tests/new-smoke.sh, tests/dates-smoke.sh]
created: 2026-11-09
```

Where an operation of the framework writes a record, its answer **shall** name that record by its identifier and not the file it was written into.

**Rationale.** A specification read through the tools is addressed by identifier, and which file a record sits in is the tooling's business: an agent given the file reaches for the file, and the next thing it does is edit a block by hand.
The readings stopped handing out the file a record is written in one release ago, and these two answers were what was left — one of them naming the file relative to the project and the other naming it absolutely, from the root of whatever machine ran it, which is the same fact in a louder voice.
What the answer owes its caller is the identifier: for the operation that writes a requirement it is the one thing nothing else knows yet, and for the operation that writes a field it is the address the caller already used, said back.

### INV-SPEC-200 — A finding about a requirement names the requirement

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-190]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/finding-address.sh, tests/arch-rules.sh]
created: 2026-11-09
```

Where the framework reports a finding about a requirement, it **shall** address that requirement by its identifier rather than by the file and line it stands at.

**Rationale.** A specification worked through the tools is addressed by identifier, and a reader handed a file and a line opens the file: the next thing done to the record is an edit by hand, past every rule the operations hold.
Thirty findings of the specification's checker opened with the place, and eleven of those named the identifier after it as well, so the place was the duplicate rather than the address.
Four findings are not about a requirement and keep their file: `FR-CHK-010` reports an identifier that is no identifier, which nothing can be looked up by, and an identifier used twice, where the two occurrences differ by nothing else; `FR-CHK-260` reports a number past the thousand its file holds and a number outside the range its file's name states, where the file is what the finding is about.
After this, nothing the framework prints says which file a record is written in, which is the point and not a casualty: the file is the tooling's business.

### INV-SPEC-210 — An instruction names the operation, not the file to edit

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [AGENTS.md, skeleton/AGENTS.md, srs-dd/guide.md, docs/install.md, .claude/skills]
tests: [tests/guide-parity.sh, tests/skill-instructions.sh]
created: 2026-11-16
```

Where the framework writes an instruction to change a file of the specification, it **shall** name the operation that performs the change rather than the file.

**Rationale.** Eight acts on a specification file had no operation when this was written: a record's prose, a key's removal, a record's deletion with the renumbering that follows it, the row of a suite in the verification document, an open issue, a decision record, a setting other than an area, and a line of the glossary. Every one of them was performed by editing the file, and `INV-SPEC-190` already named what that costs — an agent given the file reaches for the file, and the next thing it does is edit a block by hand.

**It binds the instructions rather than the acts.** The acts are not a list this repository holds, so an obligation over all of them is inspected against nothing; what the framework writes to a reader is a list — the files `INV-SPEC-180` carries in its `code` field — and a suite reads them. The two invariants divide the same ground: that one holds an instruction to the operation's name where it names a tool the command reaches, this one where it names a file to be changed.

Naming a file to read is untouched: the entry to the specification is three documents read by name, and the instruction that sends a reader to them asks for no change.

### INV-SPEC-220 — A file that cannot be written is a refusal, not a failure

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/base/command.py]
tests: [tests/unwritable.sh]
created: 2026-11-16
```

Where an operation that writes a file of the specification cannot open that file, it **shall** refuse the call with the file and the reason named, and nothing written.

**Rationale.** Six operations write a file of the specification — the ones that write a requirement, a field, an area, a date, a baseline row and what a file of checks covers — and one of them guards anything: the baseline reads its log inside a guard and answers "there is no baseline log to write to" with the reason. Every write of all six is unguarded, and a document whose permissions forbid writing was measured giving the file system's own error with a traceback where a refusal was owed.

**One requirement over all six rather than one each.** The failure is the same wherever it happens and so is the answer owed for it, and a guard in one operation out of six is the inconsistency a reader trips over rather than a property they can rely on. The code the refusal exits with is the one `IF-DB-010` publishes for a call that could not run at all, which is what a refusal that changed nothing is.

**Nothing is written because the open is where it fails.** A write opens its file before it truncates anything, so a file the system will not open is a file nothing has touched. One of the six writes in more than one step — it may open a directory of ranges, move a file into it and open a file there before the record is written — and all three of those need the one directory above them, so the first of them is where the failure arrives and the two after it never run.

What this does not oblige: the readings, which open far more files than the writes do and answer for them under their own numbers; and a failure arriving after a file has been opened — a disk with no room — which can leave that file truncated, because that is the point at which a write stops being an open.

### INV-SPEC-230 — An example of a record is written as the format it teaches requires

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010, INV-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/standard.md, srs-dd/grounds.md, srs-dd/arch.md]
tests: [tests/example-shape.sh]
created: 2026-11-19
```

Where a document the framework ships shows an example of a record, that example **shall** be written as the format it teaches requires.

**Rationale.** An example is copied, and a rule is applied: whoever is about to write a record reaches for the nearest thing that looks like one, and the cost of imitating it is nothing while the cost of applying a rule read earlier is attention nobody has at that moment.
So an example that breaks the format teaches the break, and the document stating the rule is where it teaches it hardest.

`FR-DOC-150` says this of one example — the requirement on the landing page, placed in a project and put through the checker — and the argument in its rationale is this one.
What it leaves is everything the checker cannot see: `FR-CHK-110` makes a fenced block opaque on purpose, so no checker has ever read an example of the standards, and the three the framework ships drifted from the format each of them documents.

`INV-SPEC-070` is the part that drifts first, because width is the one rule a writer applies to a line rather than copies from one.
A reader who takes the example at `srs-dd/standard.md` for the shape of a record takes a statement broken in the middle of a sentence for the shape of a statement.

### INV-CI-010 — A check names no fixed place to work

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-CI-030]
refines: []
conflicts_with: []
code: [tests/fixed-places.sh]
tests: [tests/fixed-places.sh]
created: 2026-11-27
```

A source file under this repository's declared test roots **shall** name no path under the system's temporary directory, except as the fallback of `SRS_DD_WORK` where that name is unset.

**Rationale.** `IF-CI-030` hands every check a place of its own and the standard's *Running the checks* says a check writes there and nowhere else, and nothing holds it to that: forty of this repository's checks named a fixed path under the system's temporary directory until they were converted by hand, and the next one written from the shape of an older one would name one again and pass for as long as nothing ran beside it.

The subject is this repository rather than any project, because `ADR-0123` left this framework's own conventions out of what a stranger's checks are held to; for a project that installs the framework the rule stays what the standard says it is, which is advice.

The declared test roots rather than everywhere this repository keeps a file of checks, because the roots are what the engine already reads and where a check written tomorrow lands. `tools/test_lib.sh`, which thirty-five of the checks source, and the three drivers of the evaluations are files of checks by a plain reading of the words and stand outside this on purpose: the code roots that hold them hold the viewer as well, whose comments explain how the other name of that directory resolves, and a rule reaching there would redden an explanation. Those four are held by review, and the narrower subject is the one a reading answers without a judgement about each file it meets.

Over what a file names rather than over what it writes, because what it writes is a property of a run and the text is what a gate can read; `FR-CI-090` already holds the neighbouring half, that a suite leaves this repository alone while it works on a target. The exception is the fallback and not the name, since a check has to keep working when somebody runs it on its own.

A path a check assembles while it runs is invisible to this, and that is accepted: the rule is for the check written from the shape of another one, which is the thing that happens.

### CON-SKILL-010 — A measurement writes into nothing but its own copy

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SKILL-1050]
refines: []
conflicts_with: []
code: [tools/srs_eval_lab.py, tools/srs_proc_eval.py, tools/srs_cite_eval.py, tools/srs_report_eval.py]
tests: [tests/eval-lab.sh]
created: 2026-12-16
```

A command of the framework that measures by running a fresh agent instance **shall not** write into any project but the copy made for that run.

**Rationale.** `FR-SKILL-1050` says where the run happens; this says what the run may not touch, and the two are separate because they are separate verbs and a run given a copy can still reach out of it.
The prohibition is the half that can be held: a suite puts a client on the path that writes a file wherever it is started, runs the measurement, and reads the project it was started from, which must be as it was, and the copy, which must carry the write.
Without it the fence around a measurement is a list of permitted tools, and a list is widened by whoever needs one more.
