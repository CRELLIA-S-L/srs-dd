# ADR-0087 — What the operations share lives in a package beside them, not above them

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-DB-040, IF-DB-010, FR-DB-010, FR-CI-010, FR-SPEC-020

## Context and problem statement

`ADR-0082` puts a command's own code inside its plugin, and five of them hold it now. Each reached for the same few things and wrote them out itself.

Measured on 2026-10-29, over the five:

- four spellings of *the repository this was run in* — three asking three different tools for their `ROOT`, one computing it from the package's own location. All four agree, because every one of them derives it from the file it is written in;
- two runners of one git command, differing in what they returned and in what they did about failure: one held bytes and read a code, the other decoded text and raised;
- four shapes of a refusal, and one of them named `srs-baseline`, a tool deleted earlier in this release. No suite reads a refusal's prefix, so nothing could have caught it;
- two copies of the clamp that turns a program's exit code into one of the three the command publishes;
- one vocabulary — the six narrowings a listing takes — that the image reached by importing the listing, so one plugin entered another to draw a graph.

**Written first as four modules of free functions**, on the day of this decision, and corrected by the maintainer the same day: a bag of calls is the shape this project had already refused twice for a plugin, and moving it into a library does not change what it is. What is recorded below is the second form.

## Considered options

1. Leave it. Five files, a dozen small functions, and the drift already measured.
2. A module beside the surface, in the engine, which every plugin imports upward.
3. A package inside the operations directory, which every plugin imports sideways.

## Decision outcome

The third, on the maintainer's decision: library code goes in `srs_cli/ops/base/`, so that a plugin never imports upward.

The second keeps the duplication out and puts nineteen modules in the habit of reaching into the engine for whatever is convenient. The boundary that matters is the one the part's own interface states — a module enters the command through the published surface and through nothing else — and a shared module above the plugins quietly widens it.

### How it works

Three things, and an `__init__` that publishes them so a plugin writes one import. Each has state, and its operations are the questions callers ask of that state rather than the calls that answer them:

- `Repository` — a path, and what git says about the tree at it: whether it is a repository at all, whether the clone is shallow, whether git holds a path, whether that path differs from what git holds, what the difference is, what the commit has staged, and the history of a set of paths. The gate asked five git commands by hand and the dating two, with the plumbing standing in the middle of methods about staleness and about dates. Nothing raises: a non-zero exit, a directory that is no work tree, a history too shallow and a machine with no git are each an answer the caller turns into a sentence.
- `Voice` — the name an operation refuses in. The name is state of one object per plugin rather than a parameter threaded through every refusal, which is how four plugins came to compose a refusal four ways.
- `Filter` — one narrowing, which puts itself on a parser and reads itself back off a parsed call. Two readings unpacked a tuple by position, in two places each, and one of them imported the other to get the tuple.

The tooling of the project is one object too, in `srs_cli.tools`, with the directory as its state: whether this project keeps a tool, where that tool belongs, reaching it, reaching it only where it is kept, and the two named readings every command wants. That is the module the package reaches up to, once, so no plugin makes the import; and it folds together two questions that were asked in different words — the surface asked whether a tool was there in order to compose a refusal, a plugin asked in order to skip a layer.

The command's own name is on the surface, in one place, because the writing prefixes a problem with it and every operation refuses in it. The clamp that turns a program's exit code into one of the three the command publishes is published there as well, instead of copied.

`root()` is read off the tooling's own directory rather than asked of a checker, which is the reading that still answers in a project keeping neither optional layer.

Nothing in the package is an operation and nothing in it is discovered: the loader reads `*.py` of the directory above, which a directory is not. `FR-DB-020`'s claim on that directory is narrowed to a module directly in it, so the library beside them is not of that kind.

### Consequences

Two holes closed that the duplication had hidden: a refusal naming a tool that no longer exists, and a traceback where a machine has no git. Both now have a case of their own, and both were seen red.

The part that answers for the command carries the directory, so a module added to the package asks whose it is on the day it is written — the question `ADR-0083` is about.

What is left to extract is what the unmoved tools share, and that waits for them: the question of where a tool's library half lives is in the open issues.
