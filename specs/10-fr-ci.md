# Functional requirements — ci

The gates: what this repository runs on itself, and the templates a target project gets.

### FR-CI-010 — The matrix is compared, not trusted

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [CON-SPEC-010]
refines: []
conflicts_with: []
code: [ci/gitlab-ci.yml, ci/github-workflow.yml, .github/workflows/srs.yml, srs-dd/tools/srs_cli/ops/gate.py, srs-dd/tools/srs_cli/ops/base/repository.py]
tests: [tests/spec-check.sh, tests/installer-smoke.sh]
created: 2026-08-07
```

The specification gate **shall** regenerate the traceability matrix and fail when the committed copy differs from it.

**Rationale.** The matrix is committed so it can be read and diffed in a review; that is only safe if staleness is a build failure rather than a habit.

It stands on the constraint that the matrix is generated output in the first place: with nothing to regenerate the comparison has no subject.
That link used to run the other way — the constraint pointed here, on the reading that a rule against hand-editing leans on the gate enforcing it — which left this requirement with no outgoing link at all and recorded the same relationship in the opposite direction from the map and the dashboard, whose gates both point at their constraint.
Where a rule is enforced is already written in `code` and `tests`; what the links carry is what a requirement means and why it exists, and both of those run from the gate to the constraint.

### FR-CI-020 — The same gate runs before a commit

```yaml
status: implemented
verification: T
derives_from: [FR-CI-010]
depends_on: []
refines: []
conflicts_with: []
code: [ci/pre-commit, .githooks/pre-commit, tools/ci_selftest.sh, srs-dd/tools/srs_cli/ops/gate.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-07
```

Run before a commit as `srs-dd/spec gate --staged`, the gate **shall** compare every file it regenerates with what is staged, so a stale matrix is caught before it is pushed.

**Rationale.** A gate that only exists in CI teaches people to push and wait;
one that runs on commit is the difference between a habit and a chore.
The comparison is with what is staged because that is what the commit will hold; the hook the installer writes makes the call, through the command rather than the tool behind it (`INV-SPEC-180`), and where the project runs its hooks with something of its own the installer says what to call (`FR-INIT-300`) and the installing procedure adds it there (`FR-SKILL-410`).

### FR-CI-030 — The local self-test runs the real pipeline

```yaml
status: implemented
verification: I
derives_from: [FR-CI-020]
depends_on: [FR-CI-050]
refines: []
conflicts_with: []
code: [tools/ci_selftest.sh]
tests: []
created: 2026-08-07
```

The self-test **shall** run every suite in `tests/` and validate the YAML of the pipeline and of the shipped templates, so that a green pre-commit and a green pipeline mean the same thing.

**Rationale.** The suites are files, not fragments of a CI configuration, so both the runner and the hook execute the same scripts and cannot drift apart.
That holds for what a suite does, not for which suites run: the pipeline lists its suites by hand, and `FR-CI-120` holds that list to the directory.
What is deliberately not run here — publishing the page, reaching the example over the network — verifies nothing about this repository.
The YAML check runs before the suites, because a suite fails routinely on a matrix that has been regenerated but not staged, and a run that stops there must not swallow a broken template; a missing parser costs that check alone rather than turning the whole run into a green tick.

### FR-CI-040 — The rendered specification is published from the default branch

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060, FR-VIEW-310]
refines: []
conflicts_with: []
code: [ci/gitlab-ci.yml, ci/github-workflow.yml, .github/workflows/srs.yml]
tests: []
created: 2026-08-07
```

On the default branch the pipeline **shall** render the specification into a published page, handing the viewer the repository URL at the built revision.

**Rationale.** The audience for a specification includes people who will never clone the repository, and a page whose code links point at a moving branch lies as soon as the branch moves.

This said "with links back to the source" while nothing in area VIEW described them, and so was the only statement in the specification naming a capability the viewer carries under its own flag and its own configuration key.
The links are `FR-VIEW-310`'s now; what the pipeline does is know the revision and pass it, and that is all this sentence claims.

### FR-CI-050 — A target gets a pipeline, not our pipeline

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-020]
refines: []
conflicts_with: []
code: [ci/gitlab-ci.yml, ci/github-workflow.yml, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-08-07
```

The installer **shall** offer starter pipelines for GitHub and GitLab, never this repository's own pipeline configuration.

**Rationale.** Our pipeline tests the framework: smoke-installing into temporary directories would be meaningless noise in somebody else's project.
What is offered is a starter: once written, the pipeline is the project's file, and the installer never writes into it again (`FR-INIT-290`).

### FR-CI-060 — A project that uses the framework is checked as a downstream consumer

```yaml
status: implemented
verification: I
derives_from: [FR-CI-010]
depends_on: []
refines: []
conflicts_with: []
code: [.github/workflows/srs.yml]
tests: []
created: 2026-08-07
```

The pipeline **shall** run the working tree's checkers and viewer against a published project that uses the framework, without letting that result fail the pipeline.

**Rationale.** A consumer is a real target: a change that stops accepting a specification which was valid shows up here rather than in somebody's repository.
The project checked is Crawl Call, a product in development whose specification is worked in every day and keeps both optional layers, so the register's checker and the layer's are asked the question too; until 2026-09-25 it was an example written for the purpose, which could only ever pass what it was written to pass.
Advisory on purpose — an external repository, reachable only over the network, must not be able to block a release.

### FR-CI-090 — A suite working on a target leaves this repository alone

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-020]
refines: []
conflicts_with: []
code: [tests/view-smoke.sh, tests/baseline-smoke.sh, tests/release-smoke.sh, tests/installer-smoke.sh, tests/adopt-smoke.sh, tests/upgrade-smoke.sh, tests/checker-rules.sh, tests/dates-smoke.sh, tests/arch-check.sh, tests/arch-rules.sh, tests/grounds-rules.sh, tests/grounds-check.sh, tools/ci_selftest.sh]
tests: [tests/checker-rules.sh]
created: 2026-08-17
```

While a suite operates on a target it created, it **shall not** alter the git state of the repository it was started from.

**Rationale.** The gate runs the suites from a pre-commit hook, and a hook runs with `GIT_INDEX_FILE` and `GIT_DIR` set to the commit being prepared.
Those are inherited by everything the suites start, so a `git add -A` meant for a throwaway target under `/tmp` writes that target's paths into the index of the commit in progress.
What comes out is a tree naming files this repository does not have, pointing at blobs it never wrote: `git commit` answers "invalid object … Error building trees" and the maintainer is left with an operation that cannot complete and no hint why.

Measured rather than reasoned: with `GIT_INDEX_FILE` set, one run of `tests/view-smoke.sh` adds `specs/10-fr-core.md` and `tests/probe.sh` — the target's placeholder requirement and its fixture — to the index it was handed.

The suites already own their targets: each creates one under `/tmp`, runs `git init` in it, and works there.
The defect is not what they intend but what the environment hands them, which is why nothing in the suites reads wrong and every one of them was affected.

`tests/spec-check.sh` is the exception the statement allows for by naming targets: it has no target and deliberately works on this repository, staging the matrix to compare it against what the checker generates.
Running under the hook's index is what makes that check ask about the commit being prepared rather than the one before it.

`tests/grounds-check.sh` was missing from the field while carrying the same clearing as the rest.
It reads git and never stages, so it could not have caused the failure — but the clearing is the realization, and a field short of one file is green forever: `--code` on that suite answered as though no rule governed it, which is the question asked before anybody edits one.

Held in two halves, and the split is about cost.
Each suite clears the environment it inherited; `tools/ci_selftest.sh` compares the index after every suite it runs, which is free because that is where they already run and is the path a hook actually takes.
A fixture that ran the six suites again to check the same thing was written first and measured: it took the local gate from twelve seconds to thirty-eight, to assert what the gate now asserts on its own.
What remains in `checker-rules.sh` is the mechanism — the leak reproduced with the environment inherited, and stopped with it cleared — which costs no suite runs at all.

### FR-CI-080 — An assertion that something is absent can fail

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-030]
refines: []
conflicts_with: []
code: [tools/test_lib.sh]
tests: [tests/checker-rules.sh]
created: 2026-08-17
```

A suite asserting that something is absent **shall** fail when that thing is present.

**Rationale.** Ten such assertions in this repository could not.
They were written `! grep -q PATTERN file`, and POSIX exempts a command negated with `!` from `set -e`, so the suite walked past whether the pattern was there or not — including the checks that `--up` prints no downward subtree, that a shallow clone offers no baseline picker, and that a refused baseline left no row behind.
Every one of them read as a guard and was a comment.

The same family has bitten twice before.
`grep -qv` inverts per line and succeeds whenever any line differs, which `tests/installer-smoke.sh` carries a note about; and a check that a file merely still exists says nothing about whether an operation rewrote it.
What they share is a shape that looks like an assertion and cannot report.

This is FR-SKILL-160 turned on the harness.
That one binds the audit — count a test as proof only where the edit that would redden it can be named — and says nothing about the suites themselves, where the same question is answered by whether the assertion is capable of failing at all.
A rule about proof that exempts the machinery of proving is a rule with a hole in it.

Stated as behaviour of a suite rather than as "use this helper", because the helper is one way to hold it.
What matters is that the assertion reports;
where the shared function lives, and whether there is one, is the implementation this leaves open.

### FR-CI-070 — Cutting a release is one command

```yaml
status: implemented
verification: T
derives_from: [INV-SPEC-030]
depends_on: [CON-SPEC-030]
refines: []
conflicts_with: []
code: [tools/srs_release.py]
tests: [tests/release-smoke.sh]
created: 2026-08-08
```

When cutting a release, the release command **shall** date the changelog section, bump the framework's version and report what to commit — refusing where the section is missing or already dated, or where the checker reports an error or a warning.

**Rationale.** A release was three files, two tags and an order that had to be remembered, and the order is what went wrong twice.
One command prepares it, and it stops at the release: the baseline is its own act with its own command, because the two are independent and this one used to mint a baseline whether or not the specification had moved.
It writes no prose: the changelog section is written by a person, and its absence is what the command refuses on.
It commits and tags nothing (CON-SPEC-030) — the dated section is what tells it the release was already cut.

A warning stops it, which is where this parts company with the baseline command (FR-SPEC-010).
A baseline records where a project stands, warnings and all; a release hands the tools to somebody else, and every warning is one that project inherits without having been in the room when it was accepted.

It bumps one number, and the statement says whose: the framework's, not the checker's.
What a release versions is the delivery — the tools and the standards one installer writes into a target and one upgrade command refreshes — and the same number is stamped into every file that installer writes, the grounds standard included.
The number lives in `srs-dd/tools/srs_cli/read/parse.py`, the one module every checker reads a record's shape through, and each re-exports it (ADR-0021).
It used to live in the specification checker, which left the grounds checker announcing a version nothing bumped.

### FR-CI-100 — The gate refuses a source line nobody had to write long

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-020]
refines: []
conflicts_with: []
code: [tests/line-width.sh]
tests: [tests/checker-rules.sh]
created: 2026-08-23
```

The local gate **shall** refuse a source line wider than 120 columns whose width does not come from a string literal on it.

**Rationale.** `CONTRIBUTING.md` has said 120 columns in code and none in markdown since before this requirement, and prose is where a rule of this kind goes to be ignored — an agent that never opens the file applies whatever width it inferred from how the files look, which is how markdown got reflowed to a limit the same document explicitly denies.
A rule nothing enforces is a rule read only by whoever already follows it.

The exemption is the hard half and it is why this is not a linter setting.
A line that cannot be split without changing what it produces is left alone whatever its length: a `printf` whose argument is a whole fixture document, a CSS declaration inside a page the viewer emits, a single string literal.
Those are not defects and marking them up is worse than leaving them — a marker inside the CSS would change the bytes the page ships.

So width is measured after the string literals on the line are removed, and a line inside a Python triple-quoted block is skipped entirely, being literal throughout.
That covers the exemption as `CONTRIBUTING.md` lists it and no further: an unsplittable run outside a literal — a long URL in a comment — is refused, and there is no line like that in this repository today.
Widening the rule to recognise one costs a heuristic about what a token is, and the price is paid only when such a line is actually wanted.
What survives is the width somebody chose: a compound command, a long call, a chain of conditions — the cases where splitting costs nothing and changes nothing.
A handful of lines in this repository exceed 120 columns today and the rule clears every one of them; `awk 'length>120'` over the sources the gate reads is the current list, and reading it beats counting it here — a number written down goes stale the next time a fixture is added, and this one already had.
The line the rule caught was a subshell running three commands in a row.

**Which files are sources is the same question asked once more.** A source here is what a person writes and could have written narrower, so the answer follows from the exemption rather than from a file extension.
Python and shell qualify, the hooks included — `ci/pre-commit` carries no `.sh` to say so and ships into every target as one.
YAML qualifies: `ci/*.yml` and the workflow are written by hand, and what makes their lines long is shell embedded in them, which splits like any other shell.

JSON does not, and the reason is worth recording because the rule does fire over it.
Structure in JSON is splittable and thirty areas on one line would be refused; content is not, since JSON has neither continuation nor concatenation, so a long string value is the literal exemption by another name.
What settles it is neither: both JSON files here are written by `tools/srs_init.py`, so a limit over them is a limit on the installer's output, which the paragraph below rules out.
Where JSON does get a width elsewhere it comes from a formatter, and no formatter of this project touches it: `ruff.toml` governs Python under `FR-CI-200` and nothing else, and there is no `.editorconfig` here.

Markdown is not looked at, in this repository or in any target.
A line break inside a paragraph renders as a space — `srs-dd/tools/srs_cli/read/view_page.py` joins them with `p.replace("\n", " ")` — so where a line ends is invisible to every reader and matters only to `git diff`.
Where a markdown line may break at all is INV-SPEC-070's question rather than this rule's: this one refuses a long line of code, and that one refuses a break nobody meant.

**And neither is what the tools print.** The limit governs code.
No rule of this framework states a width for the output of the checkers, the viewer or the installer, and the absence is a decision rather than an oversight.

It was tried the other way.
A requirement was authored saying the installer's output had to fit 120 columns, and building it turned up the size of what that rule actually commits to: most of what the grounds checker can report runs past 120 with an ordinary record, the widest past 230 columns, and the specification checker has a share of its own.
Satisfying it everywhere means breaking a finding into fixed lines inside the source, which is the wrong place for the decision twice over.
Where a line ends then depends on how long the reader's own identifiers and paths happen to be, and it is frozen at authoring time against a terminal nobody has measured.
Wrapping is the terminal's business, and a reader who wants it narrower has `fold`.

Recorded here so the question is not re-derived: an over-long finding is not a defect of this framework, and a suite asserting a width over what a tool prints is asserting something no requirement says.

### FR-CI-110 — The graph image is published beside the page

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-CI-040, FR-VIEW-340]
refines: []
conflicts_with: []
code: [.github/workflows/srs.yml]
tests: []
created: 2026-09-18
```

Where the pipeline publishes the specification as a page, it **shall** publish beside it the graph image of the documentation area, at a fixed name, from the same revision.

**Rationale.** The landing page shows the graph of its own requirements, and a picture kept in the repository is a picture somebody regenerates by hand and nobody does; published by the pipeline that already renders the page, it is as current as the page and costs no step of anyone's.
A fixed name, because the landing page addresses it by URL and a name that moved would leave a broken image on the page every stranger reads first.
The documentation area and not the whole specification, because the picture illustrates the section it sits in — the requirements of the page itself — and a reader who wants more is one click from the page.
The same revision as the page, so that the two agree about what the specification holds.

### FR-CI-120 — The pipeline runs every suite the local gate runs

```yaml
status: implemented
verification: T
derives_from: [FR-CI-030]
depends_on: []
refines: []
conflicts_with: []
code: [.github/workflows/srs.yml]
tests: [tests/pipeline-suites.sh]
created: 2026-09-24
```

The pipeline **shall** run every suite in `tests/` as a step of its own.

**Rationale.** `FR-CI-030` has the local gate run every suite by listing the directory, and its rationale said the two could not drift apart because the suites are files rather than fragments of a CI configuration.
That holds for what a suite does and not for which suites run: the pipeline names its suites one step each, so that a failure carries the suite's name in the summary, and a list written by hand is one a new suite is left out of.
On 2026-09-24 five of twenty-one were missing — `line-width`, `skill-budget`, `skill-instructions`, `cite-eval-smoke` and `proc-eval-smoke`, each added by a commit that did not touch the pipeline, while the local gate picked each up by itself, so nothing told its author there was a second list.
`FR-CI-100` held only on a machine whose hook was wired, and every pull request passed without it.

One step per suite stays, because the name in the summary is worth having; the list is held to the directory by a suite instead, which is itself one of the steps.

### FR-CI-130 — The verification document names every file in `tests/`

```yaml
status: implemented
verification: T
derives_from: [FR-CI-120]
depends_on: []
refines: []
conflicts_with: []
code: [specs/50-verification.md]
tests: [tests/pipeline-suites.sh]
created: 2026-09-24
```

The verification document **shall** name every file in `tests/` in its table of suites, with what it covers.

**Rationale.** `specs/50-verification.md` is where a reader learns what `T` means in this repository, suite by suite, and it listed thirteen and said "All thirteen run in CI" while `tests/` held twenty-two.
It was the third list kept by hand beside the same directory — after the agent guides and the pipeline's steps — to have fallen behind it, and for the same reason: the local gate reads the directory and nothing reads the list.
The suite that holds the pipeline's steps to the directory holds this table too, since both are the same question asked of a different file.
`tests/line-width.sh` is named although it is not a suite, because the table is where a reader looks for what a file in `tests/` is for.

### FR-CI-140 — A dry run of the release command writes nothing

```yaml
status: implemented
verification: T
derives_from: [FR-CI-070]
depends_on: []
refines: []
conflicts_with: []
code: [tools/srs_release.py]
tests: [tests/release-smoke.sh]
created: 2026-09-24
```

Run with `--dry-run`, the release command **shall** write no file, the traceability matrix included.

**Rationale.** The release command ran the checker for its refusal before it looked at `--dry-run`, and the checker rewrites the matrix as a side effect, so a dry run wrote `specs/90-traceability.md` and then printed "Dry run: nothing was written" — seen on 2026-09-24 in this repository's own release, and missed by the suite for the reason `FR-SPEC-060` gives.

### FR-CI-150 — A file a shipped gate compares byte for byte is pinned to LF

```yaml
status: implemented
verification: T
derives_from: [FR-CI-010]
depends_on: []
refines: []
conflicts_with: []
code: [.gitattributes]
tests: [tests/pipeline-suites.sh]
created: 2026-09-24
```

The `.gitattributes` the framework ships **shall** pin to LF endings every file a shipped gate compares byte for byte.

**Rationale.** The gates compare a generated file with what the checker writes now, and a checkout that converted its line endings makes that file stale without anything having changed; the pin existed for the matrix and not for the register's dashboard or the architecture map, which the CI templates compare the same way since those layers shipped.
The list of files is read off the gate itself — the list the gate's own operation compares, and any `git diff --exit-code -- <path>` a template still holds — so a file the gate starts comparing asks for its pin on the day it is written.

### FR-CI-160 — The local gate refuses a suite that leaves bytecode behind

```yaml
status: implemented
verification: I
derives_from: [FR-CI-030]
depends_on: []
refines: []
conflicts_with: []
code: [tools/ci_selftest.sh]
tests: []
created: 2026-09-25
```

After each suite, the local gate **shall** fail where the suite left behind a bytecode directory beside the tooling that was not there before.

**The statement said `tools/__pycache__` until 2026-10-06**, by the audit before the 0.22.0 baseline: the tooling moved to `srs-dd/tools/` in this release and the gate was widened to watch both trees without the statement following it. It now names the directory by what it is rather than where it was, and the gate takes each tree on its own — a cache standing in one before the suite ran no longer covers for the other — and says which directory it found.

**Rationale.** A suite that imports a tool to read its tuples writes that tool's bytecode beside it unless it says not to, and `CONTRIBUTING.md` asked it of every tool that imports another and of no suite.
On 2026-09-25 five of them did it — `docs-content`, `guide-parity`, `proc-eval-smoke`, `standard-rules` and `upgrade-smoke` — and the tree carried the files until somebody looked.
Checked around each suite rather than once, so the message names the one that did; a directory already there before the suite is not charged to it, so a cache an editor left does not turn the gate red.
Inspection, as `FR-CI-030` is: the gate is the thing that runs the suites, and a suite asserting the gate would run it from inside itself.

### FR-CI-170 — The gate refuses code that does not say whose it is

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-020, FR-INIT-280]
refines: []
conflicts_with: []
code: [tests/notice.sh]
tests: [tests/notice.sh]
created: 2026-09-30
```

The local gate **shall** refuse a file of code this repository keeps — a tool, a suite, its own pipeline and hook, the starters under `ci/` aside — that does not carry a notice naming who holds the framework's copyright and the licence it is distributed under.

**The dependency on `FR-INIT-280` was drawn on 2026-10-06**, by the audit before the 0.22.0 baseline: the rationale below named it twice and no field did, so a change to which shipped files carry the notice did not reach the gate that refuses them.

**Rationale.** The licence covers the repository from its root, and a file lifted from it on its own carries nothing of that: the notice has to be in the file.
Written as a rule for contributors it would hold until the first file somebody forgot, so it is a gate, as the width of a line is (`FR-CI-100`) — over the same files, the code a person writes here, markdown aside.
The tools that ship are also what the installer copies (`FR-INIT-280`); a notice refused here is one no project goes without.
The starters under `ci/` are left out: they become the project's hook and pipeline (`FR-INIT-290`) and carry no notice of ours, as `FR-INIT-280` says.

### FR-CI-180 — The hook and pipeline starters run one gate, shipped as a tool

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-INIT-270, FR-CI-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/gate.py, ci/pre-commit, .githooks/pre-commit, ci/github-workflow.yml, ci/gitlab-ci.yml, tools/srs_init.py]
tests: [tests/installer-smoke.sh]
created: 2026-09-30
```

The hook and pipeline starters the installer writes **shall** run the gate through one tool shipped with the tooling, holding none of its steps themselves.

**Rationale.** The gate's steps were written three times — in the hook and in each CI template — and those files may be the project's own, refreshed only with `--force` (`FR-INIT-060`), so every change to the gate reached a project only through an upgrade note asking somebody to edit the file by hand.
As a tool it is refreshed with the rest (`FR-INIT-270`), and the hook and the pipeline run the same steps by construction.
The hook and the pipelines are the project's files, shared with every other check it runs, so the installer writes them once as starters and never again (`FR-INIT-290`); what they hold of ours is a call, and the notice of whose the gate is travels in the tool (`FR-INIT-280`).

### FR-CI-190 — The pages of the layers the project keeps are published beside the specification

```yaml
status: implemented
verification: I
derives_from: [FR-CI-040]
depends_on: [IF-SPEC-050, FR-ARCH-520, FR-GND-580]
refines: []
conflicts_with: []
code: [ci/github-workflow.yml, ci/gitlab-ci.yml, .github/workflows/srs.yml]
tests: []
created: 2026-10-06
```

Where the pipeline publishes the specification as a page, it **shall** publish beside it the page of every layer the project keeps, from the same revision.

**Rationale.** The same revision for the reason `FR-CI-110` gives of the graph image: two pages rendered from different commits disagree about the system they describe, and nothing on either says so.
Every layer the project keeps rather than a fixed pair, because both layers are optional (`FR-ARCH-120` and `FR-GND-280` say so of theirs) and a step that rendered a page for a layer nobody installed would fail the run it was added to help.
Verified by inspection for the reason `FR-CI-040` gives: no suite here runs a pipeline.

### FR-CI-200 — The gate refuses Python the project's lint rules reject

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-030]
refines: []
conflicts_with: []
code: [ruff.toml, tests/lint.sh]
tests: [tests/lint.sh]
created: 2026-10-27
```

The local gate **shall** refuse Python that fails the lint rules the project declares.

**Rationale.** Four of the five corrections the maintainer had to make while the engine was being written — a base class no version of Python has needed since 2, `os.path` where `pathlib` exists, `%` formatting, an annotation that was not a type — are what a linter decides without being asked, and the fifth was a design the tests now hold.
A rule read only by whoever already follows it is `FR-CI-100`'s lesson, charged again.
The rules are declared in `ruff.toml` and the suite names the paths they govern, which is two decisions rather than one: measured on 2026-10-26, the whole set over the seventeen tools written before the rules gives about 1 300 findings, 787 of them `%` formatting that is the house idiom of every one of them, so the scope is the engine's own package and the executable, by directory, and a module added to the engine is covered without the suite being edited. Widening it over the older tools is a price somebody has to choose to pay.
Which rules, and the four it leaves out, are in `ruff.toml` beside each other: width belongs to `FR-CI-100`, whose exemption for string literals no linter expresses; printing is what the command does; and the docstrings of this project are written in the indicative, as everything else here is.
The linter is optional, as the self-test's YAML parser is: a contributor without it loses this check and nothing else, and the pipeline installs it pinned, because a rule set selected as a whole grows with the tool and a release of it would otherwise fail a commit that changed nothing.

### FR-CI-210 — The gate runs the tooling on the lowest Python the project supports

```yaml
status: implemented
verification: T
derives_from: [NFR-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [tests/floor.sh]
tests: [tests/floor.sh]
created: 2026-10-27
```

The local gate **shall** run every Python tool of this repository on the lowest version of Python the project supports.

**Rationale.** `NFR-SPEC-010` has claimed Python 3.9 since the first release and its method is inspection, so nothing ever ran a tool on 3.9: the pipeline installed 3.12 in all three of its jobs, and a construction that arrived in 3.10 would ship and fail in somebody's repository rather than here.
The engine made that concrete — `dict | None` in an annotation is a runtime error on 3.9 unless the module opens with `from __future__ import annotations`, which is one line nobody would miss in review.
Two readings, because they fail differently: the sources are parsed, which catches syntax newer than the floor in a tool no run imports, and the engine is imported and asked for an answer, which catches what only shows when the code runs.
The interpreter is optional as the self-test's YAML parser is: a contributor is not made to install one, `uv` is used where it is there because it fetches an interpreter without touching the system's, and the pipeline installs the floor beside the version it runs on.

### FR-CI-220 — The gate exercises the engine through its own objects

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-030]
refines: []
conflicts_with: []
code: [tests/engine.sh, tests/engine]
tests: [tests/engine.sh, tests/engine/conftest.py]
created: 2026-10-27
```

The local gate **shall** exercise the engine through its own objects and not only through its command line.

**Rationale.** The engine answers with values — a command performs a call and returns an answer, a register returns its problems, an operation returns what it produced — and asserting any of that through a command line means grepping printed text for it.
Measured while the first pass was being built: three failures of the shell suite reported nothing but a status of 1, and each one took a run under `bash -x` to place; the first case written at the level of the objects named the argument, the line and the reason in one screen.
The shell suite stays and is the other half: it starts the executable, copies the payload, places broken modules in the directory and asks what a shell sees. What is tested here is what has no shell in it.
The thirty-three suites written before this are not moved. They install the framework into real repositories and compare files byte for byte, which is shell-shaped work that already holds, and sixteen thousand lines of it buy nothing by being rewritten.

### FR-CI-230 — The gate refuses a suite that passes without saying so

```yaml
status: implemented
verification: I
derives_from: [FR-CI-030]
depends_on: []
refines: []
conflicts_with: []
code: [tools/ci_selftest.sh]
tests: []
created: 2026-10-27
```

After each suite, the local gate **shall** fail where a suite that exited 0 did not end its output with a line beginning with that suite's own name.

**Rationale.** A suite that prints nothing on success looks exactly like a suite whose filter matched nothing, and the reader of a green run has no way to tell the two apart — the same illusion `FR-CI-080` found in an assertion that could not fail.
On 2026-10-26 three suites were silent — `baseline-smoke`, `cli-smoke`, `release-smoke` — and three more spoke only in the words of the tool they call, so a reader of `lint`, `engine` and `spec-check` learned that ruff, pytest and the checker had run and not what the suite had established.
The other twenty-eight already ended with such a line, which is why this is written as a rule rather than as a convention somebody remembers.
Checked around each suite rather than once, as `FR-CI-160` is, so the message names the one that said nothing; and the line's name is compared, not its content, because what a suite proved is not something a gate can read.

**Built on 2026-10-28**, and it caught four on the first run: the adoption smoke ended with a message from the installer it had just asked to refuse, and the three measurements' smokes each ended in the voice of the command they drive — `cite-eval`, `proc-eval`, `report-eval` — which is a name a reader cannot tell from the suite's.
There is no suite of its own because the gate is what this is about: a suite that checked it would have to be run by the gate it was checking.

### FR-CI-240 — A project's checks run several at a time

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-SPEC-190]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/checks.py, srs-dd/tools/srs_cli/ops/base/covers.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/ops/setting.py]
tests: [tests/checks-smoke.sh]
created: 2026-11-27
```

The command **shall** run every check this project's verification
document names, as many at a time as the project declares — as many as
the machine can run at once where it declares none — and past the first
one that failed.

**Rationale.** The whole set of this repository's checks measured 7 min 01 s of wall clock at 94% of one core on a fourteen-core machine, each check waiting for the one before it; the longest single check is 57 s, so the set is bound by being serialised and not by anything in it. The registry is the verification document because that is the one list of its own checks every project keeps, written there by `FR-SPEC-190`: a directory would answer only for a project whose checks are all files in one place. The subject is the command rather than this repository's own runner, so the capability installs and upgrades with the engine instead of staying with the framework. Past the first failure rather than at it, because a batch already running has paid for the rest of itself and stopping early buys none of it back.

### FR-CI-250 — A run of the checks leaves the project as it found it

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-240, IF-CI-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/checks.py, srs-dd/tools/srs_cli/ops/base/repository.py]
tests: [tests/checks-smoke.sh]
created: 2026-11-30
```

Where a run of the checks left the project's files other than it found them, the command **shall** name what changed and end as a failure; the project's files are those under its root, less whatever the project itself declares is not its content.

**Rationale.** *Running the checks* states three rules of writing a check and says
that nothing in the engine holds them. `INV-CI-010` made the first
mechanical for this repository's own checks alone; the third — a check
does not write into the repository it is checking — was held by nothing
anywhere. Measured on 2026-11-30: a whole run of this repository's 61
checks leaves all 400 files it counts as its own byte for byte and the
git index unmoved, so this is green the day it lands and what it catches
is a regression rather than a standing fault.

Over the run and not over each check. At any width above one the before
and after of fourteen checks overlap, so a change cannot be attributed
to the check that made it, and attributing it anyway would name the
check whose turn came second — which is the thing a guard of this kind
exists to prevent. The reading is of the run at every width, a declared
one of one included: the paths it names are what a reader has, and
taking a reading around each check where nothing overlaps is not built.

Over what the files hold rather than when they were touched. The
specification's checker rewrites the traceability matrix wherever it
finds no error, so a check that runs it writes the same bytes back, and
a comparison by timestamp would redden every run of this repository's
own set.

What the project counts as its own, and not every path under its root.
Measured on 2026-11-30, on a real project in another language with the
framework installed from scratch and its one check written as its owner
writes it — build the package, run its tests: the check passed and the
reading named 753 changed paths, every one of them under the directory
that project's own first rule excludes. A project that compiles inside
its working tree meets this on its first call and stays red until it
rebuilds from nothing on every run, which is minutes where it had
seconds; and compiling inside the working tree is the default of Swift,
of Rust, of node and of every Python cache. So the reading asks the
project what it counts as its own and leaves the rest alone. It costs
one question: on that project 3265 of its 3397 paths are left out, the
question answers in 0.03s and spares 0.74s of reading, twice a run.

The declaration is read by asking git rather than by reading the file it
is usually written in, because git reads it the way the project's own
tools do: a declaration in a subdirectory governs what stands under it,
and a later pattern negates an earlier one.

Only a rule the project itself wrote. Git answers from every rule it
has, and for a project standing inside a repository it does not own that
includes that repository's — measured on 2026-12-01, a project installed
under a tree whose one rule was `*.md` had its own introduction rewritten
by a check and the run passed naming nothing. So each answer is asked for
together with the file its rule was written in, and counts only where
that file stands inside the project: not the tree around it, and not a
file outside the work tree altogether, which is one person's machine and
would make the answer turn on who ran it.

A path the project's own rules match and the project holds all the same
is not left out — git answers for a path in its index that it is not
excluded, and a path staged and never committed is in its index — so a
project keeping a generated file of its own under a pattern of its own
keeps that file in this reading.

A project outside git and a project git cannot be asked about declare
nothing, and every path under the root is read, which is the reading as
it stood before the question was asked: the answer this cannot get is
the strict answer and never the permissive one. A path whose name no
encoding carries goes the same way for itself alone — handed over
altered, it comes back unnamed and is read as the project's own, while
the paths beside it are answered for as they would have been.

Two things it does not reach. A check that stages: `git add` leaves
every file as it was and moves the index alone, which this does not
read — the subject is the command and a project need not be in git, so
that half stays with whatever gate a project runs, as `FR-CI-090` holds
it here. And a file changed and put back stands unchanged in both
readings.

### FR-CI-260 — A check that passes without saying so is reported, not failed

```yaml
status: implemented
verification: T
derives_from: [FR-CI-230]
depends_on: [FR-CI-240]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/checks.py]
tests: [tests/checks-smoke.sh]
created: 2026-11-30
```

Where a check it ran ended on nothing to report without closing its output with a line that begins with its own name, the command **shall** say so and leave the run passing.

**Rationale.** A check that exits 0 and says nothing looks exactly like one whose filter matched nothing, and the reader of a green run cannot tell the two apart. `FR-CI-230` holds this repository's own gate to it as a failure, and it caught four on the first run it made — each of them ending in the voice of a command it drove rather than its own.

Said and not failed, because the rule is universal and the mechanism is a convention. What it is for holds for any project; what it compares — a line beginning with the check's own name — is a way of writing a check that nobody outside this repository agreed to, and a stranger whose checks end otherwise would find them refused by an upgrade. A warning imposes nothing and tells a project something true about its own set, which is how this project gave a cost to the warning on a decision naming requirements: measured over seven repositories first, priced afterwards.

The name is the check's file without its extension, which is what the gate compares; the command knows the check by the path its verification document registered, so the comparison is over that path's last part.

The weaker form that needs no convention — a check that ends on nothing to report and prints nothing at all — was read against what the rule has actually caught and rejected: all four of those cases printed another command's name, so a rule about silence would have caught none of them.

### FR-CI-270 — The gate refuses a file that points outside this repository

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-CI-020]
refines: []
conflicts_with: []
code: [tests/points-outside.sh]
tests: [tests/checker-rules.sh]
created: 2026-12-03
```

The local gate **shall** refuse a file this repository keeps that names a
web address this repository has not declared as one of its own, or an
absolute path into a home directory.

**Rationale.** This repository is published, and a measurement taken over
somebody's project does not give the framework the right to name it or to
write down where it sits. `CON-SPEC-020` is the mirror and keeps ours out
of theirs; `ART-070` of the constitution states the principle for the
payload and `ART-080` for the languages, and an article binds without
being checked. This is the half a check can hold.

Two cases and one obligation. By *How to phrase* they are separable — an
address and a path could each be refused while the other was not, and a
reader would not be able to tell — which is the compound tell. They stay
one requirement under the exception that section names: what a reader
relies on is that these are all the ways a file here can point outside,
and splitting the set would destroy that claim. A third way found later
joins this statement rather than starting a third requirement.

What this does not reach is said rather than left implied: a project's
bare name, with no address and no path, is not detectable, because a
check refusing it would have to write down what it forbids. The only
mechanical form is an allow-list of proper nouns, whose noise costs more
than the case is worth, and that half stays a rule nobody automates.

The declaration is this repository's own and does not ship: the addresses
it allows are ours, and a target receiving that list would be held to a
stranger's. Measured on 2026-12-03 over the tracked files: about twenty
distinct address prefixes in four groups — this repository's own, the
project the landing page names as the framework's user, the deliberate
placeholders the suites and the documents use, and infrastructure — so the
list is about eight entries and holds only what is permitted. One absolute
home path, itself a placeholder. The check is clean on the day it is
written, which is what makes a new hit a finding rather than noise.

`FR-DOC-190` is the other direction of the same question: it holds a
relative link to a file that exists, and this holds an absolute one to
something that should not be named at all.

### FR-CI-280 — A runner hands each check a standard input already at its end

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-CI-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/checks.py, tools/ci_selftest.sh]
tests: [tests/checks-smoke.sh]
created: 2026-12-08
```

A runner of a project's checks **shall** hand each check it starts a standard input that is already at its end.

**Rationale.** A check that reads the stream it was handed is a check that waits where the stream stays open, and a run with one in it stops without failing: one such call stood nineteen hours and forty-five minutes.
Handed a stream already at its end, the same check fails in milliseconds and names itself, which is the difference between a red run and a run nobody can read.

At its end rather than closed: a closed descriptor is the first of the three `IF-DB-060` refuses, and what a runner owes a check is a stream it can read and find nothing in — `/dev/null`, which is what both runners hand over.

### FR-CI-290 — The gate checks a layer kept without a configuration, and says the configuration is missing

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-GND-370, FR-ARCH-170, FR-CI-180]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/gate.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/installer-smoke.sh]
created: 2026-12-21
```

Where a project keeps a layer's directory beside its specification and carries that layer's checker, the gate **shall** run that checker and compare the file it generates whether or not the layer's configuration file is there, and where it is not, say without failing that the directory is kept and the configuration is missing.

**Rationale.** The gate decided that a project keeps a layer by the configuration file, and every reading of a layer decides it by the directory, with the format's own fallbacks in force where no file was written. The two disagreed about one state — a directory with no configuration — and there the gate stopped guarding the layer without a word: measured on a project installed with the architecture layer, deleting `arch/arch-config.json` left `srs-dd/spec arch` checking the layer as before and the gate neither running it nor comparing the map. Said rather than refused, because a layer on the fallbacks is a layer the format permits; and said at all, because a configuration that went missing is more often an accident than a choice. A directory of that name in a project carrying no checker for it is not a layer, and the gate says nothing of it.
