# ADR-0069 — The engine is linted by a tool, and the tools written before it are not

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** FR-CI-200

## Context and problem statement

While the engine's first pass was being written the maintainer corrected the same class of thing five times: a base class Python has not needed since version 2, `os.path` where `pathlib` exists, `%` formatting, an annotation that was not a type, and a file that had grown past one responsibility.
Four of those five are what a linter decides.
`ART-040` of the method asks for a decision before a dependency is added, and `NFR-SPEC-010` keeps every shipped tool on the standard library alone, so a linter can only be a tool of development and never part of the payload.

## Considered options

1. A suite on the standard library and `grep` — no dependency, and it catches the constructions somebody thought to write a pattern for.
2. `mypy`, which lives in the `python` organisation — official, and would have caught one of the five.
3. `black`, in the PSF's — official, and would have caught none of them: the two style slips are legal code it leaves alone.
4. `ruff` with every rule selected, over the engine alone.

## Decision outcome

Option 4, with the scope the measurement decides.
Measured on 2026-10-26: every rule over the whole repository gives about 1 300 findings, 787 of them `%` formatting, which is the house idiom of all seventeen tools written before any of this; over the engine alone it gave 44, and all of them were worth fixing.
So the rules govern `srs-dd/tools/srs_cli` and `srs-dd/spec` by directory, and the older tools are left alone deliberately rather than by a list of exemptions.
`mypy` was not refused on its merits and is the obvious second dependency once the engine holds types worth checking; it is simply not what the five corrections were about.

### How it works

`ruff.toml` declares `select = ["ALL"]` and names what it leaves out, each with its reason: width, which `FR-CI-100` owns and whose exemption for string literals no linter expresses; `print`, which is what the command does; the imperative docstring, because this project writes in the indicative; and two rules that fight ruff's own formatter.
`tests/lint.sh` names the paths, runs the check and the formatter, and then proves the rules bite by refusing a fixture written outside the tree they govern.
The linter is optional the way the self-test's YAML parser is (`FR-CI-030`): absent, the suite says it skipped and nothing else is lost. The pipeline installs it pinned, because a whole rule set grows with the tool and a release would otherwise turn a commit red that changed nothing.

### Consequences

Easier: the engine's style is decided once, and a formatter means no diff ever argues about it again.
Harder: two codebases in one repository — the engine under the rules and the tools outside them — until somebody pays for widening the scope, and the pin has to be raised deliberately to get new rules.
Accepted knowingly: `select = ["ALL"]` over a pinned version is a larger blast radius than a named list, and it is taken because the alternative is a list nobody revisits.
