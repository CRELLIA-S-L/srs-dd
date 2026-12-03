# Verification

How each verification method is carried out in this project.

| Method | Meaning here |
|---|---|
| `T` — test | Automated test in the repository, path listed in the requirement's `tests` field |
| `D` — demonstration | Manual scenario; describe the steps and the expected observation |
| `I` — inspection | Reading the code or configuration confirms conformance |
| `A` — analysis | Reasoning, measurement, or modeling; link the write-up |

Implemented or partially implemented requirements with an empty `tests` field appear in `90-traceability.md` under “Requirements without listed tests”, whatever their method — as a reminder to either add the test or record how the check was performed.

Test files may additionally carry `verifies:` annotations — see the Annotations section of `srs-dd/standard.md`.

## Checks

| Check | Covers |
|---|---|
| *a file of checks* | *what running it establishes* |

`srs-dd/spec checks` runs every file this table names, each in a directory of its own.
A row is written by `srs-dd/spec suite <path> --covers <text>`.

## Recorded measurements

| Requirement | Measurement | Date |
|---|---|---|
| *ID* | *what was measured, and how* | *YYYY-MM-DD* |

Newest first.
A measurement is not replaced when it is retaken: the older row is what the newer one is a change from.
