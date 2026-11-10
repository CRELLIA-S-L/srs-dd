# ADR-0102 — One reading hands out the project's settings, and the file stays where it is

- **Status:** accepted
- **Date:** 2026-11-10
- **Related requirements:** FR-VIEW-480, FR-VIEW-490, FR-SKILL-1010

## Context and problem statement

The agent reads `specs/srs-config.json` because the shipped procedures send it there and because the file stands among the markdown of `specs/`.
Reading it gives the agent more than it asked for — the paths the project scans, the prices it set, whatever else somebody wrote in the file — and it gives the agent a second source for the areas and the lexicon, which the engine is meant to be the only source of.
The data itself has to come from somewhere: seven of the keys have no reading at all.

## Considered options

1. Widen the reading that already prints the areas and the modal verbs, so that one call prints everything the configuration declares.
2. Add a reading of its own for the settings and leave the vocabulary as it is.
3. Replace the file with a short instruction file in prose for the agent, and hide the real configuration behind the engine.
4. Move the configuration out of `specs/` in the same change.

## Decision outcome

Option 1, confined by `FR-VIEW-490` and made the only route by `FR-SKILL-1010`.

Option 2 loses on the overlap: the areas and the verbs would be printed by two readings, and every caller would choose between them on every call.
Option 3 loses on drift. The lexicon in prose is a copy of the lists the checker builds its patterns from, and a statement written against the stale copy is refused by the checker with no way for the agent to tell which copy is current; the one mechanism in the repository that keeps a copied value honest is the one `line_width` goes through — written by the installer, rewritten by the upgrade, never edited by hand — and a reading needs no mechanism at all, because it cannot be stale.
What option 3 was right about is recorded as an open question rather than decided here: the file is not a specification file and does not belong in `specs/`.
Option 4 is that question, and it is a migration — the path is named 128 times here and once in every installed project, which the upgrade would have to carry across.

### Consequences

The configuration keeps all three of its kinds of key in one file, which is the part of the complaint this decision does not answer.
A key added to the format from now on has a second place to appear — the reading — and a key a project invents has none.
The prohibition is checkable only for what the framework ships: a project's own procedure may still send an agent to the file, and nothing here stops it.
