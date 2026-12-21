# ADR-0085 — The rules that bind the tools stop at the engine's package

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** NFR-SPEC-010, CON-SPEC-030, INV-SPEC-100

## Context and problem statement

Two rules name the tooling as a set: `NFR-SPEC-010`, that it needs nothing installed, and `CON-SPEC-030`, that no command of it writes git history.
`INV-SPEC-100` then obliges each of their `code` fields to name every member of the set it claims, and `tests/code-field-sets.sh` computes those sets off the directories.

The engine's own modules were left out of both when the command was built, with a reason written into that suite: they are held to the floor and to the lint instead.
A command moving into a plugin walks into the gap. `srs-dd/tools/srs_upgrade.py` carried both rules; `srs-dd/tools/srs_cli/ops/upgrade.py` is in the operations directory, which neither set contains.

## Considered options

1. Add the operations to both sets, and name all nineteen plugins in both `code` fields.
2. Leave the plugin out of both, as the three plugins that moved before it were left out, and widen the suite that proves `CON-SPEC-030` so that it reads the engine's package as well.

## Decision outcome

The second.

The first is the honest reading of the fields and the wrong unit: it would put nineteen paths in each of two fields to claim of nineteen modules — most of them a dozen lines over another tool — a property the package is already held to as a whole, and every one of them would need the two annotations as well.
The sets are about the tools because that is the population the rules were written over, and the engine has its own means: `tests/floor.sh` parses and imports the package on the oldest Python the project promises, which is `NFR-SPEC-010` over all of it at once.

### How it works

`CON-SPEC-030` had no such means. Its proof is the parse of every git argv in `tools/*.py` and `srs-dd/tools/*.py` in `tests/release-smoke.sh`, and that glob never reached the package — so the gate, which runs `git ls-files` and `git diff`, moved out from under the rule when it became a plugin and nobody noticed.
The glob now reads `srs-dd/tools/srs_cli/` and its operations directory too, and a planted `git commit` in a plugin was seen to turn it red.

So the scan reads wider than the field, which is the safe direction: a verb added to a plugin is refused whether or not the field names the file.

### Consequences

A reader asking which requirements describe a plugin does not get these two, and that is the same answer they already get for every module of the engine.
When the last tool has moved, both sets will be plugins and nothing else, and the fields are worth settling then — recorded as an open question rather than guessed at now.
