# ADR-0064 — The head of a decision is read through the shared parser

- **Status:** accepted
- **Date:** 2026-10-23
- **Related requirements:** FR-CHK-310, IF-SPEC-030, IF-VIEW-020

## Context and problem statement

`IF-SPEC-030` gained a third field a tool may rely on, and `FR-CHK-310` is the first rule to read it. The head
was already being matched in one place — the viewer's model, with two regexes of its own and the front-matter
skip that `IF-SPEC-030` exists because of — so the rule needed a reader, and there were three places to get one.

## Considered options

1. **A second reader inside the checker.** Rejected: two readers of one format diverge, which is the reason the
   record shape sits in `srs_parse` and not in either checker (`ADR-0019`). The lab of `tests/checker-rules.sh`
   makes the case concrete: it copies `srs_check.py` and `srs_parse.py` and nothing else, so a rule reading
   through anything further could not be tested where every other rule of the checker is.
2. **The checker imports the viewer's model.** Rejected: `E-110` depends on `E-010`, and this import would run
   the other way — the dependency `FR-ARCH-590` reports as against the declared order of parts.
3. **The shape moves to `srs_parse`, and both read it** — chosen.

## Decision outcome

`srs_parse.decision_head(lines)` returns the identifier, the title, the status and the related-requirements
field as written, or `None` where the lines are no decision, which is what an index and a template under
`adr/` are. Which identifiers the field holds stays the caller's business, as that module's contract has said
from the start: it reads shape and not meaning.

### Consequences

The model keeps its `?` for a status nobody wrote, because that is the viewer's way of displaying an absence
and not part of the record's shape; the parser returns `None` and the display decides.

`IF-SPEC-030` now names the parser in its `code` field, so `E-010` carries the format too, and the form that
read it stopped being its only reader: the shape sits in `S-090` with every other record shape, and what is
left in `S-050` is the index a citation answers from.

The front-matter skip exists once. That matters beyond tidiness: the project whose records open with a front
matter is the one that made `IF-SPEC-030` necessary, and both readers now treat its records the same way
without either of them being told about it twice.
