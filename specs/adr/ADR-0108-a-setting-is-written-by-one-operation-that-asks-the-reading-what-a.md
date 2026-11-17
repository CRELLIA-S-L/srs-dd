# ADR-0108 — A setting is written by one operation that asks the reading what a setting may hold

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-SPEC-270, FR-SPEC-280

## Context and problem statement

`FR-SPEC-270` is the last of the eight acts `INV-SPEC-210` counted. The configuration is one file holding things of four shapes — the areas, the price of every rule, four single values and seven lists of words — and what each may hold is already declared where every reading of a project constructs it.

## Considered options

1. One operation taking `<KEY>=<VALUE>`, with the value judged by handing a candidate configuration to that reading.
2. A flag per setting, so that each one's shape is in the operation's own grammar.
3. A reading's flag — the operation that prints the settings, with a `--set`.

## Decision outcome

The first. The second puts a second copy of what a setting may hold into the engine, which is the copy that goes out of date on the version that adds a key; the third hides a write inside a listing, where nobody reads the help. So the operation knows three things about a value and no more: a list is comma-separated, a count is digits, and a rule's price is written under the rule's name after a dot. Everything else — an unknown rule, a severity that is no severity, a list of empty strings, a lexicon list that may not be empty, a form an earlier version of the format used — comes back from the reading, in the sentence the next check would have printed.

### How it works

The key is read before the file is opened: the areas are refused by naming the operation that declares them, a name the format does not define is refused by naming the reading that prints every one it does, and `rules` without a rule after the dot is refused with the form that works. Then the file is read as it stands, the candidate is that mapping with the one key replaced, and the write happens only where `Configuration` accepts the candidate. The bare complaint is kept beside the reader's sentence on the error the reading raises, because a refusal about a value somebody typed may not open with the name of a file that is still correct.

A value of no words takes the key out only where the format reads its absence as a state of its own — a count this project does not state, and a rule nobody priced — and the answer says that it did. Everywhere else an empty value is written as an empty value. The first shape of this took every key out, and `modal_verbs=` then left the format's English defaults standing in silence under the name of what the caller asked for; a project writing its records in another language would have lost its own words that way.

Where the project has written no configuration at all, this operation and the one that declares an area both open it, as the engine opens the first file of a type a project keeps none of. That is what lets a hand-copied install be instructed as two operations rather than as a file to write by hand, which was the last instruction of its kind the framework gave.

### Consequences

The areas stay with their own operation, so one key has one way in: a second way would be the way that skips the name check `FR-SPEC-160` holds.
An empty list is the one value no call can express for a key whose absence means the default — the format allows it in the file, and expressing it here would need a second grammar for emptiness.
`INV-SPEC-210` can be closed for the specification's own files; the two layers each keep a configuration a reader is still told to write, which is their own standard's business.
