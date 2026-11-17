# ADR-0110 — The layer's records are written by a flag on its own noun, in the shape of the engine's other writes

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-ARCH-1005

## Context and problem statement

`FR-ARCH-1005` puts the three kinds of record the architecture layer holds — the parts, the moves and the forms — under the engine. The layer is optional and reached by one verb that checks it and answers five readings beside the check; the specification's own records are written by verbs of their own.

## Considered options

1. A flag on the layer's verb: `srs-dd/spec arch --add <KIND>`, the record on the standard input.
2. A verb per kind, as the specification has one per act.
3. One verb for the layer's writes beside the one for its readings.

## Decision outcome

The first, which is what `ADR-0103` settled for the areas and said of this layer in the same breath: the register and the layer put their writes on their own nouns. Three verbs for three kinds would also be three verbs a project that declined the layer must not have, and the loader would have to leave out three modules rather than one.

### How it works

The kind is the flag's value, and everything else about that kind is read from the layer's own declarations: the keys its block must carry, the pattern its identifier matches, and the file the layer keeps it in by convention. The number is the next free one of that kind, counted over every file of the layer rather than per file, because which file a kind lives in is a convention a project may have moved. A file the project has none of is opened with a heading of its own; the line a starter carries while a document holds no record is what the first record written takes the place of, which is the behaviour the question's operation already had and now shares with this one.

Five refusals leave the layer as it was: a kind that is none of the three, nothing on the standard input, a record with no metadata block, a block missing a key the layer requires, and a project that keeps no layer at all.

### Consequences

Nothing of what a record says is the operation's: the responsibility in one sentence, the obligations a part answers for, the status it carries. A status moved from `proposed` to `built` is still a call somebody makes on purpose.
The draft cut now ends by naming the operation instead of asking for a paste, and the harvesting procedure writes each approved record through it.
The grounds register stays hand-authored: `CON-GND-030` forbids that layer's commands to modify a record, and the title it carries — records are authored, never written — is a decision this change does not touch.
