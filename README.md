# SRS-DD — spec-driven development on a real SRS

**An agent writes a week of code in an afternoon.
Six weeks later nobody can say whether the behaviour it added was ever asked for.**
SRS-DD makes that question answerable by a script: every change that alters behaviour names the numbered requirement it closes, and the build fails when it does not.

In plain terms: a numbered list of what the system must do lives in the repository next to the code, every requirement on it says which files realize it and which tests prove it, and a script refuses a build where the two sides disagree — for Cursor, Codex, Claude Code, Copilot, any agent that reads a Markdown guide, and for the people reviewing what they wrote.

Built for repositories written with agents — source code in any programming language, but equally documents, diagrams or anything else an agent produces and somebody must answer for — and it refuses the usual price for that.
What agents get is not a prompt file with a nice name — it is a real software requirements specification: **ISO/IEC/IEEE 29148** structure and attributes, **EARS** statement patterns, immutable identifiers, a lifecycle, a generated traceability matrix, **MADR** decision records.
What people get is the same thing, in plain Markdown that diffs line by line in a review, and one self-contained page for whoever will never clone the repository.

`Python ≥ 3.9` · standard library only · plain Markdown · code in any language, documents, diagrams · a specification in any human language · no server, no database, no service · MIT

Try it on your own repository without writing a byte into it:

```
git clone --depth 1 https://github.com/CRELLIA-S-L/srs-dd.git /tmp/srs-dd
python3 /tmp/srs-dd/tools/srs_init.py path/to/your-project --dry-run
```

The dry run prints the exact list of what would be created; drop the flag to install, and [Install](#install) says what the installer asks.
Handing this to an agent instead? The procedure it needs is one file, `.claude/skills/srs-init/SKILL.md`, and [Handing this to an agent](#handing-this-to-an-agent) has its URL and what to tell it.

This repository is its own example: [`specs/`](specs/) describes the checker, the viewer and the installer as numbered requirements, and the pipeline publishes them as [a page](https://crellia-s-l.github.io/srs-dd/).
For what the standard does to a real product, see [Crawl Call: Chomp Company](https://github.com/CRELLIA-S-L/crawl-call) — very nearly the classic snake game, dressed up as a cartoon: two teams of little bots play at war across a toy-box arena, and the snake weaves between them, growing as it goes, on iPhone and Mac.
It adopted the framework in the commit that first wrote its concept down, and keeps everything the framework offers: requirements for every part of the game from the snake to its release, the decisions behind them, a register of the hypotheses they rest on, and an architecture layer naming which part carries what.

## What breaks without it

Agents sharpened three old problems until they became daily ones.

- **Behaviour arrives that nobody asked for.**
  An agent fixing one thing adds another on the way past.
  It is plausible, it is tested, and it is in the diff — and nothing in the repository records whether it was wanted.
- **Intent lives where it cannot be checked.**
  In an issue tracker, in a chat log, in the head of whoever ran the prompt.
  When the code and the intent disagree, working out which one is wrong becomes archaeology.
- **Every question costs a full read.**
  "What does this file affect", "why is this here", "what breaks if I change it" — each answered by searching the whole codebase, again, by a person or by an agent burning tokens on it.

A specification with identifiers turns all three into lookups.
Plans cite `FR-CORE-020`.
Diffs carry the requirement they close.
Drift between the spec and the code becomes a build error rather than a discovery.

## What it looks like

[![The requirements of this page and everything they restate, drawn as the specification's graph](https://crellia-s-l.github.io/srs-dd/readme-graph.svg)](https://crellia-s-l.github.io/srs-dd/)

Every box is a requirement, coloured by its status; every line is a link — what derives from what, what depends on what.
The right-hand lane is this page's own requirements — the ones that say what each section must contain and what holds it to the repository — reaching into every other area they restate.
The picture is drawn by the pipeline from the specification at every deploy, so it is never older than the page; click it for the live page — search, filters, the coverage gaps, the whole graph of every requirement, and any two baselines compared.

## A requirement, and what the tooling does with it

A requirement is a heading, a small YAML block, one statement, and the reason it exists:

````markdown
### FR-CORE-020 — Autosave on loss of focus

```yaml
status: implemented
verification: T
derives_from: [FR-CORE-010]
code: [src/editor.py]
tests: [tests/test_editor.py]
created: 2026-02-10
```

When the editor window loses focus, the system **shall** persist the open
document.

**Rationale.** Users close laptops mid-sentence; an explicit save step is
the most common source of lost work reports.
````

`srs-dd/spec check` regenerates `specs/90-traceability.md` — requirement → code → verification, in both directions — and fails on a dangling link, a status of `implemented` without code paths, a path that does not exist, a cycle in the derivation or the dependency graph, or an annotation naming a requirement that was never written.
Softer drift is a warning: a file a requirement names that does not name it back, a requirement verified by test that lists none, a requirement no link touches.
`--strict` turns warnings into failures too.

`srs-dd/spec page` writes one self-contained page: search, filters, a status dashboard, the coverage gaps, a graph of every kind of link that you can narrow to one requirement's surroundings, pan, zoom and pull apart, and a comparison of any two frozen baselines.
No CDN, no network, opens straight from `file://`.
Where a project keeps the optional layers, the same holds for their two pages — `srs-dd/spec arch-doc --html` draws the architecture, dependency diagram and all, and `srs-dd/spec grounds --html` prints the grounds dashboard.
The three are published side by side under fixed names, each linking the others, and the pipeline starters do it for whichever layers you keep.

## What you get back

- **Finding what a change touches stops depending on the size of the system.**
  `srs-dd/spec list --code src/app.py` names the requirements that describe that file; `srs-dd/spec show FR-CORE-020` resolves one of them in both directions — what it derives from, and what breaks if it changes.
  Neither is a search across the codebase.
  The work becomes proportional to the neighbourhood of the change rather than to the size of the project, which is where the time and the tokens of every fix, every review and every "why is this here" actually go.
- **Traceability is enforced, not agreed on.**
  The matrix is a committed artifact; CI regenerates it and compares byte-for-byte, so a stale one is a red build rather than a habit.
- **A listed test counts as proof only if it could fail.**
  The `srs-audit` procedure derives cases from the statement's own EARS parts, builds a decision table where conditions combine, and refuses to call a case covered until it can name the change to the code that would turn that test red.
- **Already have code and no spec?**
  `srs-harvest` reads it area by area and proposes draft requirements in batches you approve, never writing a status or inventing a test that does not exist.
- **An architecture you can be wrong about in public.**
  Declare the order your parts stand in, who may reach what, what a part may not import, and the units you deploy.
  The checker reads the code, and whatever facts you supply about what runs, and reports where the description and the thing have come apart — including the case where it could compare nothing at all.
- **Agent-agnostic, and optional.**
  `AGENTS.md` is read natively by Cursor, Codex, Gemini CLI and Copilot; the skills are plain Markdown any agent can follow; a team working entirely by hand loses nothing.

## What it costs in tokens

A specification an agent reads costs context on every request and saves the reading it replaces, and both halves are measurable.
Measured on this repository on 2026-11-20: nine tasks a maintainer gives an agent — read what describes a file before changing it, check a finished change, audit for drift, author a requirement, record a decision, read what a requirement stands on, read the architecture, settle an open question, recover a requirement from code — each put to a fresh agent instance three times, twenty-seven runs on each side.

| Per run | With the framework | Without it |
|---|---|---|
| Requests to the model | 7.4 | 7.9 |
| Context of the first request | 39,954 | 29,511 |
| Context the run added | 28,419 | 50,089 |
| Tokens burned | 422,496 | 475,785 |
| — of them cache reads | 383,166 | 418,208 |
| — of them cache writes | 39,009 | 57,430 |
| — of them output | 305 | 130 |
| Fresh-input equivalents | 88,620 | 114,275 |

The framework's documents cost about ten thousand four hundred tokens of context on every request, and the run they guide adds twenty-two thousand fewer, so the same nine tasks cost 29% more in weighted tokens and 6% more requests to the model without them.
The saving is not uniform.
Checking a finished change costs nearly three times as much without the procedure that derives what to run from the requirements the change touched.
Reading what describes a file before changing it is a third cheaper without the framework, for the reason that makes that number worthless on its own: with no specification there is nothing to read, and the run answers from the code instead.

### How it was measured

`tools/srs_proc_eval.py` puts each scenario in `tests/eval/scenarios/` to a fresh agent instance with a fixed tool allowance and keeps the client's own usage records; it ships in this repository, so the numbers can be retaken on any account.
A request to the model is one assistant response, counted once however many content blocks it carried.
The context of the first request is what the client sent before anything was read, what the run added is the last request's context minus the first, and what was burned is the four parts the client reports — cache read, cache write, fresh input, output — which are not interchangeable: nine tenths of the burned figure is cache reads, charged at a tenth of a fresh one, and fresh input is what is left of it — under twenty tokens a run, because after the first request the context is served from cache.
Fresh-input equivalents weigh those four at the published price ratios — a cache read a tenth, a cache write 1.25, an output token five — and are the column to compare.

The control arm is the same nine tasks against the same code, in a clone of this repository with the specification, the layers, the procedures and the framework's own documents removed, and with the prompts rewritten to ask the same question without naming a procedure.
The command and its engine stay in the clone, with nothing left for them to read.
Both arms ran through the same client with its default model, so the model is held constant.

What the numbers do not establish: the outcome was scored on one side only — the scenario checks are written against the procedures, and the framework arm met 169 checks of 171 — so this is cost at an outcome nobody proved equal.
Nine scenarios at three runs each leave the per-scenario figures noisy; the aggregate is twenty-seven runs a side.
A procedure that grows between releases moves these figures, and the day above is what says whether they are current.

## Why the thing exists, not only what it does

A specification records what the system must do.
It does not record why anyone thought those were the right things to build — that reasoning lives in rationale prose, which no rule checks.
Delete a requirement's rationale and a strict run reports nothing at all.

The **grounds register** is the optional sibling of `specs/` where that reasoning goes, and it is the largest area this framework specifies itself in.
It holds three kinds of ground, and one record that joins them to the specification.

- A **hypothesis** is a claim about the world that could turn out false — who needs the thing, what they will pay for, what they do today instead.
  It carries a bounded population, a threshold that says what would refute it, a term, and an owner who answers for measuring it.
- An **ideology** says what the product is for, and a **frame** says what it will not do for anyone whatever the measurements say.
  Neither is measured;
  both are the ground no number touches.
- A **bet** stakes a requirement on a hypothesis.
  It is a record of its own, so a requirement file carries no register field at all and a project can decline the whole layer and lose nothing.

What that buys is one thing: **when an assumption is refuted, everything built on it becomes visible where the code is** — not years later, by whoever wonders what a feature was for.
`srs-dd/spec grounds` reports a hypothesis past its term, one built on and never measured, a verdict that does not follow from its own threshold, a threshold moved after the first measurement, evidence deleted.
The pre-commit hook says which bets the files in your commit are standing on.
The dashboard states how old the confirmed core is, what each frame has refused, and which requirements rest on no hypothesis at all — because a requirement nobody can say why the product has is the signal this layer exists to protect, and demanding a bet for every one of them would destroy it.

The **architecture layer** is the other optional sibling, and it answers the other question a specification does not: not what the system must do, but what it is made of.
This repository keeps one on itself — thirteen parts, an order declared over them, eight forms inside one of them, and the page published beside the specification's own.

- A **part** has a responsibility in one sentence, the files that are it, what it leans on, how it is reached from outside, and the requirements it carries — written by hand or derived from the files it owns.
  A part may sit inside another, and a file belongs to the innermost part that claims it, by one rule used everywhere.
- A **form** is what one part is made of below its files: the types it holds, the operations anything of it answers to, the state it owns alone, and the forms it is composed of.
  It is designed from the obligations its part carries rather than read off the code, so a form can be written, closed against those obligations and read by everybody before a line of its code exists — and where a part holds one form, every obligation it carries has to be answered by some form inside it.
  Nothing obliges a part to hold a form: the grain is adopted a part at a time.
- The project sets **policy over the parts**, and the checker holds the code to it: an order of levels, where a dependency running upward is a finding; a pair that must not exist; a module a part may not import; and an allow-list — only these parts may reach that one — which otherwise takes one prohibition per part in the system.
- A **unit** is what gets deployed or run as one piece.
  It is a name the parts claim, so one unit may hold many parts and one part may ship as two, and what a unit holds is computed rather than written down.
  What the project knows about its units — which exist, what talks to what, when that was read and from where — goes in one small file the project produces itself, from deployment descriptors that may live in another repository, from its pipeline, from traces, or by hand.

What that buys is one thing in three directions: **the description is held against something that can contradict it.**
`srs-dd/spec arch` reports a file the specification claims and no part owns, a requirement built and belonging to no part, a part that answers to nothing, a dependency the code has and the model does not declare, a circle, a part entered by a name its own interface does not state, and every policy above.
Where facts about the units are supplied it reports a unit that is not there, one nobody wrote down, and a link no part's dependencies account for.
Where those facts are older than their own stated life it uses none of them and says so, because a run that compared nothing must not read like one that found nothing.
Where a part says what it is made of inside, it reports an obligation no form answers for, a form that answers for nothing, one piece of state two forms own, forms holding each other in a circle, a symbol a form names that nothing declares, a type no form claims, a form entered past the operations it states, and a design the code has already caught up with.
The layer also prints itself as a document for a person — the parts, the drawing of the dependencies, the units, and where every claim came from.

**When not to keep the layer.** Where the parts are obvious and few — a single script, a library with one public module, a service whose whole structure fits in the first paragraph of its README.
There the description is a second copy of the file tree, and a description that adds nothing teaches every reader that the directory is decoration.
The question is not "could we list our parts" but "is there a boundary somebody could cross without noticing".

**When not to keep a register.** Where the basis of the work is fixed outside the project and does not move — avionics, a protocol implementation, a compliance obligation, a component whose contract is somebody else's specification.
There the requirement tree already carries everything, the hypotheses would be invented to fill the file, and a register of invented entries teaches every reader that the register is decoration.
The question is not "could we write hypotheses down" but "will anybody measure them".

## Install

<!-- canonical-url: keep in sync with the block below -->

```
git clone https://github.com/CRELLIA-S-L/srs-dd.git
python3 srs-dd/tools/srs_init.py path/to/your-project
```

It asks for the project name, requirement areas, code and test roots, source extensions, a CI template, the lexicon, whether to keep a grounds register — and if you keep one, the period its dashboard counts arrivals by — and whether to keep an architecture layer.
Then it lays out `specs/`, writes the config, generates a placeholder requirement and runs the checker in your repository.
`--defaults` answers everything; `--dry-run` writes nothing and prints the exact created / refreshed / skipped list first.

**Already have an SRS?** The installer detects it and switches to adopt mode:
your spec is validated against the proposed configuration *before* anything is touched, and on failure the target is left byte-identical, but for a crashed earlier run's temporary copy of the checker, which is removed.
Your requirements are never modified, and a README of your own under `specs/` stays where it is: the standard lives in `srs-dd/`, beside your specification, not inside it.
Where its requirements carry no `created` dates, you are offered `srs-dd/spec dates`, which fills each one from the commit that introduced the identifier rather than from today.

**Already run a pre-commit hook?** It is never displaced — the installer says so instead of advising the `core.hooksPath` switch that would silently disable it.

Details, modes, exit codes and the manual path: [docs/install.md](docs/install.md).
Upgrades: [docs/upgrade.md](docs/upgrade.md).

## Handing this to an agent

Point a coding agent at this repository and it can install the framework itself.
The procedure is `.claude/skills/srs-init/SKILL.md` — plain Markdown, no skill system required:

<!-- canonical-url: the published entry point; see CONTRIBUTING.md -->

```
https://raw.githubusercontent.com/CRELLIA-S-L/srs-dd/main/.claude/skills/srs-init/SKILL.md
```

Clone rather than fetch that one file: the installer copies the skeleton, the skills and the CI templates out of the clone.
Nothing beyond `git` and `python3` is needed.

```
rm -rf /tmp/srs-dd    # so a second attempt does not trip over the clone
git clone --depth 1 https://github.com/CRELLIA-S-L/srs-dd.git /tmp/srs-dd
python3 /tmp/srs-dd/tools/srs_init.py path/to/project --dry-run
python3 /tmp/srs-dd/tools/srs_init.py path/to/project [flags]
```

Add `--branch vX.Y.Z` to the clone to pin a release.
The installer detects the mode itself — fresh, adopt or upgrade — and an agent running it unattended decides by the exit code; the modes, the codes and what each asks of the agent are in [docs/agents.md](docs/agents.md).

**Three things are not the agent's to decide alone**, and the skill stops for each: the **requirement areas** — the middle segment of every identifier, and identifiers are immutable — the **lexicon**, which words carry which binding force, and the **line width** your code already follows, which the agent looks for where you state it and shows before passing it on.
The agent proposes; the maintainer confirms; nothing is invented where nothing is found.

### What you then tell the agent to do

After the install these procedures sit in `.claude/skills/` inside your own project, as Markdown.
Ask for them by name, or describe the task and let the agent pick.

| Say this | The agent does this |
|---|---|
| "add a requirement for X" | `srs-new` — a dialog that settles type, area, number, EARS phrasing, verification method and links, judges the statement against what no checker reaches, asks what the requirement stands on where you keep a register, and stops at the written requirement. Building it is a separate task. |
| any change to behaviour | `srs` — the everyday loop: name the requirements the change belongs to *before* the code, create one where none exists, re-read their statements as the loop closes, fill `code` and `tests` with real paths. |
| "we have code and no spec" | `srs-harvest` — reads the code area by area, proposes `draft` requirements in batches you approve first, invents no tests. |
| "what should I run after this" | `srs-check` — names the checks the touched requirements actually call for: the checker, the tests those requirements list, and what a person must look at where the method is not a test. It offers; it never runs a suite unasked. |
| work beginning, whatever it produces | `srs-build` — writes what has to exist before the first pass and judges the work against that list rather than against whichever checks went green, one requirement per pass with its tests, every failure classified before it is touched, the loop closed as it goes. |
| "review this, it is finished" | `srs-review` — runs the checks the requirements call for, reads the work for what no check reaches, confirms every finding in the file it names before reporting it, and calls the work reviewed only on two consecutive passes that found nothing by different means. |
| "get this ready to commit" | `srs-commit` — hands the change to `srs-review` and `srs-check` first, establishes whether the message covers the staged set or everything, puts the generated files the gate compares into the index, reads the diff and the untracked files, and writes the message with the identifiers the change implements. It prepares; you commit. |
| "audit the spec against the code" | `srs-audit` — semantic drift, test adequacy, and the links requirements do not carry. Read-only: it reports which side looks wrong and never picks one. |
| "freeze the spec" | `srs-baseline` — shows what changed since the last baseline, offers an audit of what the diff touches, settles the version with you, writes the row. |
| "show me the spec" | `srs-page` — renders the self-contained page and opens it. |
| "why do we do X" / a measurement came in | `srs-bet` — the grounds register: write a hypothesis, stake a requirement on it, record a measurement, settle what happens when one is refuted. |
| "what is this system made of" / a change moved files between parts | `srs-arch` — the architecture layer: name the parts, say what each carries, declare what depends on what, design what a part is made of inside, and read the disagreements the checker computes between that description, the specification and the code. |
| "is our architecture any good" / "should this part be split" | `srs-arch-audit` — reads the cut against the specification, the code, what it costs and what it stands on, and ends every finding in an act. |
| "we have the code and no architecture" | `srs-arch-harvest` — recovers the parts from the code and from whatever the project already says about itself, in batches you approve. |
| "build what you can without me" | `srs-drive` — works the backlog while you are away: states the standing authorisation it runs on and runs nothing outside it, takes one item at a time, treats a decision the method reserves for you as a block rather than a judgement call, records every decision it took alone with the alternative it beat, puts a blocked item down with its loop closed rather than guessing past you, and commits each item it finished unless you withheld that. |
| "update SRS-DD" | `srs-upgrade` — fetches the framework this project came from, shows the upgrade before it happens, rewrites `srs-dd/` and the procedures, and nothing of yours. |

Four rules bind every one of them, and they are why an agent with these is safer than an agent without: **it proposes, you approve** — no status is flipped and no batch is written without you; **it never runs builds or tests unasked**; **it reports what follows, not what it noticed** — an observation with no consequence is dropped rather than handed to you as homework; and **it stops where it skipped a step** — a step the procedure asks for and it did not take is a question put to you, not a line in the report on the way past.

More: [docs/agents.md](docs/agents.md).

## The loop

Every task that changes behaviour goes through the same five steps:

1. **Requirement before code.**
   If a task changes behaviour it has a requirement — otherwise there is no way to tell when it is finished.
2. **Plans reference numbers.**
   `FR-DATA-050`, not "fix the storage layer".
3. **Code.**
4. **Close the loop.**
   Status to `implemented`, `code` and `tests` filled with real paths, in the same set of edits as the code.
5. **Check.**
   `srs-dd/spec check`, locally and in CI.

What a linter cannot check — behaviour over implementation, verifiability, unambiguity — is still binding; those rules live in `srs-dd/standard.md`, and the `srs-audit` skill covers the semantic side.

## Reading the specification

```
srs-dd/spec show <ID>…                           the requirements named, links resolved, in one call
srs-dd/spec show <ID>… --bare                    the same without the rationale, which is two thirds of it
srs-dd/spec show <ID>… --linked                  and with the requirements its links name, bare as well
srs-dd/spec list --code src/app.py               which requirements describe a file
srs-dd/spec list --code src/app.py --statements  the same, with what each obliges — to choose by
srs-dd/spec show <ID> --fields status,code       which fields of each record to print; =+name adds, =-name drops
srs-dd/spec show FR-CORE-020 --where             where it is realized, by line; --source instead prints the code
srs-dd/spec show FR-CORE-010 --tree              what derives from it
srs-dd/spec coverage                             no tests, code outside the spec, …
srs-dd/spec cite <ID>…                           how to name it to a person; an ADR-NNNN too
srs-dd/spec vocabulary                           the words a block may use, from the checker
srs-dd/spec diff 0.14.0                          working tree against a baseline
srs-dd/spec model                                the model, for your own tooling
srs-dd/spec page                                 a page for people who do not grep
srs-dd/spec graph graph.svg --area DOC --around  one area and what it links to, as an image
```

The viewer never writes to `specs/` and never gates anything.
Where a project keeps a register, `srs-dd/spec grounds --blast <path>` answers the other question: what the requirements describing that file are standing on.
Each layer's checker cites its own records in the same form — `srs-dd/spec arch --cite E-NNN…`, `srs-dd/spec grounds --cite H-NNN…` — because the viewer reads the specification and nothing else.
The architecture layer answers four more questions with its own commands.
`srs-dd/spec arch --drivers` ranks the requirements a cut should form around — `--drivers E-NNN` the obligations of one part, which is what a form inside it is designed against — `--draft` proposes a cut from the files no part carries, `--plan` says what moving to a designed part or form requires, and `--price parts|areas|proposed` says what a cut costs in links inside it, leaving it and arriving.
`srs-dd/spec arch-doc` prints the whole layer as a document, and `--html` as a page beside the specification's own.

## Where things are

| Path | What it is |
|---|---|
| `srs-dd/` | The framework's directory, copied whole into your project and rewritten by every upgrade. Under `tools/`: the command's own package `srs_cli/`, grouped into three — `base/` the command itself, `read/` the readings, `ops/` one module per operation — and holding the record shape every checker reads a block through, the specification's checker, the model behind every reading of it, the terminal every reading is projected into, the page it renders as, the upgrade, the register's own checker and its operation, `srs_cli/read/grounds.py` and `srs_cli/ops/grounds.py` (yours if you keep a register), and the architecture layer's checker, its document and their operations, `srs_cli/read/arch.py`, `srs_cli/read/arch_doc.py`, `srs_cli/ops/arch.py` and `srs_cli/ops/arch_doc.py` (yours if you keep an architecture layer). Beside the package `standard.md` — the standard: markup rules, identifier scheme, lifecycle, annotations, baselines, configuration — `grounds.md` and `arch.md` for the layers, `method.md` with the articles every project is bound to (`SRS-DD-ART-*`), `guide.md` — the region of every `AGENTS.md` — and the licence |
| `specs/` | This framework's own specification — it uses itself. Also `91-open-issues.md` (questions nobody has settled), `92-baselines.md` (the frozen milestones) and `adr/` (the decisions) |
| `skeleton/` | What the installer copies into your project |
| `grounds/` | This framework's own grounds register: the hypotheses under its requirements, and the standard for them |
| `arch/` | This framework's own architecture layer: which parts it is cut into, what each one carries, and the standard for them |
| `tools/` | `srs_init.py`, `srs_release.py`, `srs_cite_eval.py`, `srs_proc_eval.py`, `srs_report_eval.py`, `srs_eval_lab.py`, `ci_selftest.sh`, `test_lib.sh` (stay here) |
| `.claude/skills/` | `srs`, `srs-new`, `srs-audit`, `srs-harvest`, `srs-upgrade`, `srs-baseline`, `srs-check`, `srs-page`, `srs-commit`, `srs-build`, `srs-review`, `srs-drive`, `srs-bet` (with the register), `srs-arch`, `srs-arch-harvest` and `srs-arch-audit` (with the layer), and `srs-init`, `srs-release` (framework-only) |
| `tests/` | The suites this repository runs on itself; its requirements cite them by path |
| `ci/` | CI templates and a pre-commit hook for target projects |
| `ruff.toml` | The lint rules the engine is written against; `tests/lint.sh` names the paths they govern |
| `.github/`, `.githooks/` | This repository's own pipeline and the hook that runs the same suites before a commit; targets get the templates in `ci/` instead |
| `docs/` | [install](docs/install.md) · [upgrade](docs/upgrade.md) · [agents](docs/agents.md) · [any human language](docs/multilingual.md) |
| `AGENTS.md`, `CLAUDE.md` | This repository's own agent guides — the framework is itself an SRS-DD project, and these are what an agent working on it reads first |
| `CONTRIBUTING.md`, `CHANGELOG.md`, `LICENSE` | Framework governance, versioning and the MIT licence |
