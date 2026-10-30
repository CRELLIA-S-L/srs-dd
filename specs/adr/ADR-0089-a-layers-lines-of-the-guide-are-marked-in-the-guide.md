# ADR-0089 — A layer's lines of the guide are marked in the guide, at the end of the line

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-SKILL-970, FR-SKILL-380, FR-INIT-370, FR-INIT-420

## Context and problem statement

`ADR-0088` stopped shipping an operation of a layer the project declined. What it left behind is the sentence that describes those operations: the region the installer writes into a target's `AGENTS.md` is `srs-dd/guide.md` verbatim, and two of its bullets name `srs-dd/spec grounds`, `spec arch` and `spec arch-doc`, hedged with "where the project keeps `grounds/`".

`FR-SKILL-380` says the shipped guide names every operation the command performs, and nothing said the other direction. The region is read as the list of what can be run here, by an agent that has no cheap way to find out that a line of its own guide is wrong: it runs what the line names, gets a refusal about a missing file, and then has to decide whether the layer is absent, broken or half-installed.

## Considered options

1. A marker at the end of each line, in the guide itself, naming the layer the line belongs to.
2. A block fence around the lines — two comment lines of their own, above and below.
3. The openings of those lines listed in the installer beside the layer's tools, the line dropped by its prefix.

## Decision outcome

The first, on the maintainer's decision, which settled the shape as well as the principle.

The prose stays where it is written, so a line reworded by somebody who never heard of this rule keeps its mark — the fragility the third option has, where a reworded line silently stops matching a prefix in the installer and travels everywhere again. The second was rejected on rendering: a comment line at the start of a line inside a bullet list ends the list and starts an HTML block, so a fence would split one list into three for every reader of the file, and an unbalanced fence is a failure mode a single-line marker does not have.

### How it works

`Guide` holds the text and answers with the region one target gets: a line ending in the marker of a layer that target does not keep is left out, and every marker comes off the lines that stay, since the markers are ours and no project reads them. A layer counts as kept when the target already carries it or this run is adding it — the second half is what `--dry-run` needs, because under it the layer's configuration file is never written and the disk would answer for the wrong target.

`GUIDE_LAYERS` is the one place that says how a project is asked whether it keeps a layer, and `tests/docs-content.sh` holds the names there to the markers in the guide, in both directions: a marker naming a layer the installer never asks about would travel into every project, and a layer nothing marks is one whose lines always do.

`FR-INIT-370` refreshes the region on every run, so a layer taken later brings its lines back in the same run that brings its operation — asserted on the upgrade that adds a register to a project that declined one, from both ends: the line is absent before and present after.

Two bullets gained what rule 4 of the guide used to say about their layer — how an element and a register record are cited, and that inside `arch/` and `grounds/` the identifier is the name — because rule 4 named `srs-dd/spec arch --cite` and `srs-dd/spec grounds --cite`, which are operations a project without the layers cannot run either. Each layer's bullet now carries everything about that layer, and rule 4 is about a requirement and a decision alone.

### Consequences

The hedge is gone from both bullets: a line that is there at all now means the layer is there, which is shorter and true.

This repository's own `AGENTS.md` and `skeleton/AGENTS.md` carry the markers, because `INV-SKILL-010` makes both regions `srs-dd/guide.md` verbatim. They are invisible when the file is rendered and they never reach a project.

The marker is one line's worth of mechanism, so a rule that needs a paragraph of the guide to move with a layer would have to mark every line of it. Nothing needs that today.
