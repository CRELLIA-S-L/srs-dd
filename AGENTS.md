# SRS-DD — agent guide for the framework repository

You are in the repository of the SRS-DD framework itself, not a project that uses it: `specs/` describes this framework's own tooling, not an application.

<!-- srs-dd -->
A summary for coding agents; the project follows the SRS-DD standard.
On any conflict, `srs-dd/standard.md` wins — it is the single normative document on the specification.
System behavior is described in `specs/` as numbered requirements with links between them and references to code.

- **Specification rules** — `srs-dd/standard.md`, by section; `srs-dd/spec vocabulary` prints the words a block may use and every setting the project declares.
- **The method's articles** — `srs-dd/method.md` (`SRS-DD-ART-*`), the framework's and the same in every project; the project's own principles are `specs/constitution.md` (`ART-*`). Both apply to every task.
- **Markdown is not wrapped to a width** — a line breaks where the meaning breaks, never inside a sentence; the renderer does the wrapping.
- **Check** — `srs-dd/spec check`.
- **Gate** — `srs-dd/spec gate` runs what the pipeline and the pre-commit hook run: the checkers, then every generated file compared with what git holds.
- **Read** — `srs-dd/spec show <ID>…` for the requirements named, each with its links resolved, in one call rather than one per identifier; `srs-dd/spec show <ID> --bare` for the same records without their rationale and `--linked` to bring the requirements their links name with them; `srs-dd/spec list --code <path>` for the requirements describing a file, `--statements` for what each obliges, `srs-dd/spec list --grep <word>` for the requirements holding a word and the prose beside them, a hit in the prose with its file and line — the search to reach for before one of your own, and it does not read the standard, the matrix, the open issues or the baseline log; `srs-dd/spec areas`, `srs-dd/spec summary`, `srs-dd/spec coverage` and `srs-dd/spec diff <revision>` for the divisions, the whole set, the gaps and what moved since a revision; `srs-dd/spec page --open` for a page a non-engineer reads, `srs-dd/spec graph <path.svg>` for the links as an image, `srs-dd/spec model` for the whole of it as JSON; `.claude/skills/srs-page/SKILL.md` is the procedure around the page. A record is printed as its identifier with its fields under it, and `show`, `list`, `summary`, `coverage` and `diff` take the fields to print in place of their own: `--fields title,status,verification,statement,rationale,decision,derives_from,refines,depends_on,conflicts_with`, `about,superseded_by,settled_by,derived_by,refined_by,required_by,conflicted_by,supersedes,code,tests,exempt,decisions,created`, and `where` for the lines that carry it with `source` for the regions they mark; `--fields=+name` adds one to what that reading prints by default and `--fields=-name` drops one. Every field asked for comes back, and one the record carries nothing for reads `N/A`. Whatever the operation, its output is read whole, never through `head`, `tail` or `grep`: where a record ends moves with the record, and a count that falls short costs a second call.
- **Check a finished change** — `.claude/skills/srs-check/SKILL.md` reads the `verification` method and the `tests` field of every requirement the change touched, and offers exactly those; it runs nothing unasked.
- **Build over several passes** — `.claude/skills/srs-build/SKILL.md` writes what has to exist before the first pass and judges the work against that list, takes one requirement's worth of change per pass with its tests, classifies every failure before touching it, and closes the loop in the same set of edits.
- **Review a finished change** — `.claude/skills/srs-review/SKILL.md` runs the checks the requirements call for, reads the work for what no check reaches, confirms every finding in the file it names before reporting it, and calls the work reviewed only on two consecutive passes that found nothing by different means.
- **Prepare a commit** — `.claude/skills/srs-commit/SKILL.md` hands the change to the review and check procedures, establishes which files the message covers, puts the generated files in the index and names the requirement identifiers the change implements, bare, in a trailing parenthesis; it commits nothing itself.
- **Work the backlog unattended** — `.claude/skills/srs-drive/SKILL.md` states the standing authorisation it runs on, takes one item at a time, treats a decision the method reserves as a block, records every decision taken alone with the alternative it beat, puts a blocked item down with its loop closed, and commits each item it finished unless the maintainer withheld that.
- **Skills** — the procedures in `.claude/skills/*/SKILL.md` are plain markdown; an agent without a skill system reads them directly as workflow guides.
- **Freeze a baseline** — `srs-dd/spec baseline X.Y.Z` writes the row into `specs/92-baselines.md`; the commit that carries it is the baseline, and `.claude/skills/srs-baseline/SKILL.md` is the procedure. Nothing here commits or tags for you.
- **Write a requirement** — `srs-dd/spec new --area <AREA> --type <TYPE>` takes its title, block and prose on the standard input, writes it under that type's next free number there, and answers with the identifier — refusing a block that lacks a field the format requires; `--beside <ID>` instead puts it between that requirement and the next, from the same file.
- **Write a field** — `srs-dd/spec set <ID> <field>=<value>` writes that one field of that one record — a requirement or an open question — found by its identifier rather than by reading the file, and writes the rest of it back as it was; a list field takes its items comma-separated, and a value the format cannot hold is refused.
- **Rewrite what a record says** — `srs-dd/spec rewrite <ID> <PART>` replaces one part of its prose with the text on the standard input: `statement` or `rationale` of a requirement, `statement` or `decision` of a question. The marker opening a rationale or a decision is the operation's, and every other part of the record stays as it was.
- **Delete a record, or give it another number** — `srs-dd/spec drop <ID>` takes a record whole out of its file and `srs-dd/spec renumber <ID> --to <NNN>` moves it to another number, into the file that number belongs in. Both refuse a record any commit of the project carries: a published identifier is immutable and such a record is cancelled instead, `withdrawn` or `superseded` with its successor named.
- **Write an open question** — `srs-dd/spec ask [--about <ID>,…]` takes its title and what is being asked on the standard input, writes it under the next free number no question of the project carries, and answers with the identifier; a question is settled by writing its `status` and `settled_by` and keeps its number, never deleted.
- **Read what is open and what was decided** — `srs-dd/spec questions` lists every question the project holds, the settled ones among them, with the three statuses tallied, and `srs-dd/spec decisions` lists the decision log; both take `--status <word>` and answer a line per record in the form a citation takes, so a line of either is what a report about that record has to carry anyway.
- **Record a decision** — `srs-dd/spec decide --status <word> [--about <ID>,…]` takes its title and the record itself on the standard input, writes it under the next free number of the decision log, and answers with the identifier; the heading, the status as the project words it, the day and the requirements it is about are the head the operation writes, and what the record may hold is the standard's.
- **Move the settled questions out of the way** — `srs-dd/spec archive` moves every question whose status says it was settled into the project's archive, leaving the open ones where they stand and answering with the identifiers it moved; a number it moved stays taken, and an archived question is still read by its identifier.
- **Record what a check covers** — `srs-dd/spec suite <path> --covers <text>` writes that pair into the verification document, replacing the sentence that file already has there, and refuses a path that is no check.
- **Write a term of the glossary** — `srs-dd/spec define <TERM> --means <text>` writes that pair as a row of the glossary's table of terms, replacing the meaning that term already has there and leaving every other row where it stood; the table is found by its shape, so a glossary in any language is written into, and a term or a meaning that would leave half a row is refused.
- **Write a setting** — `srs-dd/spec setting <KEY>=<VALUE>` writes one setting of the project's configuration and leaves every other key as the file held it, opening the file where a project has written none yet; a list takes its items comma-separated, what a rule costs is written under the rule's name as `rules.<rule>=<severity>`, a value the configuration's own reading will not accept is refused in that reading's words, and the areas are declared by `srs-dd/spec areas --add` instead.
- **Date requirements** — `srs-dd/spec dates` writes into each requirement the date its identifier first appeared in the history; `--dry-run` says what it would write. Run on purpose, never by a gate.
- **Grounds register** — `srs-dd/spec grounds` checks it and regenerates `grounds/90-dashboard.md`; `--blast <path>` says what the requirements behind a file stand on, `--html` prints the dashboard as a page, and `srs-dd/spec grounds --cite` names one of its records the way rule 4 below asks; inside `grounds/` the identifier is the name. `.claude/skills/srs-bet/SKILL.md` is the procedure. A measurement is appended by `srs-dd/spec grounds --measured <H-NNN> --value <v> --sample <n> --verdict <supported|refuted> --by <who>`, which is the one write this layer permits: a row is appended and never edited, and what a record says stays its author's. <!-- srs-dd:grounds -->
- **Architecture layer** — `srs-dd/spec arch` checks it against the specification and regenerates `arch/90-map.md`; a part still `proposed` is a design, and `--plan` says what moving to it requires. `srs-dd/spec arch-doc` prints the layer as a document for a person, on request, and `--html` prints it as a page; `srs-dd/spec arch --cite` names an element the way rule 4 below asks, and inside `arch/` the identifier is the name. A part may also say what it is made of inside, as forms in `arch/20-shapes.md`, designed from the obligations the part carries and compared with what that part's own code declares. A record of the layer — a part, a move or a form — is written by `srs-dd/spec arch --add <KIND>`, which takes it on the standard input, gives it the next free number of its kind and puts it in the file the layer keeps that kind in. `.claude/skills/srs-arch/SKILL.md` is the procedure; `srs-arch-harvest` recovers a cut, or the forms inside a part, from a project that has one, and `srs-arch-audit` judges either. <!-- srs-dd:arch -->
- **Publish the pages** — `index.html`, `arch.html` and `grounds.html` side by side (*Published pages*, `srs-dd/standard.md`); `--link` says which others are beside a page, and it links exactly those, so none promises a page nobody rendered.
- **Upgrade the framework** — `srs-dd/spec upgrade` shows the version transition, the upgrade notes and the file list, then asks; `.claude/skills/srs-upgrade/SKILL.md` is the procedure. No framework clone, no address to look up.

## Two ways in

A question about how the system works starts with what this project wrote about itself — `specs/00-glossary.md`, `specs/01-introduction.md`, `specs/02-overview.md`: short, and in the project's own words, which a search over requirement text assumes you already know. Then `srs-dd/spec areas`, then one area, then the requirement, then its code.

A change to behavior starts at the loop below.

## The loop

1. Before changing behavior, find the requirements that describe it: `srs-dd/spec list --code <path/to/file>`, or the tables in `specs/90-traceability.md`. None exist — create one first, with the initial status per the Lifecycle section of `srs-dd/standard.md`.
2. Plans reference requirement IDs, not prose.
3. Implement.
4. Record what you chose: each way the change met a requirement that could have been met another way is a decision — *Workflow* in `srs-dd/standard.md` says what counts — and is written by `srs-dd/spec decide`; when there was none, the report says so.
5. Close the loop: status, `code`, `tests` — in the same set of edits as the code.
6. Run the checker.

## The rules most easily broken

1. Changing behavior — first find or create the requirement, then write the code.
2. `specs/90-traceability.md` is generated by a script; never edit it by hand.
3. Builds, tests, and every other action that SRS-DD-ART-030 of the method reserves run only with the user's explicit confirmation.
4. Naming a record to a person — a requirement or a decision: at its first mention in what the person reads as a whole (a message, a plan, a report), give its title and its status, pasted from the tool, never typed: `srs-dd/spec cite <ID>…` prints `FR-<AREA>-<NNN> — <its own title> (<status>)` and cites a decision by its `ADR-NNNN`. Afterwards the number alone is enough; inside `specs/` the identifier is the name. A line a checker printed is run through `cite` before it is relayed. The rule holds in a table, a list, the steps of a plan and the report of any procedure — add the citation to a template that has no place for it. It is checked at sending: what was pasted is what the tool printed — no bold around it, nothing added inside the brackets. A mention in passing needs it too. A span named as a set — `FR-<AREA>-010` through `FR-<AREA>-090`, a whole area — is one name, not a mention of each member. A commit message and the changelog are the exception and name identifiers bare, in a trailing parenthesis. A number the specification does not carry yet is a proposal, and is marked as one.
5. Reading the code behind a change — take the files from the `code` and `tests` fields of the requirements the change belongs to (`srs-dd/spec list --code <path>` answers from the other end), not from a search over the repository. Go wider where you must, and say where you went.
6. Reporting to a person — write in sentences that follow one another, and keep a list or a table for what the reader has to count or compare. A label with a fragment after it is a note to yourself. A report is not sent inside a code fence, which renders none of it. Say what happened and what follows from it in plain statements: no figure of speech where a plain verb exists, nothing about the work of writing the report, no clause whose only job is to join two of your own thoughts. Read the report once before sending it, delete what the reader cannot act on, and claim no action and no number that a tool result here does not show. Answer what was asked; a subject the task did not ask about goes in one line at the end, or not at all.
7. Saying what the project's files say — read the source in the same message and match the sentence to it before sending, not to what you remember. A count is derived over the current files, a claim that something is nowhere written names what was searched, and a paraphrase is checked against the passage it paraphrases.
8. Putting something to a person for a decision — a sentence for a document, a requirement's text, a step of a plan: the message that asks carries the text as it would be written, quoted in a block where it is long; "as shown above" sends the reader back through the conversation to find it.
9. A rule the conversation settles — where something agreed will bind the work after this task is over and no requirement says it, offer to author the requirement through the project's authoring procedure, `srs-new`, naming what it would oblige and the area it belongs to. Offered, never written: the maintainer decides whether it is written at all.
10. A commit that alters behavior names the requirement identifiers it implements, bare, in a trailing parenthesis — SRS-DD-ART-060 asks the commit or the pull request for them, and the identifiers are the ones the change was planned from.
11. Nothing sensitive goes into the repository (SRS-DD-ART-100) — no credentials, personal data, documents shared in confidence or traces of your machine. Read what is untracked before staging, and name a file that stays local in `.gitignore` before writing it.
12. The procedure the project names for an act is the one used — a general procedure of your own that covers the same act only where the instruction named that one. Where it did, name the project's procedure for that act before following the instruction: the choice is the maintainer's, the naming is not. It is invoked at the moment the act begins — the first step of the work, the report that calls work done, the message of a commit — and not once the act is under way, because by then nothing chose it.
13. A step the procedure asks for and you have not carried out stops you: say so and wait for the answer. Naming the omission and doing the act it precedes in the same message turns a question that blocks into a notice, and leaves the person no turn in which to answer.
<!-- /srs-dd -->

## Installing SRS-DD into a project

Follow `.claude/skills/srs-init/SKILL.md` — plain markdown, no skill system required: fresh initialization, adoption and upgrades, and which decisions are the maintainer's.

```
python3 tools/srs_init.py path/to/project --dry-run
python3 tools/srs_init.py path/to/project [flags]
```

Never run the installer against this repository; it refuses on its own (`is_inside`), but do not rely on that.

## What lives where

| Path | What it is |
|---|---|
| `srs-dd/` | The framework's directory, copied whole into every project and the source here. Under `tools/`: the command's own package `srs_cli/`, grouped into three — `base/` the command itself, `read/` the readings, `ops/` one module per operation — and holding the record shape every checker reads a block through, the specification's checker, the model behind every reading of it, the terminal every reading is projected into, the page it renders as, the upgrade, the register's own checker and its operation, `srs_cli/read/grounds.py` and `srs_cli/ops/grounds.py` (shipped where a project keeps a register), and the architecture layer's checker, its document and their operations, `srs_cli/read/arch.py`, `srs_cli/read/arch_doc.py`, `srs_cli/ops/arch.py` and `srs_cli/ops/arch_doc.py` (shipped where a project keeps an architecture layer). Beside the package `standard.md` (the specification's standard), `grounds.md` and `arch.md` (the layers' standards, shipped with their layer), `method.md` (`SRS-DD-ART-*`), `guide.md` (the region of every `AGENTS.md`), `LICENSE` and the `README.md` that carries the marker |
| `specs/` | This framework's own specification; `specs/constitution.md` holds its own articles (`ART-*`) |
| `skeleton/` | Starters of a project's own files: specification files, `AGENTS.md`/`CLAUDE.md` with the region — this file and the root `CLAUDE.md` are its instances |
| `tools/` | `srs_init.py`, `srs_release.py`, `srs_cite_eval.py`, `srs_proc_eval.py`, `srs_report_eval.py`, `ci_selftest.sh`, `test_lib.sh` (framework-only) |
| `tests/` | The suites this repository's pipeline runs; requirements cite them by path |
| `ci/` | Starters of a project's pipelines and hook — not this repository's own pipeline |
| `.claude/skills/` | Procedures; `srs-init` and `srs-release` are framework-only, the rest ship — `srs-bet` with the register, the three `srs-arch*` with the layer |
| `.github/workflows/srs.yml` | This repository's own pipeline |

## Two rules that protect other people's repositories

1. **Nothing framework-specific goes into `skeleton/` or `srs-dd/` as a path that exists only here.** A requirement of this repository named in a shipped file lands in every project installed afterwards — a hard checker error on a stranger's first install.
2. **Annotate the shipped tooling like anything else — the installer takes the annotations out on the way into a target.** Every tool under `srs-dd/tools/` carries `implements:`/`verifies:` lines — the other half of the two-way check — and `tools/srs_init.py` replaces each as it copies (FR-INIT-180), keeping the line so line numbers match. Never mark such a line `srs-ignore` to quiet something — the exemption is unconditional and `srs-ignore` marks an example, never a claim.

## Working on the framework

This repository is itself an SRS-DD project: a behavior change goes through `specs/` as the loop above states it.

- **Generated files** — `specs/90-traceability.md`, `arch/90-map.md` and `grounds/90-dashboard.md` are written by the checkers; never edit them by hand.
- **Line width** — the rule and its reasons are in `CONTRIBUTING.md` under *Ground rules*; read it before reformatting anything. Where a markdown line may break is INV-SPEC-070; `tests/line-width.sh` refuses a code line wider than 120 columns whose width no string literal accounts for (FR-CI-100).
- **Whether the guides hold for a fresh agent** — `python3 tools/srs_cite_eval.py` scores how a fresh instance names records (FR-SKILL-290); `python3 tools/srs_proc_eval.py` runs the scenarios in `tests/eval/scenarios/` and reports what each added, burned and met (FR-SKILL-310); `python3 tools/srs_report_eval.py` has one instance report and a second judge it against rule 6 (FR-SKILL-580). Run by hand, never a gate.
- **What a procedure may cost** — `tests/skill-budget.sh` holds every procedure and both guides to a budget of words (NFR-SKILL-020); `tests/skill-instructions.sh` holds each procedure to the commands, articles, files and procedures its list says it must name (FR-SKILL-300).
- **Local gate** — `tools/ci_selftest.sh` runs the same suites CI does, and `srs-dd/spec gate` the gate a target's hook runs; `git config core.hooksPath .githooks` wires both into `pre-commit`.
- **Cut a release** — the `srs-release` procedure; it decides no version and no notes on its own.
- **Contribution and release rules** — `CONTRIBUTING.md`.
