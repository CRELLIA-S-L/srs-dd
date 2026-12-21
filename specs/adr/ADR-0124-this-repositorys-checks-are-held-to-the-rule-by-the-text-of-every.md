# ADR-0124 — This repository's checks are held to the rule by the text of every source file its test roots hold

- **Status:** accepted
- **Date:** 2026-11-27
- **Related requirements:** INV-CI-010

## Context

`INV-CI-010` obliges the files and nothing read them. Four things had to be chosen before the reading could be written: which files it covers, what counts as the directory they must not name, how much of a file is read, and how a rule is stated inside a file it governs.

## Options

**Which files.** Every file the declared test roots hold, the source files among them, or the files the registry names, which is the reading `FR-CI-240` does. The three differ in this repository: the registry names the shell files a run hands a place to, the source files are those and the ten Python modules and helpers those files run, and the rest under the roots is expectation data and prompts handed to a model rather than a place anything writes.

**What counts as that directory.** The path itself, or every name it answers to on the platforms this repository is worked on. A check reading the environment's name for it, or the root macOS keeps it under, shares a place while naming nothing the narrow reading looks for.

**How much of a file.** Its text, or its text with what a heredoc writes into a fixture left out. The structural reading was written first and was wrong: a `<<'MD'` inside a comment made it treat the rest of a file as the body of a heredoc, and it reported fourteen files that were fine.

**How the rule is stated inside its own subject.** The file that enforces it is a registered check and the rule holds over it, so either it is exempt from its own sweep or it names those paths in some way the sweep does not see.

## Outcome

The source files the declared test roots hold, read through the engine's own reading of those roots, because a file of checks is also a module a registered check runs and a helper it drives: each inherits the place that run was handed, and a fixed path in one of them is shared exactly as it would be in the check that ran it. The registry was taken first and beaten in review, where it left those ten files green — a reading that does not reach them holds less than `INV-CI-010` says, and `tests/pipeline-suites.sh`, which was the argument that nothing escapes by going unregistered, reaches only the shell files.

Every line of each file, comments and heredoc bodies among them. The permitted fallback is taken out of the line first — the two spellings a shell gives it and the one Python gives it — and what is left is searched for the environment's name for that directory, the root macOS keeps it under, the path under the private root it is reached by there, and the path itself where no character of a path of the check's own stands in front of it. A line carrying the fallback and a bare path as well is red.

The enforcing file assembles those names from pieces rather than writing them out, which is how it passes its own sweep.

## Consequences

A comment naming that directory is red, and so is a fixture whose heredoc writes a check that names one. That is the price of having no parser to be wrong about, and a fixture writes the fallback instead, which is what `tests/view-smoke.sh` already does.

A path of a check's own with the quote closed before the slash reads as an absolute one and is red. The rule errs toward a line somebody rewords rather than toward one that quietly passes.

A path a check assembles while it runs is invisible, which `INV-CI-010` accepts as its weakness. The file that states the rule is invisible for that same reason and by that same means, and it is not exempt: writing one of those names out in one piece makes the sweep red on that line of it.

`INV-CI-010` was narrowed to this same subject once the reading was built, because the words it had covered four files of checks that lie outside the test roots and nothing else reached them: `tools/test_lib.sh`, which thirty-five of the checks source, and the three drivers of the evaluations, which four of the checks run or import. Widening the reading to the code roots was the alternative and was refused — the only paths it finds there are the two comments in `srs-dd/tools/srs_cli/read/view.py` explaining how the other name of that directory resolves, and reddening an explanation is not what the rule is for. Naming those four files in the check was the other, and it is a list of exceptions turned inside out, outlived by the fifth helper somebody writes. The four are held by review, and the reading takes the test roots less the code roots, so a project declaring one directory as both would hold less than the statement says; none does here.
