# Contributing

## Local gate (one-time setup)

After cloning, point git at the repository's hooks:

```
git config core.hooksPath .githooks
```

The pre-commit hook first runs the gate a target's hook runs, `srs-dd/spec gate --staged` — the checkers, every generated file compared with what is staged, then the bets the staged files touch — and then `tools/ci_selftest.sh`: a YAML parse of the pipeline and of the templates shipped to target projects, then every suite in `tests/`, the specification gate and the installer smoke among them, each but the specification gate followed by a check that it left the git index it was handed as it found it — that gate stages the matrix on purpose.
The parse goes first because a suite fails routinely on a matrix that has been regenerated but not staged, and that must not hide a broken template.

These are the same scripts `.github/workflows/srs.yml` runs, one step each, and `tests/pipeline-suites.sh` holds that list of steps to the directory, so the local gate and CI cannot drift apart; any suite can also be run on its own:
`tests/adopt-smoke.sh`.

Two things the pipeline does are deliberately not run locally: rendering the page, which would leave a site in the working tree on every commit, and the advisory check against a project that uses the framework, which reaches the network.
Neither verifies anything about this repository.

It takes a few seconds and can be run manually at any time:
`tools/ci_selftest.sh`.
The YAML parse needs `ruby` (present on macOS by default); without it that one check is skipped with a warning while the suites still run — and CI performs it regardless.

## Framework or payload

Two directories are easy to confuse, and the difference is the one rule ART-070 of `specs/constitution.md` makes non-negotiable:

- `specs/` — **this repository's own specification.**
  Requirements here describe the checker, the viewer, the installer, the skills and the CI templates.
  Nothing in it is copied into target projects, with one deliberate exception: `specs/adr/template.md`, the decision template, which is identical everywhere and therefore kept beside the decisions it shapes as the single canonical copy.
- `skeleton/` — **the payload.**
  Starter specification files and the target-facing `AGENTS.md`/`CLAUDE.md`, copied into projects by `tools/srs_init.py`.
  A requirement of ours landing here fails a stranger's checker on their first install, pointing at files that do not exist in their project.
  An identifier merely cited in the prose fails nothing, which is what makes it worse: in a project that declares that area it resolves, to their requirement, saying something else (CON-SPEC-020).

The tooling that travels — the engine's package `srs_cli/`, with the record shape, the specification's checker, the model behind every reading of it, the terminal every reading is projected into, the page it renders as, the dating command, the baseline writer, the gate and the upgrade among its modules; the register's own checker `srs_cli/read/grounds.py` with its operation `srs_cli/ops/grounds.py` where a project keeps a register, and the architecture layer's own checker `srs_cli/read/arch.py` and document `srs_cli/read/arch_doc.py` with their operations `srs_cli/ops/arch.py` and `srs_cli/ops/arch_doc.py` where it keeps an architecture layer — is annotated here like everything else and arrives without it: the installer replaces every `implements:`/ `verifies:` line and every `srs-end:` marker as it copies, leaving the line where it was (FR-INIT-180, ADR-0022).
So annotate them freely: those lines are half of a two-way check, and it runs here, where the requirements are.
What not to do is quiet one with `srs-ignore`, whose exemption is unconditional and would silence it here as well.
`tools/srs_init.py`, `tools/srs_release.py`, `tools/srs_cite_eval.py`, `tools/srs_proc_eval.py`, `tools/srs_report_eval.py`, `tools/ci_selftest.sh`, `tools/test_lib.sh` and `tests/` never leave this repository.
`ci/` does leave it — those templates become the target's pipeline and pre-commit hook — and the removal covers `tools/*.py` only, so an annotation written into one would ship as it stands; the payload check in `tests/installer-smoke.sh` is what catches that.

## Kinds of change

- **Standard change** — anything that alters `srs-dd/standard.md` (the rules, the identifier grammar, statuses, annotation syntax) or the checker's enforcement of it.
  Standard changes ship as framework releases: an entry in `CHANGELOG.md`, a `vX.Y.Z` tag.
- **Constitution amendment** — follows ART-090 of `specs/constitution.md`: a dedicated commit, a version bump, the reason in the commit message.
- **Tooling and documentation** — everything else.

## Published entry points

Three things outside this repository depend on what is inside it, and all three break silently:

- `.claude/skills/srs-init/SKILL.md` — the raw URL of this file is the documented way to hand the framework to a coding agent.
  Do not rename or move it.
- The clone URL and that raw URL live in `README.md`, each marked with an HTML comment: `grep -n canonical-url README.md`.
  They belong on the landing page, not in `docs/` — an agent given the repository URL reads the README.
  Changing hosts also touches the other clone commands in `README.md` and `docs/install.md` and the default address in `tools/srs_init.py` and `srs-dd/tools/srs_cli/ops/upgrade.py` — `grep -rn CRELLIA-S-L` finds them all; make it in one commit.
- The keys of the requirement metadata block (IF-SPEC-010).
  Adding one is compatible; **renaming or withdrawing one is not**, and the projects that break are not yours to fix (ADR-0009).
  **Making an optional key required is not compatible either**, and the format does not say so anywhere: every requirement written before the change is suddenly missing a required key, and every one of those projects is red on the first run after the upgrade.
  ADR-0073 did it to `created`, and what the upgrade note owes the reader there is the one command that fills the key.
  When you do it, add the old name to `RETIRED_FIELDS` in `srs-dd/tools/srs_cli/read/check.py` — `{old: (replacement or None, version)}` — so the checker says what to change instead of "unknown field", and put the instruction in that release's upgrade notes.
  A merge or a split of keys cannot be expressed as a replacement name, so there the note is all the reader gets.

## Ground rules

- `srs-dd/spec check --strict` must pass on your branch.
- An `### Upgrade notes` entry stands on its own.
  The installer prints that section and nothing around it, so "see the list above", "the fix described earlier" and their kind reach the reader as dangling references — spell the thing out instead.
- If your change affects the generated matrix, commit the regenerated `specs/90-traceability.md` in the same change set — CI compares it byte-for-byte.
- No two sources of truth: if a rule is stated in a standard — `srs-dd/standard.md`, `srs-dd/grounds.md` where a register is kept, `srs-dd/arch.md` where an architecture layer is kept, and `AGENTS.md` for the form of a reference to a requirement — other documents may point at it but must not restate it.
- **Moving a file rewrites the paths that named it, and only those.** `grep -rn <the old path>` is the candidate list, not the edit: a sentence written releases ago may spell that path and mean another file — the one a project of its own keeps where the framework has a path of the same name, or a file since gone — so each hit is read in its sentence before it is changed.
  The rule, and why it is verified by inspection rather than by a gate, is in the Identifier section of `srs-dd/standard.md` (INV-SPEC-120).
- The tooling stays standard-library-only Python ≥ 3.9 (ART-040).
- **A budget of words in the way of an instruction rises; the room is never made by cutting one.**
  The numbers are in `tests/skill-budget.sh`, each beside the reason for it, and the rule with them (INV-SKILL-020) — which also names the two other ways out of a full budget and why neither is cutting.
- **Line width: 120 columns in code, none in markdown, none over what the tools print.**
  Python, shell and YAML wrap at 120 — the hooks included, which are shell without the extension to say so.
  JSON does not: the files of it here — the specification's configuration and each layer's — are written by `tools/srs_init.py`, so their width is the installer's output rather than anybody's choice, and JSON offers no continuation and no concatenation, so a long string value cannot be narrowed at all.
  Markdown is not bounded at all, and where its lines may break is stated once, in the Line breaks section of `srs-dd/standard.md` (INV-SPEC-070): not by width, never inside a sentence.
  What a tool prints is a third case and is not bounded at all: a finding is written to be read, and breaking one into fixed lines in the source freezes the wrapping against a terminal nobody has measured, at a width that depends on how long the reader's own paths and identifiers happen to be.
  Wrapping is the terminal's business.
  Do not add a suite that asserts a width over a log — FR-CI-100's rationale records why.
- **Every file of code says whose it is.** A tool, a suite, the pipeline and the hook carry, in their first lines, `Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License`; `tests/notice.sh` refuses one that does not (FR-CI-170).
  The starters under `ci/` carry none: they become a project's own hook and pipeline (FR-INIT-290), and the gate they call carries the notice as a tool (FR-INIT-280).
- A line that cannot be split without changing what it produces is left alone whatever its length: a single string literal, a `printf` whose argument is a whole fixture document, a CI `script:` entry, one CSS declaration.
  A handful exist and none of them is a defect; the current list is `awk 'length>120' tools/*.py tools/*.sh tests/*.sh`, which is worth reading rather than counting — a count here goes stale the next time a fixture is added, and this one did.
- A tool that imports another tool, and a suite that imports one, sets `sys.dont_write_bytecode = True` **before** the import; the local gate fails on a suite that forgets (`FR-CI-160`).
  The loader writes `__pycache__` before a module's body runs, so the flag only works in the importer — and a cached module is validated by modification time and size alone, which a version-string change does not alter.
  Stale bytecode has already made the installer report a version it was not installing.
  A case that turns the flag off to prove something about it puts back what it found, in a `finally`: the process outlives the case, and a module imported after it — one a later case reaches lazily — leaves its bytecode in the tree.
- A suite that gains a case gets its row through `srs-dd/spec suite <path> --covers <text>`, which writes the pair into `specs/50-verification.md` (`FR-SPEC-190`).
  The gate reads whether a file of `tests/` is named there and whether its cell holds anything, never whether the sentence is still true, so a row edited by hand goes out of date silently — which is how one of them came to be a case behind.

## Cutting a release

Write the `## [X.Y.Z]` section in `CHANGELOG.md` — that part is yours — commit everything, then:

```
python3 tools/srs_release.py X.Y.Z --dry-run
python3 tools/srs_release.py X.Y.Z
```

It dates the section, bumps `__version__`, regenerates the matrix and stops.
Commit those three files — that commit is the release — and tag it `vX.Y.Z` if you want the bookmark.
It refuses before touching anything if the section is missing or already dated, or if the checker reports an error or a warning; nothing it does needs a git client (CON-SPEC-030).
The baseline command below stops on an error alone.

It cuts no baseline.
Freezing the specification is its own act, with its own command and its own number:

```
srs-dd/spec baseline X.Y.Z
```

Cut one when the specification reached a milestone, cut the other when the framework ships, and cut both when both are true — in either order.
The Baselines section of `srs-dd/standard.md` describes the first for every project, because every project baselines its own specification; this repository is no exception.

## Version schemes

Three independent version numbers exist by design; do not mix them.

| Scheme | Lives in | Versions what |
|---|---|---|
| `vX.Y.Z` tags + `CHANGELOG.md` | this repository | the framework: checker, installer, skills, skeleton |
| rows in `specs/92-baselines.md` | each project, this one included | baselines of that project's specification; a `spec/vX.Y.Z` tag is an optional bookmark |
| Version field in `specs/constitution.md` | each project | its constitution, amended per its own amendment procedure |

`srs-dd/spec check` prints the framework version it shipped with on every run that reads a specification — the first thing to ask for when debugging a target project.

What the framework's own number means, read from the target's side:

| Step | When |
|---|---|
| MAJOR | An installed project has to change something to keep working |
| MINOR | A new tool, skill or capability; a shipped file behaving differently in a way a project may notice |
| PATCH | A fixed defect, wording, anything a project cannot observe |

The number is a claim about compatibility, so it is the maintainer's to make — the `srs-release` procedure proposes and asks.
