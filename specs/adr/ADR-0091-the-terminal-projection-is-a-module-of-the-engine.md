# ADR-0091 — The terminal projection is a module of the engine, and the colour goes with the tool

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-DB-020, FR-VIEW-010, FR-VIEW-040, FR-VIEW-050, FR-VIEW-240, FR-VIEW-320, FR-VIEW-370, IF-VIEW-010

## Context and problem statement

`ADR-0090` settled where a tool's library half lives: a module of the engine, with the plugin holding the call.
The viewer is the awkward one of the four. It is not a command with a library under it but eleven readings — the counts, a listing, a card, where a requirement is realized, the regions behind those places, a tree, the gaps, a comparison, a citation, the vocabulary, the page and the drawing — and the engine already performs all eleven as operations by running the tool and collecting what it printed.
Two things had to be settled to move it: where the composition of a reading lives, since both front doors perform the same eleven; and what becomes of the terminal colour, which the tool applies when it is writing to a terminal and an operation's answer cannot, because an answer is a value the command writes afterwards.

## Considered options

1. The projection is a module of the engine, with the compositions on it, and both the operations and the tool's flags call them.
2. Each plugin holds the composition of its own reading, and the tool keeps its dispatch; the shared printers alone are the module.
3. The tool keeps everything until its last caller goes, and the operations go on running it as a child.

## Decision outcome

The first. `srs_cli/view.py` holds the `Writing` an answer is made in, the `Terminal` a reading is projected into, the `Written` it is written out as a file by, and the compositions each reading is: eleven operations perform them and so do the tool's flags, which is one implementation with two front doors rather than two of one behaviour.

The second was measured against what it would duplicate: the branch wiring of `summary`, the listing with the question about one line of a file in it, and the four readings of a single record are the places the two front doors would have drifted, and the suites exercise the tool's half, so the drift would have been found from the wrong side.
The third is what the release before this did, and it is what this move was for: a reading cost a subprocess, and the answer came back as text nobody could ask a question of.

The terminal colour is dropped rather than carried into the answer.
Nothing in the specification asks for it; the command has never coloured anything, because an operation returns an answer and the one place that writes puts it on a stream it does not inspect; and every reading reaches a person through the command now. Colouring the answer by whether this process's stdout is a terminal would have put escape sequences in a value that is also compared, embedded and written to files.
What is lost is bold and dim on a tty for whoever still runs the tool by its path. What is kept is that every reading is the same text wherever it is read, which is what the suites have always held it to.

### How it works

`Writing` collects the lines of an answer and the lines that belong beside it, and hands back the `Answer` the command publishes. `Terminal` and `Written` take one reading of the model and that writing; every method is one reading. `view.answered` and `view.produced` perform a reading and answer for it, so the guard every one of them shares — a project with no `specs/` — is written once, and the second of the two also turns a mistyped output path into a sentence.
A plugin is the call: it declares its flags and asks for the reading, which is one line in nine of the eleven.
`ADR-0079` is what this replaces for the viewer: a reading no longer fills the call its flags would have made, because there is no flag between the operation and the reading. That shape stays in force for the two layers' checkers, which the command still reaches that way.
The tool keeps its flags, its usage and its exit codes, and performs the same methods. It stays until the two layers' checkers stop reading the requirement model by running it; `IF-VIEW-010` is what they run it for.

## Consequences

Where it helps: a reading is a call with a signature rather than a process, and the eleven operations hold 1 to 6 lines each instead of a delegation.
What it costs: the tool and the operations both compose the same readings through one module, and the tool's own dispatch is the second reader of it until it goes.
What to watch: the day `srs_view.py` is deleted, nothing in the engine changes — the flags go and the module stays.
