# ADR-0134 — A record's section is its own prose, and the subsections under it are other parts

- **Status:** accepted
- **Date:** 2026-12-08
- **Related requirements:** FR-SPEC-230, FR-SPEC-290

## Context and problem statement

`FR-SPEC-230` obliges one operation to write the part of a record's prose a call names, which for a record whose format declares no part is a section its own headings name, leaving every other part untouched.
The reading behind it cut a section's body at the next heading of its own depth or above, so a section standing above subsections carried them as its body and was refused as holding them.
The record of a choice is exactly that shape — what was decided, then how it works and what it costs under it — so the one section that says what was decided could be reached by nothing.
Found while writing `ADR-0133`, whose own outcome had to be edited in the file by hand.

## Considered options

1. Record the gap as an open question and leave the section unreachable.
2. A record's section is its own prose, and the subsections standing under it are other parts of the same record.
3. The same for a document, which means rewording a requirement whose statement excludes the sections standing under a section.

## Decision outcome

The second.

A record is cut into parts by its own headings and every one of them is a part, so prose standing above a subsection is the prose of the section above it and nothing else.
The third was not taken here: `FR-SPEC-290` states the exclusion in its own words, so changing it is a change to what that requirement obliges rather than to what the code does, and that is the maintainer's.

The heading that names the record stays out of reach, and it had to be said rather than inherited: it was refused before because it held every section under it, and under this reading its own prose is the head of the record — the status, the day and the records it is about — which the operation that wrote the record writes.

### Consequences

The difference between the two readings is now deliberate: a record's section is written above its subsections, a document's section made of sections is refused.
A record of a choice can be written whole through the operation, which is what the one before this had to do by hand.
