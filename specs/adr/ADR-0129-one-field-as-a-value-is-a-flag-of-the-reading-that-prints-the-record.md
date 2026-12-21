# ADR-0129 — One field as a value is a flag of the reading that prints the record

- **Status:** accepted
- **Date:** 2026-12-06
- **Related requirements:** FR-VIEW-540

## Context

`FR-VIEW-540` obliges the viewer to answer with the value one record holds for one field and nothing around it. Where that answer lives was open: the readings of a single record are one operation today, and a value is not a card.

## Options

1. **A flag on the reading that prints a record.** The identifier is already its positional, the fields it knows are already resolved there, and the refusals for an unknown identifier and an unknown field are already written.
2. **A verb of its own,** reached as the first argument of the command. It would carry its own positional for the identifier, its own resolution of the record and its own two refusals, and a caller choosing between two verbs for one question before knowing which answer it wants.

## Outcome

**A flag on the reading.** The question is the same question of the same identifier — what does this record hold — and the comment above that operation already says why its four readings are one verb rather than four. What the flag adds is the encoding, which is the third parameter of a reading and not a second subject.

The value is read off the record rather than off the viewer's own list of field names, so a kind whose fields are declared elsewhere answers for them too: the element of a layer and its list of requirements is the call this was built for.

## Consequences

The flag joins the group the other readings of one record are mutually exclusive in, so a call combining it with a card's reading is refused by the parser rather than by a sentence. Two readings it cannot be combined with are not in that group and are refused in words: the fields a card prints, and the records a card walks to.

A field whose value holds a comma would be written back as two items. Nothing in the format holds one inside an item of a list, and the write has always read one that way.
