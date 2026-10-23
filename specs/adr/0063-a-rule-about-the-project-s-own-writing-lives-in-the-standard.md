# ADR-0063 — A rule about what the project itself writes lives in the standard, held by the prose ratchet

- **Status:** accepted
- **Date:** 2026-10-23
- **Related requirements:** INV-SPEC-150, INV-SPEC-160

## Context and problem statement

Two invariants authored on 2026-10-23 bind what a project writes rather than what a tool does: every record in
the one language its lexicon defines (`INV-SPEC-150`), and a decision record as short as judging it later
allows (`INV-SPEC-160`). No tool can check either, so each had to be published somewhere a reader meets it,
and the three candidates reach three different readers — the standard reaches whoever reads the specification,
a procedure reaches the agent writing the record, the agent guide reaches every session.

## Considered options

1. **The procedures alone.** Rejected: that is where the language rule already lived, as one sentence in
   `.claude/skills/srs/SKILL.md` covering statements, titles and rationales, held by no token of
   `tests/skill-instructions/srs.txt` — one shortening away from being gone, and never read by a maintainer
   who reads the specification.
2. **The region of the agent guide.** Rejected: `AGENTS.md` stands at 2 490 words of its 2 500, so the rule
   would be paid for out of another instruction, which `INV-SKILL-020` exists to prevent; and the guide says
   how to work rather than what a record is.
3. **The standard, pointed at from the procedure and held by a ratchet over its prose** — chosen.

## Decision outcome

The one definition goes into the section of `srs-dd/standard.md` where a reader would look for it: the
language rule under *Configuration*, beside the lexicon it is anchored to, and the record's bound under
*Workflow*, beside where a decision is described. The procedure keeps a clause that mentions the rule and
points at that section, which `FR-SKILL-020` allows and a second definition would not; a token in the
procedure's list keeps the clause (`FR-SKILL-300`); and `tests/standard-sections.sh` holds the standard's own
words, so cutting them is red rather than invisible.

### Consequences

An invariant verified by inspection now names a suite in its `tests` field. What that suite proves is that
the rule is published where the inspection reads it from, not that any project obeys it — the method stays
`I`, and the field says where the words are held.

A reader-facing page may mention the rule without entering the `code` field: `docs/multilingual.md` carries
the language rule for whoever is choosing a lexicon, and the field names where the rule is realized rather
than every page that repeats it.

Both invariants bind what is written next. The records already written are not translated or shortened by
them, and `specs/91-open-issues.md` already holds the precedent for that question, under the decisions that
chose a mechanism before `FR-SPEC-030` obliged them to describe it.
