# ADR-0112 — A finding is held to the identifier by one reading of the whole output

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** INV-SPEC-200

## Context and problem statement

`INV-SPEC-200` asks that every finding about a requirement address it by its identifier rather than by the file and line it stands at. Twenty-six findings of the specification's checker opened with the place, each composed where it is reported, and the question was what keeps the twenty-seventh conforming: nothing in the checker holds the form of a message, and a rule enforced by habit is one the next finding breaks.

## Considered options

1. A fixture per message, in the suite that already holds the checker's rules one fixture each.
2. One helper that composes a finding about a requirement, so the form lives in a single place and every call site goes through it.
3. One reading of the whole output in a suite of its own: a specification holding a spread of broken requirements, every finding of the run read, and each judged on how it is addressed.

## Decision outcome

The third. A fixture per message proves twenty-six messages and says nothing about the next one, which is the shape of the problem rather than the messages. The helper is the structural answer and remains available, but it rewrites twenty-six call sites to buy what the reading buys for one: a finding added later is addressed by the identifier or the suite goes red, whoever wrote it and wherever it is composed.

The reading is mechanical and needs no list: a finding that opens with a path under `specs/` is one this forbids, and the four the requirement's rationale leaves with their place are told apart by the words each is made of rather than by a count — an identifier that is no identifier and one used twice, a number past the thousand its file holds and one outside the range its file's name states.

### Consequences

The checker says nothing about which file a record is written in, which `INV-SPEC-200` states as the point rather than a casualty: the file is the tooling's business, and the readings that print `where` as a field of a record are untouched — asked for by name, they are a reading and not a finding.

The findings about a line of a file keep their place: an annotation has no identifier to be addressed by, and the place is what a reader opens.

The findings about an open question keep theirs as well. They already name the identifier beside it, so the place is the same duplicate there, but this invariant is about a requirement and nothing was widened to cover a record it does not name.
