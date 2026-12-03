# ADR-0125 — A run's reading of the project asks git what the project counts as its own

- **Status:** accepted
- **Date:** 2026-11-30
- **Related requirements:** FR-CI-250

## Context

`FR-CI-250` compares the project's files around a run. Its first form read every path under the root, and measured on a real project in another language with the framework installed from scratch, that reddened the first call anybody would make: 753 paths, every one of them under a directory the project's own first rule excludes, with the check itself passing. The direction out was settled by the maintainer — the reading leaves out what the project itself declares is not its content — and four things had to be chosen before it could be written: where that declaration is read, how often the reading asks, what becomes of a path the declaration excludes and the project holds all the same, and what becomes of a project with nothing to ask.

## Options

**Where the declaration is read.** Git, asked; the file the declaration is usually written in, parsed; or a list of exclusions the project writes into `specs/srs-config.json`. The third was put to the maintainer beside this one and refused: it is the mechanism of exceptions this framework has declined twice, and it would have a project state the same fact in two places that can disagree.

**How often it asks.** Once for the whole reading, once per path, or once per directory with the answer used to prune the walk. The project measured keeps 3397 paths under its root.

**A path the declaration excludes and the project holds all the same.** Read, or left out. Git answers it both ways, according to whether its index is consulted.

**A project with nothing to ask** — one outside git, or a machine with no git. Everything read, or nothing.

## Outcome

Git, asked with `check-ignore`. The rules are not one file: a declaration in a subdirectory governs what stands under it, and a later pattern negates an earlier one. Parsing the file was written afterwards as the negation of this choice and reddened the case of a project outside git, which is the shape of what a parser gets wrong — it answers where there was nothing to answer.

Only a rule the project itself wrote, which is why each answer is asked for with `-v` and carries the file its rule stands in. Git answers from every rule it has, and for a project inside a repository it does not own that includes the enclosing repository's: measured, such a project had a document of its own rewritten by a check and the run passed naming nothing. An answer counts where its source stands inside the project — the prefix `rev-parse --show-prefix` gives — and a source git writes as an absolute path is outside the work tree whatever the prefix, which is one person's machine and would make the answer turn on who ran it. Declining to ask at all where the project is not the repository's root was the alternative and was refused: it would hand a project living in a monorepo subdirectory the failure this whole change removes.

Once for the whole reading, the paths handed over on the standard input because the list is longer than an argument list may be. The walk collects the paths, the question answers for all of them, and only what the answer did not name is opened: measured on that project, the question costs 0.03s and spares 0.74s of reading, twice a run.

A path the declaration excludes and the project holds all the same is read, which is git's own default and is why the index is not excluded from the question: a project that keeps a generated file of its own under a pattern of its own keeps that file in this reading, and a file merely staged is one the project holds.

Where there is nothing to ask, nothing is left out and every path under the root is read. The answer this cannot get is the strict answer and never the permissive one, so a machine without git reads what this requirement read before the question existed.

The mechanism in four steps: walk the root, leaving the repository's own directory out by name; ask git where the project stands under the repository's root; hand every path found to git in one call and read back each answer with the file its rule was written in; hash what no rule of the project's own named, and hold a path it could not open by the reason instead.

## Consequences

A project that compiles inside its working tree costs nothing, which is most projects in most languages. Measured on the one this was found on: its one build-and-test check passes, and 3265 of its 3397 paths are left out.

This repository's own reading falls from 469 paths to 400, and among the 69 it drops is the formatter's cache, which one of its own checks writes into on every run.

A project whose checks write into a directory it excludes is no longer told. That is what was bought: the reading believes a project about its own content, and a project that excluded its whole tree would not be read at all.

The command gains a dependency on git it did not have. It is not a requirement of running the checks — where git cannot be asked the reading is the one that shipped — but a project in git and a project outside it now get different answers for the same check, and the answer says nothing about which of the two it gave.
