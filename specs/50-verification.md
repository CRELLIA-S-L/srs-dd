# Verification

How the methods in the `verification` field are carried out in this repository.

| Method | What it means here |
|---|---|
| `T` | An automated suite in `tests/` asserts it. The suite is named in the requirement's `tests` field |
| `D` | Demonstrated by running the tool and observing the result |
| `I` | Inspection of the file named in `code` — used where the requirement is about the content of a document or a procedure rather than executable behavior |
| `A` | Analysis or measurement, with the reasoning recorded next to the requirement |

## The suites

| Suite | Covers |
|---|---|
| `tests/line-width.sh` | Not a suite: the gate `FR-CI-100` names as its own code, refusing a source line wider than 120 columns that no string literal on it answers for |
| `tests/notice.sh` | Not a suite: the gate `FR-CI-170` names as its own code, refusing a file of code this repository keeps that does not say in its first lines who holds the copyright and under what licence — the starters under `ci/` aside |
| `tests/spec-check.sh` | This repository's own specification passes strictly, and the committed matrix matches what the checker generates now |
| `tests/installer-smoke.sh` | Fresh install, upgrade, dry-run honesty, each of the seven kinds of precious file and what `--force` does to it, the exit code of a target the checker rejects, hook coexistence, the map check the installed pipeline carries, the bets the hook names on a commit that changes only code, payload isolation |
| `tests/adopt-smoke.sh` | Adoption of a non-English specification, transactional rollback, dry-run/real parity, refusal on markdown without requirements |
| `tests/view-smoke.sh` | Every viewer query mode, the areas with what each holds, the browser it opens the page in, and the page: content, the documents that carry no requirements, search and filters, the dashboard's census and gap lists, escaping, no CDN, determinism, no bytecode left behind An open question is read by the same reading: its own fields and none of the thirteen a requirement has that it has not, what is being asked and what has to be decided as two fields with each marker taken off, a field of the other kind asked for by name answered with the one sign, the records its links name brought with it, and an identifier nothing holds said in the words of the kind it names |
| `tests/cli-smoke.sh` | The command: dispatch by the first argument, the printed list of operations, the exit codes, the machine-readable form of an answer, discovery of an operation placed in the directory with the published type and a relative import, the three failures discovery introduces, no bytecode left behind, and a run from a copy with nothing installed |
| `tests/lint.sh` | The lint rules the project declares, over the engine and the executable: the rules themselves, the formatter, and a fixture outside the tree proving a retired construction is refused |
| `tests/engine-imports.sh` | The direction of every import inside the engine's package: that no module reads the package it sits in, both spellings of such an import and the relative one |
| `tests/floor.sh` | The lowest Python the project supports: every tool of this repository parsed on it, and the engine imported, asked for an answer and answering |
| `tests/engine.sh` | The engine through its own classes: the published type and what it refuses where a class is written, the answer in both forms, the register's refusal of a name claimed twice and its order, discovery of the shipped operations, and one call's answer, exit code and streams |
| `tests/checker-rules.sh` | One fixture per checker rule: the exit code and the message for a broken specification, the refusals that happen before one is read, and for the second kind of record this specification holds — a question with a status the format does not allow, one missing a required key, one settled naming nothing that settled it, one naming a requirement the specification does not carry, one naming an area the project never declared, one naming a decision the project does not record, one carrying a key the format does not name, a question with nothing wrong, and an entry that is no question at all |
| `tests/upgrade-smoke.sh` | Upgrading a project from an older framework, the version transition and the notes it prints |
| `tests/baseline-smoke.sh` | Freezing a baseline in a target and in a clone, including a hand-written row and a history too shallow to hold one |
| `tests/release-smoke.sh` | Preparing a release: refusals, the dry run, that nothing is committed or tagged, and that no command this repository ships writes git history |
| `tests/grounds-rules.sh` | One fixture per rule of the grounds checker, including the three that pass silently when the rule under them is deleted: an unclaimed requirement stays quiet, two bets on one requirement speak, and a lowered rule stops failing without stopping being computed |
| `tests/grounds-check.sh` | This repository's own register passes strictly, its committed dashboard is what the records say now, and a run leaves every authored record untouched |
| `tests/arch-rules.sh` | One fixture per rule of the architecture checker, including the ones that assert the checker stays quiet — the `silent` calls in it, which pass for the wrong reason if the rule under them is deleted and are marked where they stand rather than listed here |
| `tests/arch-doc.sh` | One fixture per section of the architecture document, each asserting both states — what the section says when there is something to say and what it says when there is not, since a generated document reads as complete either way |
| `tests/arch-check.sh` | This repository's own layer passes strictly, its committed map is what the elements say now, and a run rewrites the map and nothing else in the layer |
| `tests/dates-smoke.sh` | The migration that writes requirement blocks over a whole specification: the date it writes is the one the history holds and not today's, a second run costs nothing, and where the history cannot be read it refuses rather than inventing one |
| `tests/set-smoke.sh` | Writing one field of one record, addressed by its identifier: the value lands where the field stands or is appended where it did not, every other field of that block and every line of the record below it are byte for byte what they were, a list field is written as a list and may be cleared, a value the format cannot hold is refused before the file is opened, the address is answered before the value, and a question is written by the same operation — settled by two field writes, refused a field of the other kind with the kind named, and refused an identifier no record carries |
| `tests/new-smoke.sh` | Writing a requirement: the number is the next free one its type holds in the area, the file is the one whose range takes it or the one the standard's map names, the date is the day of writing, the identifier comes back, an undeclared area is refused with nothing written, the operation's map of files is held against the standard's own table, and a requirement written beside an existing one takes a number between the two and stands where that one ends rather than at the end of its file, where a neighbour one step away, one the specification does not hold and one that is no identifier at all are each refused; and the first file of a type and area the project keeps none of is opened with the heading a file of that type carries elsewhere, while a type the project words nowhere is refused with the reason and nothing opened |
| `tests/areas-smoke.sh` | Declaring an area: the declaration is written under the area's name as an object carrying the sentence that says what the area holds, every other key of the configuration is written back as it was, the answer names the area and not the file, the checker and the reading of what the specification is divided into both take the new area, and a name outside the grammar, a name the checker would lose under a directory it skips, an area already declared, a declaration with no sentence, a sentence of spaces and a sentence with no area to put it under are each refused with the file left as it was |
| `tests/docs-commands.sh` | Every command the documentation names with a flag is one the tool accepts |
| `tests/docs-content.sh` | What the landing page derives from the repository is held to it: its headings, its example requirement, its skills table, its map of the top level, the installer's exit codes, and every relative link in `README.md` and `docs/`, and every list of this repository's tools |
| `tests/cite-eval-smoke.sh` | The citation evaluation scores canned answers exactly and refuses to run with no agent to ask; the live run is a measurement, not a suite |
| `tests/proc-eval-smoke.sh` | The procedure evaluation reads every shipped scenario against the specification as it stands, accounts and scores a trace exactly, refuses a malformed scenario, and stops with no agent to ask |
| `tests/skill-budget.sh` | Every shipped procedure, and each agent guide, fits its budget of words, on its own and with what it tells the reader to open first |
| `tests/skill-instructions.sh` | Every shipped procedure still names the commands, articles, files, procedures and instructions its list says it must |
| `tests/instruction-operations.sh` | Nothing the framework writes for a reader to follow tells them to run a tool the command reaches, over the tools read off the operations themselves, so a tool that gains an operation is covered the day it does |
| `tests/plain-instructions.sh` | No figure of speech this list has taken out of the shipped instructions has come back; a ratchet, which cannot judge a figure nobody has written yet |
| `tests/report-eval-smoke.sh` | The report measurement totals canned verdicts as they say, names a verdict it cannot read instead of scoring it zero, and refuses where there is no agent to ask |
| `tests/guide-parity.sh` | This repository's guides and hook carry every rule their shipped counterparts state, and the decision template has one copy |
| `tests/pipeline-suites.sh` | The pipeline runs every file in `tests/` as a step of its own, this table names every one of them, and `.gitattributes` pins every file a shipped gate compares byte for byte |
| `tests/standard-rules.sh` | Each of the three standards names every rule its checker reports by name, with what it reports, and the specification's *Annotations* section every annotation rule |
| `tests/standard-sections.sh` | Each section a standard is the only home of a rule in still carries the words that rule is stated in; a ratchet over prose, which holds the sentence the standard was given rather than every way of saying it |
| `tests/standard-vocabulary.sh` | The standards name the values their tools define — types, methods, unread files, the register's and the layer's vocabularies and configuration, the specification's configuration keys, the severities — every copy one file keeps of a list another defines matches it, the viewer's tables cover the checker's vocabulary, and every account of what an upgrade leaves alone names each kind |
| `tests/code-field-sets.sh` | The requirements its table names as claiming a set — every procedure, every Python tool, every command, the procedures that name records, the tools that read or order identifiers — name every member of it in their `code` fields |
| `tests/suite-smoke.sh` | Recording what a file of checks covers: the pair is written as a row where the table ends or replaces the sentence of the row that file already has, the answer names the file and not the document, every other line comes back as it was, a pipe in the sentence is left to the table, a root declared with a separator on the end reaches the file under it, and a path under no test root, a path that is no file, an empty sentence, a sentence breaking across two lines and a document holding no such table are each refused with the document untouched |
| `tests/unwritable.sh` | A file of the specification the system will not open: each operation that writes one — a field, an area, a requirement, what a check covers — answers a refusal in its own name that names the file and the reason the system gave, exits by the code for a call that could not run, leaves the file byte for byte what it was, and fails with no traceback; and a file the project does not keep yet, in a directory that is not open to it, is refused with nothing created |
| `tests/ask-smoke.sh` | Writing an open question: it takes the next free number no question carries — counted over the archive as well, where a settled one keeps its number — the operation writes the block itself with the day and what the call said it is about, what is being asked lands under it, the line saying the document held none is taken out by the first question and never again, and a call carrying nothing, a title with nothing under it and a record neither this specification nor this project holds are each refused with the document untouched |
| `tests/archive-smoke.sh` | Moving the questions a project has settled out of the way: a settled one leaves the document of open questions whole and lands in the archive under the heading that document carries, one still open and one withdrawn stay where they stood, the answer names what moved and nothing else, a second run appends rather than opening the archive again, a number the archive holds is still taken by a question written afterwards, the moved question is still read by its identifier, and a document with nothing settled in it is answered rather than refused and writes no archive |

Every file in the table runs in CI, one step each, and locally through `tools/ci_selftest.sh`, which executes everything in `tests/` rather than a copy of it; `tests/pipeline-suites.sh` holds both the pipeline's steps and this table to the directory.
`tests/line-width.sh` is among them and is not a suite — it proves no requirement, it is the gate FR-CI-100 names as its own code, and it runs here because this is where the gate already runs.

## Recorded measurements

| Requirement | Measurement | Date |
|---|---|---|
| NFR-CHK-010 | 90 ms wall clock at 500 requirements, after the rules of 0.22.0 — the design-mode and move readings, forbidden dependencies, interface conformance, the ground under a part. A harder fixture than the rows below it: each of the 500 is annotated in a file of its own, depends on the one before it, and is named by a suite, so the pairing and link rules all run (`--no-write`, Python 3.14, Apple silicon; three runs: 90, 100, 90 ms) | 2026-10-06 |
| NFR-CHK-010 | 50 ms by the same method, after the two pairing rules were added — every file a requirement names checked for its back-reference, every scanned file checked for being claimed at all, with all 500 requirements annotated in the fixture | 2026-08-14 |
| NFR-CHK-010 | 52 ms by the same method, after five rules were added — the required-key and retired-key checks, the two reports on tests and links, and the routing that gives every rule a severity | 2026-08-11 |
| NFR-CHK-010 | A generated specification of 500 requirements validates in 45 ms wall clock, interpreter startup included (`--no-write`, Python 3.14, Apple silicon) | 2026-08-06 |

Newest first, as in the baseline log.
A measurement is not replaced when it is retaken: the older row is what the newer one is a change from.

## Known gaps

The checker's rules are no longer among them: `checker-rules.sh` carries a fixture per rule, and an audit that asked of every fixture "which change to the code would redden it" closed what remained — the clauses a rule states and a single fixture never reached.
Two gaps outlived that question, and for opposite reasons: one cannot be reached without a dependency this project does not have, the other cannot be reached without staging the failure the fixture would then be asserting.

**What the page does in a browser.** Gestures, and the following of a link, are asserted as markup and handlers: their presence is proved, their working is not.
The suites run no browser, because none is a dependency of this project.
Inspection is the method here, decided 2026-09-20: a headless browser is a dependency this project does not have and `NFR-SPEC-010` keeps out, and the suites assert what a text can see — where the pointer capture is taken, that the handlers and the stage are in the page.

**Adopt past its point of no return.** A step failing after the checker is in place reports partial completion and exits 1; reaching it needs a fault injected into the installer, and a fixture for that would assert the injection rather than the behaviour.
The exit code itself is covered from the other direction — an upgrade returning the target checker's verdict.
