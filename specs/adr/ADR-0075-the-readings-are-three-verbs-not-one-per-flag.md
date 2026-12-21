# ADR-0075 — The readings of the specification are three verbs, not one per flag

- **Status:** accepted
- **Date:** 2026-10-27
- **Related requirements:** FR-DB-020, FR-DB-030, FR-DB-040

## Context and problem statement

The viewer answers twenty-six flags' worth of questions, and `FR-DB-020` has to reach every one of them.
It fixes what an operation is — an answer obtainable rather than a flag — and leaves the cut open, naming the merge of two flags into one verb with an option as something it must not forbid.
The cut chosen for the first three operations is the one the remaining nine will be cut by, which is why it is recorded here rather than inside each module.

## Considered options

1. A verb per flag — `where`, `source`, `tree`, `area`, `grep`, `code`, …
2. A verb per reading, with that reading's flags as its options.
3. One `view` verb taking a `--mode`.

## Decision outcome

Option 2, as three verbs: `show` for the readings of one record, `list` for the readings of a set, `diff` for the comparison of the tree against a revision.

Option 1 makes the caller choose a verb before knowing which reading they want, and loses the one thing a listing is for: the filters intersect, and `--area DB --type IF` is a question no verb-per-filter can ask.
Option 3 moves the name of the answer out of the position the command publishes for it — the first argument names the operation (`FR-DB-010`) — and leaves every call two words long with nothing gained.

Inside `show` the selectors are exclusive, because they are three readings of one identifier rather than three things to ask for at once, and `--source` brings `--where` with it: the region is what stands behind the places, so a call never has to name both.

### Consequences

Two readings the viewer carries under the same tool are not listings of requirements and do not fit `list`: the areas with their counts, and the coverage report. They become verbs of their own in a later pass, which makes the set fourteen operations rather than the twelve counted when the work was sized.

A module is named for the operation it declares — `list.py` declares `list` — which is what `tests/engine/test_discovery.py` asserts of every module in the directory, and the name of a plain builtin is free for a module since only a standard-library name would shadow anything.

Adding an operation touches the two enumerations in that same suite, one of the discovered names and one of the directory's files. That is the intended cost: the set is written in the directory and nowhere else, and those two lists are the tripwire that keeps an operation from arriving unnoticed.
