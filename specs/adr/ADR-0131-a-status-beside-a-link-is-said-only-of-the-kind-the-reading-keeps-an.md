# ADR-0131 — A status beside a link is said only of the kind the reading keeps an index of

- **Status:** accepted
- **Date:** 2026-12-07
- **Related requirements:** FR-VIEW-530, FR-VIEW-450

## Context and problem statement

The reading that prints a record writes a field of identifiers inline and, where a target is not realized, says so beside it — a dependency still a draft, a target the specification does not hold. That note was written when the only records with such fields were requirements, and the index behind it is the specification's.

`FR-VIEW-530` then made every kind of record readable by its identifier, and the note went with it. Measured on 2026-12-07: `spec show Q-140`, a question settled on 2026-10-28, printed `settled_by: [ADR-0082]  # ADR-0082 unknown` for a decision the project holds and `spec cite` resolves; `spec show E-020` called the three elements of its `depends_on` unknown; `spec show S-310` called all nine of the symbols a form declares unknown, which are not identifiers of anything. The word is the one a requirement number nobody ever wrote earns, and an agent is told to paste what a reading prints, so the false note travels into a report.

## Considered options

1. Say nothing beside a name this reading keeps no status for, and keep the note for the kind it indexes.
2. Open the other store when a field names a record of it — the decision log for `settled_by` and `decisions`, the layer for a part's `depends_on` — and print the status it really carries.
3. Leave it, and let a reader learn which kinds the note lies about.

## Decision outcome

Option 1. Which names this reading keeps statuses for is the grammar the format declares for a requirement, asked of the module that declares it rather than spelled here, so nothing new is matched against a second spelling of what an identifier is.

Option 2 is a larger change than it looks, and it is not refused on cost alone. The note exists for what is *not* realized, and each kind has its own word for that: a decision is `accepted`, an element is `built`, a hypothesis is `supported`, so a reading that printed the status of every linked decision would annotate every settled question with `accepted` — noise beside the one field it was built to keep quiet. Doing it properly means each kind declaring which of its statuses a reader has to act on, and a reading of one record opening three stores to find out. That is a change of its own, and this decision does not foreclose it.

Option 3 was weighed only because the note had stood wrong for five weeks without anybody acting on it, which is an argument about how rarely those fields are read and not about whether the sentence is true.

### Consequences

A field of identifiers of another kind now prints with nothing beside it, and a reader who wants that record's status reaches it by its own identifier, which `FR-VIEW-530` made one call. The note a reader does act on is unchanged: a requirement named in a link field that the specification holds no record for is still said to be unknown, and `tests/view-smoke.sh` holds both halves — the one that must be silent and the one that must speak.
