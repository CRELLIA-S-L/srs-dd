# Non-functional requirements

`NFR-*` — what the tooling costs to run and to depend on.

### NFR-SPEC-010 — Nothing to install

```yaml
status: implemented
verification: I
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_check.py, srs-dd/tools/srs_cli/parse.py, srs-dd/tools/srs_grounds.py, srs-dd/tools/srs_cli/dates.py, srs-dd/tools/srs_view.py, srs-dd/tools/srs_view_model.py, srs-dd/tools/srs_view_page.py, tools/srs_init.py, srs-dd/tools/srs_cli/baseline.py, tools/srs_release.py, srs-dd/tools/srs_upgrade.py, srs-dd/tools/srs_arch.py, tools/srs_cite_eval.py, tools/srs_proc_eval.py, tools/srs_report_eval.py, srs-dd/tools/srs_gate.py, srs-dd/tools/srs_arch_doc.py]
tests: []
created: 2026-08-07
```

Every Python tool in this repository **shall** run on Python 3.9 or newer using only the standard library.

**Rationale.** The framework is adopted by projects written in every language; a dependency would drag a package manager, a lockfile and a supply-chain question into repositories that have no Python of their own.

"Python tool" rather than "tool", because `tools/ci_selftest.sh` is one of the tools and runs on no Python at all — the sentence bound it to a version of an interpreter it never starts.
The scope is what it always meant, and saying so settles the question it left open: whether the next tool may be written in shell.
It may, and what binds it then is ART-040, which forbids a new dependency without an ADR whatever the language.
The one dependency the shell script has is optional and argued where it lives (FR-CI-030): a missing YAML parser costs that check and nothing else.

Every tool listed, not the three that existed when this was written.
The statement quantifies over all of them and the field named half, so an agent asking what governs `srs-dd/tools/srs_baseline.py` — the first step of the everyday loop — was told about baselines and git history and never about this.
A field that answers "where is it realized" with half the answer is worse than one that answers nothing: the reader stops looking.

### NFR-SPEC-020 — Plain text all the way down

```yaml
status: implemented
verification: I
derives_from: [NFR-SPEC-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/standard.md]
tests: []
created: 2026-08-07
```

The specification **shall** be stored as markdown files that a review tool diffs line by line, with no database and no build step between the author and the file.

**Rationale.** Requirements survive the tool that made them only if they are readable without it — this one included.

### NFR-VIEW-010 — The page stays readable at scale

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_view_page.py]
tests: []
created: 2026-08-07
```

Where the graph exceeds the node limit the page can lay out, the viewer **shall** state on the page what was left out rather than truncating silently.

**Rationale.** A graph that quietly drops nodes is worse than no graph: it looks complete.

### NFR-CHK-010 — Validation stays under a second at 500 requirements

```yaml
status: implemented
verification: A
derives_from: []
depends_on: [FR-CI-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_check.py]
tests: []
created: 2026-08-07
```

The checker **shall** validate a specification of 500 requirements in under one second, interpreter startup included.

**Rationale.** The gate is only respected while it is instant; the moment it is worth waiting for, it gets skipped.
The measurements are logged in `50-verification.md` — the latest leaves better than an order of magnitude of headroom for growth and slower machines.
The number lives there and not here, because a figure copied into a rationale is a figure nobody retakes.

### NFR-SKILL-010 — A procedure needs no skill system

```yaml
status: implemented
verification: I
derives_from: [NFR-SPEC-020]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills, AGENTS.md, skeleton/AGENTS.md]
tests: []
created: 2026-09-18
```

Every procedure the framework ships **shall** be a plain markdown file that an agent without a skill system, or a person, can follow as written.

**Rationale.** The procedures live under `.claude/skills/` because one agent reads that directory natively, and nothing in them depends on it: the agent guide names them by path, the landing page hands the installation procedure to any agent as a raw URL, and a team working by hand reads the same file.
It was the landing page's claim — "the skills are plain Markdown any agent can follow; a team working entirely by hand loses nothing" — and no requirement's, which `FR-DOC-060` made visible: a benefit on the page has to be a requirement's behaviour, and this one was not.
It stands on `NFR-SPEC-020` for the same reason the specification does: a procedure survives the tool that reads it only if it is readable without it.

### NFR-SKILL-020 — A procedure fits a budget

```yaml
status: implemented
verification: T
derives_from: [NFR-SKILL-010]
depends_on: []
refines: []
conflicts_with: []
code: [.claude/skills, AGENTS.md, skeleton/AGENTS.md]
tests: [tests/skill-budget.sh]
created: 2026-09-19
```

Every procedure the framework ships, and each agent guide it ships, **shall** stay within a stated budget of words — the file itself, and the file together with what it tells the reader to open before its first step — and the suite fails on the one that exceeds either.

**Rationale.** A procedure is read by a person once and by an agent at every invocation, and what it costs is paid in tokens each time and is invisible from inside the file.
Measured on 2026-09-19 over the twelve shipped procedures: `srs` was 2 902 words and `srs-bet` 2 362, and each told the reader to open a standard first — 3 299 and 5 143 words — before its first step; the guide `AGENTS.md`, read by every session whether or not a procedure is invoked, was 1 323.
The explanation those words carried already stands in the rationales of this specification and in `specs/adr/`, and a procedure that restates it pays for it on every run.

Two measures because they fail differently: a procedure grows back into an essay, or it stays short and sends the reader to read a standard whole.
The second counts only what the procedure tells the reader to open, not what an instance happens to read — that is the procedure's doing, and the rest is measured by `FR-SKILL-310`.
The budget is written in the test beside the reason for each number, so that raising one is a visible act with a sentence attached; it starts where the procedures stand and is lowered as they are shortened, so that the gate is never red for the work it exists to guard.
A guide counts as a procedure here because it is loaded the same way and more often; the `description` a procedure carries in its header is part of the file and is counted with it, since it sits in the prompt of every session.
A guide is measured the same way against a number of its own: once this repository's guide carried every rule the shipped one states (`INV-SKILL-010`), it stood past the procedures' number, and raising that number for a guide would have loosened it for every procedure too.


### NFR-DB-010 — The command needs no installation

```yaml
status: implemented
verification: T
derives_from: [NFR-SPEC-010]
depends_on: [FR-DB-010]
refines: []
conflicts_with: []
code: [srs-dd/spec]
tests: [tests/cli-smoke.sh]
created: 2026-10-26
```

The command **shall** run from the files as they were copied, with no installation step.

**Rationale.** A single entry point is the shape that invites a console script or a packaged binary, and either would put a package manager into repositories that have no Python of their own — which is what `NFR-SPEC-010` refuses for the tools and what nothing yet refuses for the way they are invoked.
So the command is a file at a path, and a name on `PATH` is a convenience somebody may add, never the way it is reached.
