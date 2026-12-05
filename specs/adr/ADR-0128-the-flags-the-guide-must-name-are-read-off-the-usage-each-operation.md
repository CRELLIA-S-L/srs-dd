# ADR-0128 — The flags the guide must name are read off the usage each operation prints, and each one stands on that operation's bullet

- **Status:** accepted
- **Date:** 2026-12-04
- **Related requirements:** FR-SKILL-385

## Context

`FR-SKILL-385` obliges the shipped guide to name every flag the command's operations accept. The set has to come from somewhere, and the twenty-four flags the guide named nowhere are what a set kept by hand looks like after three months. The rule for the operations has held since September for the opposite reason: `tests/guide-parity.sh` asks the command for its register rather than carrying a list of it.

Two questions followed — where the set comes from, and where in the guide a flag goes.

## Options

For the set:

1. **A list in the suite.** Red the day somebody edits it, green the day they forget, which is the failure this rule exists to answer.
2. **Each operation's help, read whole, by subprocess** — what `tests/docs-commands.sh` does for the landing page under `FR-DOC-020`. Thirty-six process starts, and the help carries prose: a flag named inside another flag's help counts as declared, which makes that suite lenient in the direction it asks and would make this one demand the guide name something nobody declared.
3. **The usage alone, out of the parser the command builds,** in the process already importing the engine.

For the placement:

1. **A bullet of its own**, listing every flag the command accepts.
2. **The bullet of the operation that accepts it.**

## Outcome

**The usage, and the operation's own bullet.**

The usage is `argparse`'s enumeration of what a call may contain and holds no prose, so what the check reads is a declaration and nothing else. The parser is the one the command composes, so neither the suite nor anything else spells what an operation accepts a second time, and the help the parser adds of its own is left out by name — it is nothing the command declared, which is what the statement says too. A flag is looked for with nothing word-like after it, because `--up` stands inside `--upgrade` and a guide naming the second would otherwise answer for the first.

The placement is the operation's bullet because a reader looking for what a reading can be asked for looks at that reading, and because of how the three flags that had stood in this guide left it: one at a time, out of such bullets, as the sentences around them were shortened. A list of its own would have survived those passes and been read by nobody.

## Consequences

A flag written tomorrow reddens the set until the guide names it. That is the obligation working, and it is also its price: a flag added for an experiment cannot be left undescribed, and the guide's budget pays for every one of them — raised to 4 650 words under `INV-SKILL-020`, which `FR-SKILL-620` offers to lower before a release.

Two suites now read flags out of what a tool prints, for opposite reasons, and no reader is shared between them: one asks whether a flag a document names exists and is right to be lenient, the other asks what exists and must be exact. Sharing a reader would have given one of them the other's precision.

What the check holds is the name. That a guide names a flag and says the wrong thing about what it does is nobody's check and stays a person's to see.
