# ADR-0114 — A fence in a prose document is an example, not a record

- **Status:** accepted
- **Date:** 2026-11-18
- **Related requirements:** FR-SPEC-290, FR-SPEC-300

## Context and problem statement

`ADR-0113` refused three bodies in the operation that replaces a prose section, and the third was a body holding a fenced block, read as a record standing in its own metadata block. Two things were wrong with it. The refusal asserted "a record" on seeing a fence, which it had not checked; and the subject it was given — the articles of this repository's constitution — carries no metadata block at all, so the guard never fired where that decision said it did: a call naming an article's heading replaced the article's body and answered `rewritten`.

No prose document of this repository, and none of the starters a target receives, carries a fenced block, so the guard had nothing it did refuse. What it did have was a cost: a prose section that shows an example in a fence could not be written by the operation at all.

## Considered options

1. Narrow it to a fence standing on the body's first line, which is the shape of a record's metadata block.
2. Drop it, and let the documents this operation accepts be what keeps a record out.
3. Keep it and widen the statement to name a fenced block among what it refuses.

## Decision outcome

The second.

A check with nothing to check is read as a guarantee, and this one was read as exactly that by the decision that introduced it. What keeps a record out of this operation is not a pattern inside a body but the set of documents the operation accepts: a requirement, a question and a decision stand in files it refuses by name, and `FR-SPEC-300` takes the constitution's articles out of this operation and gives them one of their own.

The first was the careful option and is still available to whoever needs it: a project whose own articles carry fields would want it. It buys nothing until such a project exists, and the record of this decision is where it will be found.

The third writes the operation's shape into the statement in place of what the statement is about, and it keeps the cost: a prose document that cannot show an example is a document whose format the tooling chose.

### Consequences

`FR-SPEC-290` loses the clause that named a record among the bodies it refuses, and the exclusion rests on what the statement already said — the body is prose of the document's own — and on which documents the operation accepts.

The guard against replacing a body that is a table stays, and its subjects are real: the glossary's table of terms and the verification document's table of suites.

Until `FR-SPEC-300` is built, the constitution is still a document this operation accepts, so an article is still rewritable through it. That hole is `ADR-0113`'s and this decision does not open it; it stops the specification from claiming it is closed.
