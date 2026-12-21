# ADR-0074 — The pipeline starters pin the newest Python the gate runs

- **Status:** accepted
- **Date:** 2026-10-27
- **Related requirements:** FR-CI-050, FR-CI-210, NFR-SPEC-010

## Context and problem statement

The two starter pipelines a target receives pinned `3.12`, and so did the GitLab job the installer's report offers a project that keeps its own file.
Nothing ever ran our tooling on that version: before `FR-CI-210` the pipeline installed 3.12 everywhere and verified nothing, and after it the gate runs the floor and the newest — neither of them 3.12.
A starter therefore handed a stranger an interpreter this repository does not test on, which is the same failure `FR-CI-210` was written against, one layer further out.

The version in a starter is a constant, and there are four copies of it: two jobs in `ci/gitlab-ci.yml`, one step in `ci/github-workflow.yml`, and one line of prose inside `tools/srs_init.py`.

## Considered options

1. The floor — pin `3.9`, the version `NFR-SPEC-010` promises.
2. The newest the gate runs — pin `3.14`.
3. Both — a matrix in the starter, as this repository's own pipeline has.
4. No pin — `python:3` and `python-version: "3.x"`, whatever the runner's newest is.

## Decision outcome

Option 2.
Option 1 is what the floor is for and not what a reader of a starter wants: a project starting today and free to choose is handed the oldest interpreter that still works, and the floor exists so that a project *not* free to choose is not shut out.
Option 3 doubles a gate that answers one question — is the specification consistent — for a target that has no stake in our compatibility range; the matrix belongs in the pipeline of whoever promises the range, which is this repository.
Option 4 drifts into a version nobody has run the tooling on the day the runner's default moves, which is the defect being fixed here, deferred.

### Consequences

A project installed before this keeps `3.12`: a starter is written once and nothing overrides it (`FR-INIT-290`), so the change reaches new installs only, and the upgrade note says what one line to edit.

The four copies are held together by nothing.
The number has to move whenever the gate's newest moves, and a copy left behind is invisible — the same shape `INV-SPEC-110` exists for.
A requirement that compares each starter's pin with the versions the pipeline installs is the fix, and is the maintainer's to approve; until it exists, this record is the only place that says the four are one fact.
