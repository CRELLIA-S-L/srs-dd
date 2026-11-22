# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions are framework releases, tagged `vX.Y.Z`; the same number is embedded in `srs-dd/tools/srs_cli/read/parse.py` as `__version__`, re-exported by both checkers, and stamped into every file the installer writes.

<!-- Format contract, relied upon by tools/srs_init.py when it reports an
     upgrade: a version section starts with `## [X.Y.Z]`; the lines after a `### <heading>` heading, up to the next `##`/`###`, belong to it.
     `### Upgrade notes` is printed in full; `### Added` and `### Changed` are printed one line per `- ` entry, so keep every entry's first sentence self-contained.
     Keep that shape. -->

## [0.26.0]

### Added

- An open question is a record the engine writes, reads and checks. It has the shape of a requirement — a heading carrying `Q-<NNN>`, a metadata block, what is being asked and the decision it needs — with `status` of `open`, `settled` or `withdrawn`, `about` for the records it is a question about and `settled_by` for what answered it. The checker reports a question that lacks a required key, carries a value the format does not allow, is settled and names nothing that settled it, or names a record the project does not hold; an entry that is not a question is read as nothing, so a document written before this shape existed reports nothing. A second kind of record is a declaration beside the first rather than a second engine: what each kind must carry, what it knows, which of its fields hold a list and which sets its values come out of are declared once, and the one parser, the one object that says what a field may hold and the operation that writes a field read both (`IF-SPEC-070`, `FR-CHK-360`, ADR-0106).
- A question is written by an operation. `srs-dd/spec ask` takes the title and what is being asked on the standard input, gives it the next free number no question of the project carries — counted over the archive as well, since a question moved there keeps its number — writes the block itself with the day and whatever `--about` named, and answers with the identifier. The line a freshly installed document carries to say it holds none is what the first question takes the place of, and the five procedures that told an agent to write into that file by hand now name the operation (`FR-SPEC-200`).
- A record nobody has seen is deleted or renumbered by an operation. `srs-dd/spec drop <ID>` takes a record whole out of the file it stood in and `srs-dd/spec renumber <ID> --to <NNN>` moves it to another number, into the file that number belongs in, with its block and its prose; both leave the records around it byte for byte and no gap where it stood. Both are refused for a record the history of the project carries, because an identifier is immutable once anybody could have written it down, and the refusal names the lifecycle — `withdrawn`, or `superseded` with the successor named — rather than only saying no. Publication is read as the heading of that record in any commit of any branch under the specification's own files, so a number standing in another record's reasons or in a suite's fixture is not the record; where git is asked and cannot say, the call is refused rather than taken, and a project outside git has published nothing (`FR-SPEC-240`, `FR-SPEC-250`).
- What a record says is rewritten by an operation. `srs-dd/spec rewrite <ID> <PART>` replaces one part of a record's prose with the text on the standard input — `statement` or `rationale` of a requirement, `statement` or `decision` of a question, named as a reading prints them — leaving every other part of that record, its block, its heading and every record around it as they were. The marker opening a rationale or a decision is the operation's and keeps the punctuation the record already carried, a part the record has none of is written under the part before it, and the text arrives on the standard input because what a record says runs to paragraphs. Which record an identifier names is now one object in the operations' shared base rather than one per operation that writes, and each kind of record declares the parts of its prose beside the fields of its block (`FR-SPEC-230`, `FR-SPEC-080`).
- A term of the glossary is written by an operation. `srs-dd/spec define <TERM> --means <text>` writes the pair as a row of the glossary's table of terms, replacing the meaning that term already had and leaving every other row where it stood; the table is found by its shape — two cells under a separator of two columns — and never by the words above it, so a project whose glossary is in another language is written into as readily as one in English, and the row a starter carries to show the shape of a row is what the first term written takes the place of. A term or a meaning of no characters, one breaking across two lines, a glossary whose table nobody opened and a project with no glossary are each refused with the file untouched (`FR-SPEC-220`).
- A decision is recorded by an operation. `srs-dd/spec decide --status <word> [--about <ID>,…]` takes the title and the record itself on the standard input, gives it the next free number of the decision log and answers with the identifier, writing the head itself: the heading a decision is found by, the status the call gave, the day, and a related-requirements line only where the call named requirements. The status is asked for and never defaulted, because the format fixes no words for it and cites it as written — a default would be an English word in the records of a project that writes none — and the file name is the identifier with the title in the project's own word characters, cut at a word, while the number in the heading stays the record's name. A call with nothing on the standard input, a title with nothing under it, a status of no words, a record the specification does not hold and a file already standing where the record would go are each refused with the log untouched (`FR-SPEC-260`, ADR-0107).
- A setting of the configuration is written by an operation. `srs-dd/spec setting <KEY>=<VALUE>` writes one key and leaves every other as the file held it: a list takes its items comma-separated, a count takes digits, and what a rule costs is written under the rule's name as `rules.<rule>=<severity>`. What a value may be is not declared a second time — the candidate configuration is handed to the reading every other call of the command constructs, so an unknown rule, a severity that is no severity, a lexicon list that may not be empty and a form an earlier version of the format used all come back in the sentence the next check would have printed. A value of no words takes the key out only where the format reads its absence as a state of its own — a count the project does not state, a rule nobody priced — and the answer says that it did; everywhere else an empty value is written as one, so no default stands in the name of what the caller asked for. This operation and the one that declares an area open the configuration where a project has written none, which is what lets a hand-copied install be instructed as operations rather than as a file to write by hand; the areas keep their own operation, so one key has one way in (`FR-SPEC-270`, `FR-SPEC-280`, ADR-0108).
- The questions and the decisions are listed by readings of their own. `srs-dd/spec questions` prints every question the project holds — the settled ones of the archive among them, since a settled question keeps its number and is still read by it — with the three statuses the format fixes tallied beside the count; `srs-dd/spec decisions` prints the decision log, ordered by number, with each status as the project wrote it and no tally, because the format fixes no words for it. Both take `--status <word>`, an exact word in whatever language the project writes, and both answer a line per record in the form a citation takes, so a line of either is what a report naming that record owes its reader. Until this the open questions were read by opening the document and the journal by reading file names, which was the one index it had (`FR-VIEW-510`, `FR-VIEW-520`, ADR-0109).
- A record of the architecture layer is written by an operation. `srs-dd/spec arch --add <KIND>` takes a part, a move or a form on the standard input, gives it the next free number of its kind — counted over every file of the layer, since which file a kind lives in is a convention a project may have moved — and puts it in the file the layer keeps that kind in, opening that file with a heading of its own where the project had none. What the block must carry is read from the layer's own declarations rather than declared a second time, so a record this writes is one the next check reads without a word, and five refusals leave the layer as it was: a kind that is none of the three, nothing on the standard input, a record with no metadata block, a block missing a key the layer requires, and a project that keeps no layer. The draft cut now names the operation instead of asking for a paste into the file, and the harvesting procedure writes each approved record through it. Nothing of what a record says is the operation's, and a status moved from `proposed` to `built` is still a call somebody makes on purpose (`FR-ARCH-1005`, ADR-0110).
- A measurement is appended to a hypothesis by an operation. It is the one write the grounds register permits: `srs-dd/spec grounds --measured <H-NNN> --value <v> --sample <n> --verdict <supported|refuted> --by <who>` appends the row under the evidence table the record carries — found by the one column only that table has, and after the last row already there — opening the table with the heading the format declares where the hypothesis carried none, and taking the day of whoever ran it unless `--on` names one. Eight refusals leave the register byte for byte: an empty cell, a date that is no date, a value or a sample that is no number, a verdict that is neither of the two, a cell carrying the character the table is made of, a record the register does not hold, a record that is not a hypothesis, and a project with no register. `CON-GND-030` was narrowed for exactly this and nothing else: editing a record stays forbidden, the status a hypothesis carries after a measurement is still a person's, and a new record is still authored rather than written (`FR-GND-590`, ADR-0111).
- A finding about a requirement names the requirement, not its file. Twenty-six findings of the specification's checker opened with the file and the line the record stands at; they now open with the identifier, which is what the record is addressed by everywhere else. Four keep their place, because the file is what they are about: an identifier that is no identifier and one used twice, a number past the thousand its file holds and one outside the range its file's name states. A finding about a line of a file — an annotation — keeps its place too, having no identifier to be addressed by. The architecture layer's two findings about a requirement — realized and carried by no part, approved and answered for by none — open with the identifier too. `tests/finding-address.sh` reads the whole output of the specification's checker rather than one message, so a finding written later is held to this on the day it is written (`INV-SPEC-200`, ADR-0112).
- A section of a prose document is written by an operation. `srs-dd/spec rewrite <DOCUMENT> <SECTION>` replaces the body of that section with the text on the standard input, where the document is `glossary`, `introduction`, `overview`, `verification` or `constitution` and the section is the heading that document carries — in the project's own words, since this repository writes `## Purpose` where a target's starter writes `## 1.1 Purpose`. The same operation still rewrites a part of a record by its identifier, and what tells the two apart is the grammar of an identifier. Six refusals leave the document as it was, among them a section that holds other sections and a body holding a table the operation that writes its rows writes. Which files are the prose documents is declared once, where the rest of what the format knows about its files is declared (`FR-SPEC-290`, ADR-0113).
- An article of the constitution is written by an operation. `srs-dd/spec article --reason <text>` takes the title and what the article obliges on the standard input, writes it under the next free number no article of that project's constitution carries, and records the amendment the file owes in the same call: the version raised a minor step, and a line carrying the day, that version and the reason, in the place the file's newest dated line holds and under the label that line carries. The number, the depth and separator of the heading and that label are the project's and are read off the file, because `SRS-DD-ART-130` numbers a project's articles by the project alone and the framework ships no constitution at all. Six refusals leave the file byte for byte: a project that keeps no constitution, nothing on the standard input, a title with nothing under it, a reason of no words, a reason over two lines, and a file carrying no version to raise. The constitution leaves the prose documents the operation that replaces a section accepts, so an article is no longer replaced as prose and a project that keeps none is no longer told it lacks a document (`FR-SPEC-300`, ADR-0115).
- A recorded measurement is written by an operation. `srs-dd/spec measured <ID> --says <text>` writes what was measured of that requirement as a row of the verification document's table of recorded measurements, above the rows already there, with the day of whoever ran the call unless `--on` names one. The table is found by the separator of three columns, which is what only it has in that document, and the row a starter carries to show the shape of one is what the first measurement takes the place of. Newest first, and a measurement retaken is a row of its own rather than a correction of the old one: the row below is what it is a change from. The section is the format's from here — the starter a target receives carries it, with its table and the two sentences under it — because `SRS-DD-ART-050` has verification by demonstration, inspection or analysis carried out as this document describes rather than by assertion, and the framework shipped nowhere to record it. Seven refusals leave the document byte for byte: a document holding no such table, a word that is no identifier, a requirement the specification does not hold — resolved by the operation, since nothing reads this table afterwards — nothing said of the measurement, a sentence breaking across two lines, a day that is no day, and a project that keeps no verification document (`FR-SPEC-310`, ADR-0116).
- Every instruction to change a file of the specification names its operation. The last two written the other way were about the decision log and the configuration; eight acts had none when the rule was written, and the lists both guides and every procedure are held to are what keeps the operations named (`INV-SPEC-210`).
- The settled questions are moved out of the way by an operation. `srs-dd/spec archive` moves every question whose status says it was settled into the project's archive, under the heading the document they left carries, leaving the open ones where they stood and answering with the identifiers it moved; a second run appends, a number it moved stays taken by the operation that writes a question, and the moved record is still read by its identifier, because nothing under `archive/` is read for requirements and this reads it for questions alone. A question that was withdrawn rather than settled stays in the open document (`FR-SPEC-210`).
- A field is written into any record, not only a requirement. The operation that writes one field by identifier finds the record among the requirements and then among the questions, refuses a field of the other kind with the kind named, and spells a list field as that kind declares it — so a question is settled by writing its `status` and its `settled_by`, and needs no operation of its own (`FR-SPEC-080`).
- What a file of checks covers is written by an operation. `srs-dd/spec suite <path> --covers <text>` writes the pair as a row of the verification document's table, replacing the sentence where that file already has a row; the table is found by what its rows hold rather than by the words of a heading, so a project whose document is in another language is written into as readily as this one, and a path under no declared test root, a path that is no file, an empty sentence and one breaking across two lines are each refused with the document untouched (`FR-SPEC-190`, ADR-0104).
- A file the system will not open is refused rather than raised. The call is answered in one place and that place now answers an error from the file system as a refusal naming the operation, the file and the reason the system gave, with the exit code published for a call that could not run at all. Every write of every operation that writes a file of the specification was unguarded before this, and a document whose permissions forbid writing gave a traceback; nothing is written on such a refusal, because a write opens its file before it truncates anything (`INV-SPEC-220`, ADR-0105).
- A procedure claims its act where the choice is made. The description of the build, review and commit procedures opens with the moment it is invoked, says that it comes ahead of any general procedure of the same kind, and a procedure whose act is part of another's names that other — `srs` names the build procedure it is one pass of, and `srs-check` names the review whose passes include it (`FR-SKILL-730`, `FR-SKILL-740`, `FR-SKILL-780`).
- The guide says when a procedure is invoked, not only which. Rule 12 gained the moment the act begins — the first step of the work, the report that calls work done, the message of a commit — and rule 13 was added: a step the procedure asks for and nobody carried out stops it, rather than being named on the way past it (`FR-SKILL-750`, `FR-SKILL-790`).
- The per-agent entry file names a procedure for every act. The file the framework ships names the build, review and commit procedures beside the specification one, a project that kept its own is told what it lacks, and where the installer did not write the target's it reports which of them that file does not name, with the line the shipped one carries for each (`FR-SKILL-760`, `FR-INIT-400`).
- Whether a fresh agent reaches for the project's procedure is measured. Three scenarios put the build, the review and the commit act in the ordinary words each arrives in, naming no procedure, and the set is held to having one such scenario per contested act — a prompt that names the procedure measures what it costs once chosen and nothing about whether it would be (`FR-SKILL-770`).
- A description names the moment another procedure reaches it. Six procedures are called for at a moment that arrives mid-task rather than as a request — authoring, from work that finds behaviour nothing describes; a bet, from the authoring dialog; an audit, before a baseline is frozen; mining, after an install into a repository that already has code; a baseline, while a release is cut; and recovering the forms inside a part, from code that has none — and each of those descriptions now names its moments beside the request (`FR-SKILL-800`).
- The guide names the authoring procedure where it asks for a requirement. Rule 9 asks that a rule the conversation settled be offered as a requirement and now says what to offer it with; the region had never named `srs-new`, in any rule or list (`FR-SKILL-810`).
- The framework carries a procedure for working while the maintainer is away. `srs-drive` states the standing authorisation it runs on in the maintainer's own words and runs nothing outside them, takes one item at a time from the project's own backlog, treats a decision the method reserves — approving a requirement, a withdrawal, a release version, anything irreversible or outward-facing — as a block rather than a judgement call, records every decision it took alone with the alternative it beat, puts a blocked item down with its loop closed before taking the next, and commits each item it finished unless the maintainer's words withheld the commit (`FR-SKILL-820`, `FR-SKILL-830`, `FR-SKILL-840`, `FR-SKILL-850`, `FR-SKILL-860`).
- A test a pass added is seen to fail before the pass closes. The build procedure runs a new test before the code that satisfies it exists, or takes that behaviour out and runs it again, and records in the pass's line of log the change it failed against — naming the change instead of observing it is the audit's standard, which the audit has because it runs nothing (`FR-SKILL-870`).
- The commit message's body says what changed, not how the work went. A reason goes in only where the change does not show it, the body is left out where the title says all of it, and the kinds that made messages long — the passes, the checks that passed, the options dropped, the requirement's rationale restated — are named as what does not go in; a caveat is a fact about the change and stays (`FR-SKILL-880`).
- A directory a tool chose for its output ignores itself. The page tool has written a one-line `.gitignore` into `.srs-site/` since the page existed and nothing in the specification obliged it; the rule is written now, `tools/srs_proc_eval.py` does the same for the traces it keeps, and `.srs-eval/` left this repository's own ignore list. A path the caller named is still left exactly as they named it (`INV-SPEC-140`).
- The unattended run counts its queue again after every item. A run used to work the list it wrote before the first item and stop where that list ended rather than where the work did — a dependency it built itself left its dependant parked, a block it wrote into the open questions was an item nobody took, a requirement it authored was approved and unbuilt. An item already put down is read again against what has changed and taken up only where the change that makes it takeable can be named, which is not the same as judging the block again: a decision the method reserves does not become the run's by being read a second time, and what a second reading may resolve is a block put down out of caution. The stop condition is the recount adding nothing, and the report says which of the four stop conditions ended the run (`FR-SKILL-890`, `FR-SKILL-900`).
- Where the unattended queue comes from is a requirement rather than a habit. The procedure has asked since it was written that the queue be written from the project's own backlog, as its tooling and its open questions report it, and not from a search over the repository; no statement obliged it, and the two requirements above rested on a queue nothing in the specification established (`FR-SKILL-910`).
- A decision and the requirements it names link both ways. The published model carries every decision the specification holds — its identifier, its title, its file, its status and the requirements its related-requirements field names — a requirement's card on the page names those decisions as links to the records, and the architecture layer resolves an element's `decisions` and a move's `adr` through that index, by the identifier each record's own head carries rather than by the name of its file (`IF-VIEW-020`, `FR-VIEW-425`, `FR-ARCH-870`).

- The project's one language is stated in the standard. It had lived as one sentence in the `srs` procedure; every record a project writes — statements, titles, rationales and the records of both optional layers — is in the one language its lexicon defines; the rule stands under *Configuration* beside the lexicon it is anchored to, scoped to `specs/` and the two layers, with a quotation and the words the format fixes excepted, and `docs/multilingual.md` carries it for whoever is choosing a lexicon (`INV-SPEC-150`, ADR-0063).
- A decision record is bound to the decision it records. *Workflow* says what the record holds — the problem, the options, the path and why it beat its neighbour, the mechanism where the path was one, the consequences, each said once — and that what a requirement, the code or another decision already holds is reached by its identifier instead of said again; the template carries the bound as a comment, so a record that forgets to delete it carries nothing that is not about that decision (`INV-SPEC-160`).
- The checker reports a requirement a decision names and nobody carries. It reads the related-requirements field of every decision under `adr/` — the field, never the prose, which quotes identifiers as examples — and warns where an identifier resolves to nothing, naming the decision and the identifier; no status is read, because a decision names what it named when it was decided, so a superseded or withdrawn requirement still resolves. The cost is `warn`, which a rule may only arrive at if it reddens nobody's gate on the upgrade that brings it: measured over this repository and the six projects installed from it, 381 records, 352 carrying the field, not one identifier failing to resolve (`FR-CHK-310`, `IF-SPEC-030`, ADR-0064).
- A `DB` area opens for a single command over the specification. Twelve requirements, none of them built when the area was written: one command that performs the operation its first argument names, coverage of every operation the shipped tooling offers, the printed list of operations, discovery of operations as modules in the payload's own directory, the published abstract type a module contributes through, the three failures discovery introduces — a module that yields no operation, the operations that must survive it, a name two modules claim — the exit codes, a machine-readable form of every answer, no bytecode left where the command ran, and no installation step. The hypothesis the work rests on is written with its population, threshold and term, and three bets name it (`FR-DB-010` through `FR-DB-080`, `IF-DB-010`, `IF-DB-020`, `IF-DB-030`, `NFR-DB-010`).
- The command is built, with the first two operations behind it. `srs-dd/spec` is the executable — it puts the payload's tools directory on the path, switches bytecode off and asks the package for one call's exit code — and `srs-dd/tools/srs_cli` is the package: the surface a module writes against, the register, the operations directory, the call, the writing, and the finder that reaches the older tools by the directory this ships in rather than by a name on the path. `cite` and `vocabulary` are modules in `ops/`, a module declares an operation with one word above a plain class and names no ancestor, the declaration gives that class the published type, and the type refuses one carrying none of its members as the declaration runs — and what a call may contain each operation declares into its own subparser, which leaves the usage, the help and the refusal of a bad call to the standard library (`FR-DB-010`, `FR-DB-030` through `FR-DB-080`, `IF-DB-010`, `IF-DB-020`, `IF-DB-030`, `NFR-DB-010`).
- The command performs the three readings of the specification. `show` prints one requirement, where it is realized, the region each annotation marks, or what derives from it; `list` prints the requirements a set of filters selects, with what each one obliges on request; and `diff` compares the working tree against a revision or a baseline. Each is a module in the operations directory named for the operation it declares, and the readings of one record are one verb with the reading as an option rather than a verb per flag (`FR-DB-020`, ADR-0075).
- The command reaches every answer the tooling offers. Nineteen operations, and the cut follows what a flag does rather than which tool it belongs to: a flag naming a different answer is a verb, a flag saying how the answer is produced is a switch. So the viewer is eleven verbs — `show`, `list`, `diff`, `cite`, `vocabulary`, `summary`, `areas`, `coverage`, `page`, `model` and `graph` — and each of the other shipped tools is one verb carrying its own switches: `check`, `gate`, `dates`, `baseline`, `upgrade`, `grounds`, `arch` and `arch-doc`. The gate's reports are written by the checkers it runs as children of its own, and the upgrade asks a question nobody can answer out of a stream held until the run is over — the two answers the command's own process does not compose, and both are described below. With that the exit codes are settled too — a warning is worth 1 only under `--strict`, and the operation that prices one is the checker. Bytecode is off for the whole of a delegated call rather than for the import that reached the tool: a tool may reach one of its own halfway through a run, as the viewer reaches the page's module when a page is asked for, and the switch it sets for itself had been put back by then (`FR-DB-020`, `IF-DB-010`, `FR-DB-070`, ADR-0076, ADR-0077).
- The command is installed into a project with the rest of the tooling. `srs-dd/spec` and every module of the engine behind it arrive on an install and are refreshed on an upgrade like anything else the framework owns in its directory; the engine is read as a directory rather than as a list of names, so an operation written later arrives without the installer being edited, and what an import left beside the modules is not a module and does not travel. The command keeps the mode it has here, because it is reached by its own shebang as well as through the interpreter and a copy without the bit works one way only (`FR-INIT-420`, `FR-INIT-430`).
- The gate declares lint rules, runs the floor and runs the engine's cases. `ruff.toml` holds the rules over the engine and the executable while `tests/lint.sh` names the paths they govern and proves on a fixture written outside that tree that they bite; `tests/floor.sh` parses every tool on Python 3.9 and imports the engine there and asks it for an answer, where `NFR-SPEC-010` had claimed 3.9 since the first release by inspection alone; and the engine's cases are pytest functions under `tests/engine`, run by a suite like any other (`FR-CI-200`, `FR-CI-210`, `FR-CI-220`).
- A part partly built has a status of its own. A part whose files are all written while an obligation it carries is still open is `partial`, and the layer reads such a record as it reads a built one — it owns the paths it carries, every one of them has to exist, and it answers for the obligations it names — so a project that never writes the word sees no rule read differently; a form takes the status on the same terms, with one reading a grain down, because a partly built form is not held to the symbols it names (`FR-ARCH-315`, `FR-ARCH-935`, `FR-ARCH-330`, `FR-ARCH-960`, `FR-ARCH-780`).
- An element's status outside the vocabulary is refused by a requirement. The check in the architecture checker was enforced and specified nowhere while both the move's requirement and the form's deferred to it; the error names the status it found and the ones the standard names, at the moment its reader is being told the vocabulary (`FR-ARCH-035`).
- A requirement carries the date it was written. `created` is the third key a requirement block must carry, declared in the standard and in the checker's own set, and the authoring procedure writes it with the block, because the only date recoverable afterwards is the day the commit landed; `srs_dates.py` keeps that recovery and is now also the migration for a specification written before the key was required (`INV-SPEC-170`, `FR-SKILL-960`, `FR-SPEC-020`, ADR-0073).
- An adoption is not refused for the one thing it could not have fixed. Where a missing `created` date is the only thing the checker holds against a target's existing specification, the installer carries the adopt through and says so, because the command that writes the dates is installed by the run that would have refused; the offer to date is printed whatever the checker made of the specification, since the run that needs it is never a clean one, and a fresh install's placeholder is dated with the day of the install (`FR-INIT-410`, `FR-INIT-170`).
- A confirmation nobody can give is refused, not waited for. The upgrade shows the version transition, the notes and the file list and then asks, which is the one place this tooling puts something in front of the person before its answer exists; where there is no terminal to read an answer from — a pipeline, a hook, a redirected shell — the run is refused before anything is written and told how a run without one proceeds, which no statement had said and which a wait would have merged with somebody saying no (`FR-INIT-130`, `FR-INIT-440`, ADR-0095).
- No module of the engine reads the package above it. The package arrives grouped into three: `base/` is the command — the published surface a module writes against, the register, the call, the one place anything is written, and where the installation sits — `read/` is what a specification, a register and an architecture layer are read as, and `ops/` is one module per operation with `base/` below it for what they share. `srs_cli/` itself holds nothing a module could import, so every import inside the package goes sideways or down; a suite reads the direction of each one off the files rather than holding them to a list of allowed paths, which would pass the day a module was added at the top (`INV-DB-020`, ADR-0096).
- One module of the command writes, and it is a statement now. Where the calls that put text on a stream are spread over the modules, changing how this tooling writes begins by finding them, and the rule against printing is enforceable only while it is lifted for one file: the lint suite now reads that lift and refuses a second name in it, which would have passed the linter while breaking the rule and been noticed by nothing (`INV-DB-010`).

- A budget in the way of an instruction rises. The numbers in `tests/skill-budget.sh` each carry the reason for them, and the rule they are changed by now stands with them and in the contribution rules: the room is never made by cutting an instruction the file already carries, because the budget is a floor under what the procedures cost and not a design target — and a sentence spent to make room is invisible in a diff that also adds a section. The two other ways out of a full budget are named with it, and neither is cutting: a rule belonging in a standard the procedure already opens is moved there, and a procedure that has grown slack is rewritten shorter (`INV-SKILL-020`).
- The release procedure offers the pass that tightens the budgets. Before a release is prepared, the shipped procedures and both agent guides are read for slack and every budget lowered to where its file then stands — the run is part of what is offered rather than a step taken ahead of the answer, because shortening a procedure is rewriting it and a rewrite nobody asked for lands in the same release as the version bump, where it is reviewed least. Declining is a complete answer, and a release cut on a declined pass is not a defect; it goes before the bump because the number a procedure is held to is the number that travels (`FR-SKILL-620`).
- A run that picks up again reads what it already did out of the repository. Where the conversation carrying an unattended run was lost or summarised, the commits it made, the decisions it recorded and the questions it wrote are read back before any item is taken, and the queue is computed again from all four of its sources — none of it was ever state, and unread it is lost all the same: a run that rebuilt its queue from one source reported no work left while seventy-seven approved and unbuilt requirements stood in that project. Neither the authorisation nor the budget carries across (`FR-SKILL-920`).
- A run that stops for want of work shows what it counted. Where the stop is the recount adding nothing, the report gives what each source of the queue returned at that recount, source by source: the sentence cannot be falsified on its own, since a run that queried one source and a run that queried all four write it the same way, and a zero against a source the maintainer knows is not empty is the one reading that catches it from outside the run (`FR-SKILL-940`).
- A block names the kind that reserves it. An item put down says which of the kinds the method reserves its block belongs to, and an item whose block names none of them is taken rather than put down — naming the kind either lands on one or shows that the decision was the run's, which is what kept one run from stopping over a single number in a configuration file (`FR-SKILL-950`).
- A class that is not an operation is refused where it is written. The word a module writes above a plain class gives that class the published type, so the three members are its obligation rather than a convention and a class carrying no name or no call is refused as the module is read — named, with what it does not carry, while every other operation still answers. The type was reached by a registration beside it until now, which is exempt from every check `abc` makes, so what the type was chosen for was never happening; and a module still names no ancestor, because a base list is a spelling that can be edited and because membership by inheritance publishes whatever happens to carry the members. Nothing is constructed to reach an operation: it holds no state, the state of a run belongs to the objects it makes for that run, and `arguments` and `run` are the class's own calls — so a family may share a reading through a base of its own, which is a plain class nothing declared and therefore no operation (`FR-DB-100`, `IF-DB-030`, ADR-0086).
- The examples the framework ships obey the format they teach. An example of a record is copied and a rule is applied, so an example that breaks the format teaches the break — and the three the framework shipped had drifted from the format each of them documents: the requirement and the open question in the specification's standard and the hypothesis in the register's broke seven lines in the middle of a sentence. Nothing had ever read them: a fenced block is opaque to the checker on purpose (`FR-CHK-110`), which is what keeps an example requirement from being parsed as a real one, and the landing page's example is held from the other end, placed in a project and put through the checker (`FR-DOC-150`), which says nothing about where its lines break. `tests/example-shape.sh` reads a fenced block that holds a record heading, takes its prose apart from the heading, the fields, a list, a row and a quotation, and refuses a line no sentence ended while the next one continues it; a block holding no record — a list of commands, or what a tool printed — is left alone. What that proves is where the lines of an example break; that its block carries the fields its format requires is read by nothing yet, which is why the requirement stands `partial` (`INV-SPEC-230`).
- The landing page says what the framework costs in tokens. A twelfth section, decided by ADR-0117 over ADR-0027, carries the measurement taken on 2026-11-20: nine tasks a maintainer gives an agent, each put to a fresh instance three times under the procedures of this release, and the same nine against the same code in a clone with the specification, the layers, the procedures and the framework's own documents removed and the prompts rewritten to name no procedure. Twenty-seven runs a side: 7.4 requests to the model against 7.9, 39,954 tokens of context at the first request against 29,511, 28,419 added against 50,089, and 29% more in weighted tokens without the framework — the documents cost about ten thousand four hundred tokens on every request and the run they guide adds twenty-two thousand fewer. The section names the instrument that ships here, the weighting that makes the four parts of what was burned comparable, and what the numbers do not establish: the outcome was scored on one side only, because the scenario checks are written against the procedures (`FR-DOC-065`, `FR-DOC-010`, `FR-DOC-140`).
- A record's title is a field, and is written by identifier like any other. Every reading already treated it as one — the published model carries `title`, a reading prints it when it is asked for, the comparison between revisions compares it — and nothing wrote it, so the one field an agent had to open a file to change was the one a record is read by. The format now says where that field lives: the heading carries the record's name, the keys a block may carry are declared as they were, and a `title` key inside a block is still reported as unknown. `srs-dd/spec set <ID> title=<text>` rewrites the heading of a requirement or a question, rebuilt from where its own title starts, so the hashes, the spacing and the dash the record was written with are the ones it keeps; a heading carrying no separator is given the one the format shows. A name of no words and a name carrying a line break are refused in the checker's own voice before the file is opened, and the printed vocabulary names twelve fields where it named eleven (`FR-SPEC-080`, `FR-SPEC-130`, ADR-0118).
- A decision is written by the engine, like every other record. It is the third kind the specification holds, and the first whose fields stand on lines of markdown rather than inside a block: `srs-dd/spec set <ID> status=…` writes the labelled line under the heading, or the key of a front matter where the file carries one and no line — the line winning where a file has both, because that is what the format reads — and a head carrying neither is given the line. The requirements a decision names and the name its heading carries are written the same way; its date is not, because nothing reads it. One section of its prose goes in by `srs-dd/spec rewrite <ID> <heading>`, named by the heading the record spells, since the sections of a decision are the project's own words and this format declares none of them — a heading the record does not carry is answered with the ones this operation would write, which is not every heading the record has: the heading naming it holds every section under it, and the same listing answers for the prose documents, where what it leaves out is the section a table stands in. A value the format cannot keep on a line is refused before the file is opened — one carrying a line break, and one carrying nothing, since a label with nothing after it is read by no reading where a block writes `[]` and says something by it — a line the head does not carry yet joins the lines it does rather than standing above them, and the declaration of a kind now says which of its fields the format keeps on a line. The two operations that move a record between files refuse a decision: an identifier reaches one now, and both were written for a record standing in a file among others — a deletion would leave the sections of one behind under no record, and another number would be looked for in the file a type and an area belong in, which a decision's number does not carry. Both statements name that case rather than leaving it to the code: a record whose own format gives it a file of its own is not deleted out of that file, and a record that format numbers by a log is given no other number (`FR-SPEC-080`, `FR-SPEC-230`, `FR-SPEC-130`, `FR-SPEC-240`, `FR-SPEC-250`, ADR-0120).

### Changed
- The rule on line breaks covers every markdown the project authors. It is not about what the project types alone: `INV-SPEC-070` said "in markdown written by hand", which excluded the text an operation is given on the standard input and writes through unchanged — the one path by which every record of the specification is now written. The exception the old wording was carrying is named instead: a generated file answers to whatever generates it (`INV-SPEC-070`).

- An operation asks a tool for its report, not for its command line. `computed` hands a named tool a named call with real arguments and answers with what it returned, where `delegate` substituted this process's arguments and held both streams for the length of the run; the dating command, the writer of a baseline row, the specification's checker, the register's and the architecture document are the first five of the nine to be asked that way — the register in one call per reading, since a citation does not read the configuration a check prices its findings by, each one's text identical line for line, so the suite that holds a tool to its own output holds its operation to it too. The argument substitution and the stream capture go when the last tool is ported, and the move of the files themselves into the engine's package is below (`FR-DB-020`, `IF-DB-010`, `FR-DB-070`, ADR-0078).
- Every instruction the framework writes names the command's operation. The agent guide and the seventeen procedures, the three standards, the documents under `docs/`, the landing page, the hook and both pipeline starters say `srs-dd/spec <operation>` where they named a tool's path; the installer advises that call and reads either spelling as a call to the gate, so a project installed before the command is not told to add a second one; and a suite holds the whole set to it, over the tools read off the operations themselves rather than a list somebody keeps (`INV-SPEC-180`, `FR-CI-020`, `FR-INIT-300`, `FR-INIT-310`).
- The shipped guide names every operation the command performs. It named the nine tools the installer copies, which is what the rule above forbids, and the set it is held to is now the command's own register, so an operation written later is asked of the guide on the day it ships; five answers no bullet had reached — the counts, the gaps, what moved since a revision, the links as an image and the model as JSON — are named for the first time, and both budgets of words rose for them rather than an instruction being cut to fit (`FR-SKILL-380`, `NFR-SKILL-020`).
- The pipeline runs the suites on 3.9 and 3.14 instead of 3.12. All three of its jobs installed 3.12, so no run had ever exercised the 3.9 the project promises; the linter and the test runner are installed pinned, because a rule set or a runner selected as a whole grows with the tool (`FR-CI-210`).
- A suite that passes without saying so fails the local gate. Each of the thirty-six has to end its output with a line beginning with its own name, checked around each suite so the message names the one that said nothing, and the name is compared rather than the content because what a suite proved is not something a gate can read. Six suites were given such a line earlier in this release and the rule caught four more on its first run: the adoption smoke ended with a message from the installer it had just asked to refuse, and the three measurements' smokes each ended in the voice of the command they drive, which is a name a reader cannot tell from the suite's (`FR-CI-230`).
- The pipeline starters pin Python 3.14 instead of 3.12. Nothing had ever run the tooling on 3.12 — before `FR-CI-210` the pipeline installed it in every job and verified nothing, and the gate now runs the floor and the newest, neither of which is 3.12 — so a starter handed a target an interpreter this repository does not test on; the GitLab job the installer's report offers a project that keeps its own file carried the same number (`FR-CI-050`, ADR-0074).
- Making an optional key required is not compatible either. The contribution rules say so now, beside renaming a key, and name what the upgrade note owes the reader there: the one command that fills the key.
- A command's code lives inside the plugin that performs it. The record shape every checker reads a block through, the dating command, the baseline writer, the gate and the upgrade are modules of the engine's package — `srs-dd/tools/srs_cli/read/parse.py`, and `ops/dates.py`, `ops/baseline.py`, `ops/gate.py` and `ops/upgrade.py` beside the other operations — each rewritten to the rules the package is linted by as it moved, and the five files they used to be are gone. The installer ships one tool fewer with every such move and the engine's own walk picks the module up. A part of the architecture layer keeps the plugin that carries its responsibility rather than the directory the file sits in, so the gate stays with the pipelines and the upgrade with the installer; and the two rules written over the tooling as a set stop at the package, which is held to the floor and to the lint instead — with the scan that refuses a command writing git history widened to read the package, since the gate had moved out from under it (`FR-SPEC-010`, `FR-SPEC-020`, `FR-CI-010`, `FR-INIT-120`, `FR-INIT-130`, ADR-0082, ADR-0083, ADR-0085).

- What the operations share is three things kept beside them. The five plugins holding a command's own code each wrote out the same few: four spellings of the repository the call was made in, two runners of one git command differing in what they raised, four shapes of a refusal — one naming a tool deleted earlier in this release — two copies of the clamp that turns an exit code into one of the three the command publishes, and a vocabulary the image reached by importing the listing. They are now a `Repository`, which answers what git says about the tree it is the path of; a `Voice`, which is the name an operation refuses in; and a `Filter`, which puts itself on a parser and reads itself back off a call. They live in `srs-dd/tools/srs_cli/ops/base`, which a plugin imports sideways, and the tooling of the project is one object as well, with its directory as its state, reached from there once so that no plugin reaches up for it. The command's own name and the clamp are on the surface, in one place each (`FR-DB-040`, `IF-DB-010`, `FR-DB-010`, `FR-DB-070`, ADR-0087).

- An operation of an optional layer travels with the layer. A project that declines the grounds register or the architecture layer was carrying the three operations of them and being offered all three by the command, which lists what it can perform — so it was told it had `grounds`, `arch` and `arch-doc`, each of which refuses with the file it has not got. Two statements already said that declining a layer installs nothing of it, and the engine's walk had been winning: the walk now reads the layers' own tuples, which is where the fact of what belongs to which layer already lived. A layer taken later brings its operation with it. The library the operations share travels whole either way, since it is the engine's and not a layer's (`FR-INIT-420`, `FR-GND-280`, `FR-ARCH-120`, `FR-DB-030`, ADR-0088).

- The specification's checker is a module of the engine. `srs-dd/tools/srs_check.py` is gone: what it read a specification with and what it judged it by are `srs-dd/tools/srs_cli/read/check.py`, rewritten to the rules the package is linted by, and the operation is the call — `ops/check.py` declares the two switches and asks a `Checker` for its report — as the gate and the baseline writer now do, in place of reaching a tool by name. A library half becomes a module of the engine as its command moves, rather than waiting for the migration to end, because a plugin is not something another module imports and four readings of a specification are written against this one. Three things the file could not keep as a module of the engine: the project a reading is about is a parameter, so the installer validates an adopted specification in its own process and writes nothing into that repository where it used to copy the checker in under a temporary name; the one rule that needs git asks its caller for the tags rather than starting a process of its own; and the configuration is read when a run starts rather than at an import, which discovery performs for every plugin. The version line is unchanged — a run still reports `(srs_check X.Y.Z)` — and so is every message a fixture matches on, bar the refusal of an unknown flag, which is the argument parser's now (`FR-CHK-090`, `FR-CHK-100`, `IF-CI-020`, `FR-DB-020`, `FR-INIT-030`, `FR-INIT-410`, ADR-0090).

- The viewer's flags are gone; every reading is an operation. `srs-dd/tools/srs_view.py` is deleted: its readings were already the engine's (`srs_cli/read/view.py`), the eleven operations perform them, and the two layers stopped running it for the model. What the flags spelled, the command performs — `spec summary` for the bare call, `spec show ID` with `--where`, `--source`, `--tree` and `--up`, `spec list` with the six filters and `--statements`, `spec areas`, `spec vocabulary`, `spec coverage`, `spec diff REV`, `spec cite ID…`, `spec page [PATH]` with `--diff`, `--link`, `--repo-url` and `--open`, `spec model [PATH]`, `spec graph PATH` with the filters and `--around`, and `spec baseline X.Y.Z --row`. Two identifiers on a `show` line still get one sentence rather than the usage block, and a stray word that is not an identifier is still refused as one. The page says `srs-dd/spec` generated it, where it named the tool. The installer ships no tool outside the engine's package now, and the one hundred and two calls the viewer's suite typed by path type the operation instead (`FR-VIEW-010`, `INV-SPEC-080`, `IF-SPEC-040`, `FR-CI-180`, `FR-INIT-280`, ADR-0091).

- The architecture layer's checker is a module of the engine. What reads `arch/`, what reads the code beside it and what judges one against the other is `srs-dd/tools/srs_cli/read/arch.py`, written to the rules the package is linted by: the `Layer` a project keeps, the `Records` written in it and the `Record` one of them is, the `Configuration` it prices its rules by, the `Units` and `Symbols` a project supplies for what this checker cannot read, the `Code` its own files are read as, the `Clone` it asks where a file went, the `Reading` they are all asked of, the four groups of `Rules` — over the records, over what leans on what, over the moves and over the forms — the `Audit` that runs them in the one order their findings are read in, the `Map` the run writes and the three readings `Arch` answers with. Twenty-one types where there had been a hundred functions over forty constants, and the longest method is 47 lines where the readings they replace ran to 128. The flags stay: `srs-dd/tools/srs_arch.py` is 601 lines where it had 2 901, holding the four readings that are printed rather than checked — `--plan`, `--draft`, `--price` and `--drivers` — and `srs-dd/spec arch` performs the check through the module. The architecture document reads the layer through that module too, so nothing of it is written against the tool beside it any more. A module that is a layer's own stays behind with the layer, as the register's does. Every reading of the layer — sixteen of the two operations and fifteen of the two tools' flags — is what the previous version printed, byte for byte, bar two lines the change itself wrote: the map's banner, which names the operation that generated it, and the part's own record, which now carries the module (`FR-ARCH-010`, `FR-ARCH-090`, `FR-ARCH-100`, `FR-ARCH-110`, `FR-ARCH-410`, `IF-ARCH-020`, `INV-SPEC-090`, `FR-INIT-420`, ADR-0090, ADR-0093).
- The architecture document is a module of the engine. What projects `arch/` and what the specification says about it into one document is `srs-dd/tools/srs_cli/read/arch_doc.py`, written to the rules the package is linted by: the `Document` the layer is read as, section by section, the `Drawing` each of its two graphs becomes, the `Links` a page resolves beside itself, the `Page` the document is translated into, and the two forms `ArchDoc` answers with. Five types where there had been twenty-five functions, and the longest method is 49 lines where the sections they replace ran to 79. The flags stay: `srs-dd/tools/srs_arch_doc.py` is 71 lines where it had 855, and `srs-dd/spec arch-doc` prints the same document through the module. A module that is a layer's own stays behind with the layer, as the layer's checker and the register's do, so a project that declined the architecture layer carries neither. Every reading of the layer is what the previous version printed, byte for byte — the document, the page, the drawings inside it, the pages linked beside it and the three refusals of `--link` among them — bar one line the change itself wrote: the document's own provenance, which names the operation that printed it (`FR-ARCH-410`, `FR-ARCH-520`, `FR-ARCH-530`, `IF-SPEC-050`, `INV-SPEC-130`, `FR-INIT-420`, ADR-0090, ADR-0093).
- The architecture layer's design readings are the engine's too. The four readings the layer's tool still printed itself — `--draft`, `--plan`, `--price` and `--drivers` — are in `srs-dd/tools/srs_cli/read/arch.py` with the rest of the layer, written to the rules the package is linted by: a `Design` the layer is read as against what nobody has written yet, and over it the `Draft` of a cut, the `Plan` of a move, the `Price` of either and the `Drivers` behind them. Five types where there had been eighteen functions and a module-level sink two of them reached through a global, and the longest method is 31 lines where the readings they replace ran to 124. `srs-dd/tools/srs_arch.py` is 146 lines of flags where it had 601, and nothing in it collects what a reading wrote any more. `Arch` answers six readings where it answered two, and `srs-dd/spec arch` performs each of them through the module. Every reading of the layer is what the previous version printed, byte for byte, bar the one line this change wrote — the part's own record, which now names those types. One refusal says something new: a call naming a part nobody has is told to run the operation, `srs-dd/spec arch --drivers`, rather than the file the reading used to sit in (`FR-ARCH-210`, `FR-ARCH-350`, `FR-ARCH-540`, `FR-ARCH-570`, `FR-ARCH-580`, `FR-ARCH-860`, `FR-ARCH-970`, `FR-ARCH-995`, `CON-ARCH-040`, `INV-SPEC-090`, ADR-0090).
- The last three tools are gone, and nothing in the engine reaches one. `srs-dd/tools/srs_grounds.py`, `srs-dd/tools/srs_arch.py` and `srs-dd/tools/srs_arch_doc.py` are deleted — 333 lines of flags over readings that are modules of the engine — and the three operations of the two optional layers import `srs_cli.grounds`, `srs_cli.arch` and `srs_cli.arch_doc` at the top, as every operation of the core imports its own. With them went the three manners an operation reached a tool in, the finder that resolved a tool's name against one directory rather than against whatever the path held, and the questions `Shipped` answered about a file beside the package: `srs_cli/base/surface.py` and `srs_cli/base/tools.py` are 369 lines where they were 552. What is published in their place is `reported`, which makes an answer of the triple every checker and every projection returns, and `Shipped.layer`, which the gate — a plugin every project has — asks for a layer's checker by the module's own path before importing anything. A project that declined a layer carries neither its operation nor its module, so the refusal that used to be composed for a missing tool has no supported state left to answer: a refresh that left the two apart is a module that will not load, which the loader reports per module at the exit code the command publishes for a call that could not run. Every reading of both layers and of the gate is what the previous version printed, byte for byte; three refusals are the argument parser's where they had been a tool's own — an unknown flag, a `--cite` with no identifier after it, and a stray flag beside `--html` (`FR-DB-020`, `FR-DB-050`, `FR-DB-060`, `IF-DB-010`, `FR-DB-070`, `FR-CI-010`, `FR-INIT-320`, `FR-INIT-420`, ADR-0093, ADR-0094).

- The register's checker is a module of the engine. What reads the grounds register and judges it is `srs-dd/tools/srs_cli/read/grounds.py`, written to the rules the package is linted by: the `Register` a project keeps, the `Records` written in it and the `Record` and `Threshold` one of them declares, the `Rules` a project prices its findings by, the `Findings` a reading collects, the `Audit` that judges the records against the format and against the requirement model, the `Clone` and `History` the four rules standing on the register's past are replayed from, the `Dashboard` the run writes, the `Links` and `Page` it is printed as, and the three readings `Grounds` answers with — where it had been forty-odd functions over thirty constants, with one of them 344 lines and another 182. `srs-dd/tools/srs_grounds.py` keeps its flags over that module and nothing else, 116 lines where it had 1 688, and `srs-dd/spec grounds` performs the same readings. The architecture layer reads the register through the module rather than through the tool beside it. A module that is a layer's own stays behind with the layer, so a project that declined the register carries neither its operation nor its checker, which is the reading of `FR-INIT-420`'s own exception (ADR-0093). Every reading of the register — nine of the command's and six of the tool's flags — is what the previous version printed, byte for byte, bar one line: the dashboard's banner names `srs-dd/spec grounds` as what generated it (`FR-GND-010`, `FR-GND-110`, `FR-GND-580`, `CON-GND-010`, `CON-GND-020`, `IF-GND-020`, `FR-ARCH-550`, `FR-INIT-420`, ADR-0090, ADR-0093).

- A layer reads the requirements by importing the model. The grounds checker and the architecture checker ran `srs-dd/tools/srs_view.py --json` as a child process and parsed what came back; both now ask `srs_cli/read/view_model.py` for the model in process, through one reading that answers with the model or with the reason it could not be read. What that reason buys is what the subprocess bought: an optional layer answers for its own records whatever state `specs/` is in, and a broken specification configuration is a sentence beside the findings rather than a traceback. The architecture checker still exits 2 where it cannot read the requirements, and the file it names is the module instead of the tool. With that, nothing in the tooling runs `srs-dd/tools/srs_view.py`: its flags are a front door over the engine's own readings for whoever types them (`FR-ARCH-010`, `IF-VIEW-010`, `IF-ARCH-020`, ADR-0092).

- The viewer's readings are the engine's own. The eleven operations perform them where they ran the tool: `srs-dd/tools/srs_cli/read/view.py` holds what a reading of the specification looks like to a person — the `Writing` an answer is made in, the `Terminal` a reading is projected into, the `Written` it is written out as a file by — and `srs-dd/tools/srs_view.py` keeps its flags over that same module, 260 lines where it had 1 152. `spec areas`, `spec show`, `spec list`, `spec coverage`, `spec diff`, `spec cite`, `spec summary`, `spec vocabulary`, `spec model`, `spec page`, `spec graph` and `spec baseline --row` stop running a tool as a child of the command and ask the module for the answer, so a reading is a call with a signature rather than a process whose output has to be collected. Every one of the twenty-four answers and every one of the tool's own twenty-six is what the previous version printed, byte for byte. The one thing that goes is the colour: the tool bolded and dimmed when it was writing to a terminal, no answer of the command ever has, and an answer is a value that is also compared, embedded and redirected (`FR-VIEW-010`, `FR-VIEW-040`, `FR-VIEW-050`, `FR-VIEW-240`, `FR-VIEW-300`, `FR-VIEW-370`, `IF-VIEW-010`, `FR-DB-020`, ADR-0091).

- The specification's page is a module of the engine too. `srs-dd/tools/srs_view_page.py` is gone and `srs-dd/tools/srs_cli/read/view_page.py` holds what it held, written to the rules the package is linted by: the `Site` one reading of the specification is folded into, section by section, and the `Graph` of it, which draws itself on the page and as an SVG of its own. What the page is made of stops being arguments passed from one renderer to the next — the reading, the links, the comparison, the baselines and the pages beside it are settled when the page is made, and every section is written against them. The page and the drawing are unchanged: both come out byte for byte as the previous version wrote them, over the whole specification, against a revision, with the other pages linked, and for a selection widened by one link. The installer ships one tool fewer, and the page travels with the engine it is now part of (`FR-VIEW-060`, `FR-VIEW-090`, `FR-VIEW-110`, `FR-VIEW-130`, `FR-VIEW-340`, `NFR-VIEW-010`, `FR-CI-180`, `FR-INIT-280`, ADR-0090).

- The specification's model is a module of the engine too. `srs-dd/tools/srs_view_model.py` is gone and `srs-dd/tools/srs_cli/read/view_model.py` holds what it held, written to the rules the package is linted by: the `Model` a reading publishes and the questions asked of it, the `Revision` a past one is read as, the `Difference` between two, the `Baselines` a log records with the row that adds to it, the `Decisions` beside the specification, the `Prose` a search reads, the `Carried` path a line is asked about, and the one `Git` all of it reads through. The document the model publishes is unchanged — a run prints what the previous version printed, byte for byte — and the viewer, the page and the baseline operation ask the objects for it; `Shipped.model` has no caller left. Two normalizations of a path became one, so `./src/a.py:12` now reads as the file every other mode reads it as (`FR-VIEW-080`, `FR-VIEW-020`, `FR-VIEW-050`, `FR-VIEW-100`, `FR-VIEW-120`, `IF-VIEW-010`, ADR-0090).

- The guide a project carries names no operation that project cannot run. The region the installer writes into a target's `AGENTS.md` is the framework's guide verbatim, and two of its bullets described `srs-dd/spec grounds`, `spec arch` and `spec arch-doc` to every project, hedged with "where the project keeps `grounds/`" — while the region is read as the list of what can be run here, by a reader who learns otherwise by running a line of it and getting a refusal about a file that is not there. The lines of a layer are now marked at their end, in the guide itself, and a target that does not keep that layer gets the region without them; the marks are ours and never travel. A layer taken later brings its lines back in the run that brings its operation, the hedge is gone from both bullets since a line that is there at all now means the layer is, and rule 4 of the guide handed each layer's half to that layer's bullet, because it named `srs-dd/spec arch --cite` and `srs-dd/spec grounds --cite`. The manual fallback in `docs/install.md` and the upgrade document say the same of a copy made by hand — which modules of the engine a declined layer leaves behind, and which lines of the region — and the documentation check holds both lists to the installer's own (`FR-SKILL-970`, `FR-SKILL-380`, `FR-INIT-370`, `FR-DOC-220`, ADR-0089).

### Fixed

- A page an operation printed had the report glued to its end. The command merged a tool's two streams into one answer, so `srs-dd/spec grounds --html > grounds.html` wrote the register's summary line after `</html>` — seventy-three bytes of report inside the page, against the requirement the tool keeps two streams for. An answer now carries what belongs beside it, and the writing puts that on the other stream and first, so a redirected answer is the file and nothing else; a message a tool wrote to the error stream — a requirement nobody wrote, a revision nobody can read — is no longer written to the one a caller redirects (`FR-GND-580`, `IF-DB-010`, `IF-DB-020`).
- A file of the tooling with no `.py` kept this framework's annotations. The installer took them off every file whose name ended that way under its tools' directory, and the command is a file without an extension, so its three `implements:` lines would have landed in every target — where, in a project declaring a `DB` area of its own, they resolve to requirements of theirs (`FR-INIT-180`, `CON-SPEC-020`).
- An operation of a layer the project declined answered with a traceback. The checkers of the register and of the architecture layer are installed only where the project keeps them, so `grounds`, `arch` and `arch-doc` are calls such a project cannot make; the command now names the file it has not got and exits 2, the number it publishes for a call that could not run at all (`IF-DB-010`).
- Two gates and the lint rules now reach the engine. The notice gate and the width gate read every file of it, which they did not while it shipped nowhere; and the declared rules drop the one that reads a traceability annotation as commented-out code — `# implements: FR-INIT-280` parses as an annotated assignment where `# implements: FR-DB-020` does not, a leading zero being no number in Python, so the rule fired on an annotation and not on anything anybody wrote (`FR-CI-170`, `FR-CI-100`, `FR-CI-200`).
- A part with a half-met obligation is no longer called built. `element-built` read a `partial` requirement as a closed obligation, because `partial` and `implemented` are both realized, so on the day a requirement of this specification first stood at `partial` the rule told the part carrying it to flip its status — with three of fourteen answers behind that obligation. The rule, its statement and the layer's standard now read a closed obligation, which is `implemented` alone (`FR-ARCH-330`).
- Nineteen requirements carried no `created` date and now carry one taken from the history — the `DB` area, three of `CI` and the three the architecture layer gained this week — so the grounds register's quarterly count no longer sets sixteen of them aside (`FR-SPEC-020`).
- The layer's standard said an element could take "a status outside the four" after the vocabulary had gained a fifth, and its two prose descriptions of `shape-built` named only `proposed` where that rule fires for a `partial` form as well (`FR-ARCH-960`).
- The citation scorer no longer counts a number it printed itself. A citation carries the record's own status, and a superseded decision's status names its successor, so an answer citing `ADR-0027` exactly as the guide asks was read as having named `ADR-0117` as well — bare, which is the failure this measurement exists to count. Every place where a citation stands in an answer exactly as a tool printed it is now the tool's text: an identifier inside one of them is not a mention, a record named nowhere else was not named at all and leaves the count, and one named again on its own is scored where the answer names it. The suite's fixture is anchored on a superseded decision again, which is where this was found (`FR-SKILL-290`, ADR-0119).
- A requirement written beside another left a blank line behind it. The write separates the record it puts in from the one after it with a blank line, and kept the line the text arrived with as well, so twelve records of this specification and of the register stood two lines below their neighbour instead of one; the write now takes the blank lines off both ends it joins, and the twelve are closed. The operations that append to the end of a file never showed it, a trailing blank line being taken off as the file is written (`FR-SPEC-100`).

### Upgrade notes

- `areas` in `specs/srs-config.json` is now an object of area name to that area's own settings, and a list of names is refused by every reading with `areas is a list of names, the form before an area declared its own settings: the framework's upgrade notes say how to convert it`. Convert the key before anything else is run: `["CORE", "UI"]` becomes `{"CORE": {}, "UI": {}}` — one key per name, an empty object under each — and a `description` of one line may be written under any of them. Nothing else in the file changes, and once it holds the object form a further area is declared by `srs-dd/spec areas --add <NAME> --description '<one line>'` rather than by editing the file (`IF-SPEC-060`, `FR-SPEC-150`).

- `specs/91-open-issues.md` now holds records rather than prose, and converting what a project already wrote there is the project agent's work, not the upgrade's. An entry that is not a question — prose under a heading of its own, which is what every document written before this shape holds — is read as nothing and reported as nothing, so an upgrade breaks none of them and a project that leaves them alone loses nothing it had. What it does not get is the engine on them: writing a question, reading one back by its number, settling one by a field write, and moving the settled ones into `specs/archive/` all address a question by its identifier, and prose has none. Converting one entry is four lines and a judgement: give it `## Q-<NNN> — <its title>` with the numbers in tens in the order the entries were found, write the block under the heading with `status: open` and `created` taken from what the entry says about when it was found, and fill `about` only where the entry names the records it is a question about — a guessed link looks like knowledge. Leave the prose as it stands otherwise. The number is never given to another question afterwards, as a requirement's never is, so convert in one pass rather than entry by entry over months (`IF-SPEC-070`, `FR-SPEC-200`, `FR-SPEC-210`, `FR-CHK-360`, `FR-VIEW-500`).

- An upgrade removes a module of the engine from a path this version no longer ships it to. There is nothing to remove coming from 0.25.0, which shipped no `srs_cli/` package at all; this is for a project installed from a 0.26.0 development state, where the modules sat directly in `srs_cli/`, and for every relocation after this one. The file goes only once this version's copy is in place beside it, and only where it still carries the framework's marker — a file of your own at such a path is reported and left — and the run names both paths. The three loose tools an older install left under `srs-dd/tools/` stay where they are: a hook or a script of yours may still name one, and that remains the answer for anything somebody invokes (`FR-INIT-450`).

- The three procedures' descriptions changed and nothing else about them did. A project upgrading gets the new wording with the rest of `.claude/skills/srs-*`; what it says is that these are the project's procedures for building, reviewing and committing, ahead of a general loop of the agent's own.
- The agent guide gains the moment in rule 12 and rule 13 in the region the installer owns. A project's own text outside the region is untouched.
- A project that upgrades receives `srs-drive` with the other procedures, and the guide's region gains its line. Nothing starts it: it is invoked when a maintainer leaves the work running, and until then it costs a project the words of one bullet.
- Six more procedure descriptions and rule 9 of the guide changed. Both travel with the ordinary upgrade; a project's own text outside the region is untouched.
- `srs-drive` recounts its queue after every item, and a project that upgrades gets that with the procedure. A run under the old text stopped early where it had built a dependency of an item it had parked; nothing about a finished run needs revisiting, and starting one again was the workaround.
- The unattended procedure gained three obligations and travels with the ordinary upgrade. A run that picks up again reads out of the repository what it already did, a run that stops for want of work gives what each source of its queue returned at the last recount, and an item put down names which reserved kind its block is — or is taken rather than put down. A project that never leaves a run going without its maintainer is unaffected.
- The commit procedure's message step changed and travels with the ordinary upgrade. A project that kept its own commit conventions is unaffected: the procedure bounds the body it writes and asks nothing of history already written.
- The build procedure gained one obligation and travels with the ordinary upgrade. A pass that adds a test records what that test was seen to fail against, and where no run was authorised the procedure stops at the step it could not carry out rather than skipping it.
- `CLAUDE.md` is the project's file and is never rewritten, so the line naming the three procedures arrives only in a project installed from this version on. For every other project the installer's report now has a *Per-agent guide* section naming what that file does not name, with the line to paste; read it after the upgrade as you read *Pre-commit gate*.
- The architecture layer resolves a decision by its identifier, and a record that named one by its bare number is now an error. The identifier is the `ADR-NNNN` the decision's own heading carries, as it is everywhere else in the framework; a layer that wrote `decisions: [0019]` or `adr: 0019` to match a file named `0019-….md` is told which identifier to write instead. The name of the file is read by nothing now, and a project may spell it as it likes.
- **Incompatible with earlier versions.** A requirement must now carry a `created` date, and a specification written before this release carries none, so the checker reports every requirement in it as missing a required key — the gate included. After upgrading, run `srs-dd/spec dates`: it writes into each requirement the date its identifier first appears in your own history, touches nothing else, and `--dry-run` says what it would write first. An adoption is carried through when that is the only error, because the command arrives with the install; an upgrade is not, because you already have the command.
- The specification's standard and the architecture layer's standard changed and are refreshed only with `--force`, and only where the file still carries the framework's marker: the first gains the `created` row in its fields table and the one-language rule under *Configuration*, the second gains `partial` in both key tables with the two rules that read it. The skipped list says which of them differ.
- A project whose decisions name requirements gains a warning. An identifier on a decision's related-requirements field that resolves to nothing is reported at `warn`; it was measured over seven repositories before it was given that cost, and reddened none of them.
- The starter pipelines pin Python 3.14, and a project that already has one keeps what it has. A starter is written once and nothing overrides it, so an upgrade leaves your `.github/workflows/srs.yml` and `.gitlab-ci.yml` alone: to move the gate's job onto the version this repository tests its tooling on, change `python-version: "3.12"` to `"3.14"`, or `image: python:3.12` to `image: python:3.14`.
- The viewer's file is gone from the install. Every reading it spelled is an operation of `srs-dd/spec`: the bare call is `spec summary`, an identifier is `spec show ID` (with `--where`, `--source`, `--tree`, `--up`), `--list` is `spec list`, `--grep`/`--code` are filters of it, `--areas`, `--vocabulary`, `--coverage` and `--cite` keep their names as verbs, `--diff REV` is `spec diff REV`, `--html` is `spec page`, `--json` is `spec model`, `--svg` is `spec graph`, and `--baseline X.Y.Z` is `spec baseline X.Y.Z --row`. A hook, a pipeline or a script of yours that calls `srs-dd/tools/srs_view.py` by its path stops working on this upgrade; your old copy stays where the previous install put it until you delete it, and the installer's report names it as a file under the framework's directory that this run did not write.
- The command arrives on this upgrade. `srs-dd/spec <operation>` reaches every answer the tooling offers — `spec check`, `spec show FR-CORE-010`, `spec list --area CORE`, `spec gate` — and the operations of the two optional layers answer only where the project keeps them. Eight tools moved into the engine's package and five of them are operations now: the gate, the dating command, the baseline writer, the upgrade, the specification's checker, the model behind every reading of it, the page it renders as and the record shape the checkers read a block through. `srs-dd/tools/srs_check.py` is one of them — `srs-dd/spec check` is what it is called now — and `srs-dd/tools/srs_view_model.py` and `srs-dd/tools/srs_view_page.py` are two more; your old copies stay where the previous install put them until you delete them, and the installer names each in its report as a file under the framework's directory that this run did not write. Nothing of yours is rewritten for you, so a hook, a pipeline or a script of your own that calls one of them by its old path under `srs-dd/tools/` stops working on this upgrade — `srs-dd/spec gate`, `srs-dd/spec dates`, `srs-dd/spec baseline X.Y.Z` and `srs-dd/spec upgrade` are what those four are called now, and the installer's report says whether your hook and your pipelines call the gate by a name it still recognizes. Every instruction the framework writes now names the operation instead of the tool, and a hook or a pipeline of yours that calls the gate by the tool's own path is still read as calling it, so the installer's report does not ask you to add a second one.
- **The three tools are not in this install.** A project that upgrades keeps `srs-dd/tools/srs_grounds.py`, `srs-dd/tools/srs_arch.py` and `srs-dd/tools/srs_arch_doc.py` where its old install put them: the run reports a file under the framework's directory it did not write and deletes nothing. They may go, and anything of the project's that calls one — a hook, a pipeline, a script — calls `srs-dd/spec grounds`, `srs-dd/spec arch` or `srs-dd/spec arch-doc` instead, with the same flags.

## [0.25.0] — 2026-10-15

### Added

- A part can say what it is made of inside. A form is a record `S-<NNN>`, in `arch/20-shapes.md` by convention, naming the one part it is inside, what it answers for, the symbols it is, the operations another part may enter by and the state it owns; it is written from the obligations the part carries, never read off the code, and what answers for a requirement stays computed rather than written at both ends (`FR-ARCH-780`, `FR-ARCH-790`, `IF-ARCH-110`, `INV-ARCH-030`).
- The inside of a part is closed by the rules that close a cut. Where a part holds one form, every obligation it carries is answered by one of them, a form answering for nothing is reported, a state two forms own is reported, and forms holding each other in a circle are named on the circle; a deferred obligation nothing is designed for is a note rather than a warning (`FR-ARCH-800`, `FR-ARCH-810`, `FR-ARCH-820`, `FR-ARCH-830`, `FR-ARCH-840`).
- The map and the drivers reach the grain below a part. The generated map states for every form what it answers for, what it owns, what it holds and what state it keeps, and the command computes which of a part's obligations most constrain the form inside it (`FR-ARCH-850`, `FR-ARCH-860`).
- A project can supply what its code declares. The checker also reads Python itself, and the facts go in `arch/symbols.json` — a name, its kind as type, operation or state, the file it is in, and optionally what enters it — with the same provenance and life as the facts about units; a file the checker reads natively is never also taken from the facts (`IF-ARCH-120`, `FR-ARCH-980`).
- A form is compared with the code, and only with its own part's. Four rules speak: a symbol a built form names that nothing in that part declares, a type the facts hold that no form claims, a form entered from outside by a name its operations do not state, and a design the code has caught up with; an absence is concluded only where every code file of the part was read natively or the project supplied facts, and the part that was not read whole is named instead (`FR-ARCH-930`, `FR-ARCH-940`, `FR-ARCH-950`, `FR-ARCH-960`, `CON-ARCH-030`, `CON-ARCH-040`, `FR-ARCH-995`).
- A run that compared nothing says so, and the plan prices the form. A run with no readable file of the parts holding forms reports that the forms were compared with nothing, and `--plan` prints for every designed form the symbols its own part does not declare yet, the operations its types do not answer to and the state another form owns today (`FR-ARCH-990`, `FR-ARCH-970`).
- The architecture document reads as documentation rather than as a dump. It opens with what the system is, in the project's own words where it has them, states under every part the forms inside it, names the decisions behind each part by number and title, and draws how the forms are composed beside the drawing of how the parts depend (`FR-ARCH-900`, `FR-ARCH-880`, `FR-ARCH-890`, `FR-ARCH-910`, `FR-ARCH-920`).
- The standard says what a cut is drawn from. The readings a part is judged by, and the one sentence that makes it a part, stand in `srs-dd/arch.md` where the procedures point rather than in each of them (`FR-ARCH-770`).
- The framework carries the three steps the work is actually driven by. `srs-commit` establishes which files a message covers, hands the change to review and to the checks, names the requirement identifiers and stops at the message; `srs-build` writes down what has to exist before the first pass and judges the work against that list; `srs-review` calls work reviewed only on two consecutive passes that found nothing by different means, each finding confirmed in the file it names (`FR-SKILL-630`, `FR-SKILL-640`, `FR-SKILL-650`, `FR-SKILL-660`).
- The procedures reach the grain below a part. `srs-arch` says how a form is designed and against what its keys are compared, `srs-arch-harvest` recovers the forms of one part at a time as a proposal, and `srs-arch-audit` judges every form a part holds as it judges the part (`FR-SKILL-670`, `FR-SKILL-680`, `FR-SKILL-690`).
- How a report to a person is written is a rule rather than a habit. Plain statements with no figure of speech where a plain verb exists, read once before sending, claiming no action and no number a tool result does not show, answering what was asked, saying where a record was cut, and never sent inside a code fence, which renders none of it; whether an instance follows the rule is measured by one instance reporting and a second judging (`FR-SKILL-540`, `FR-SKILL-550`, `FR-SKILL-560`, `FR-SKILL-570`, `FR-SKILL-580`, `FR-SKILL-590`, `FR-SKILL-610`, `FR-SKILL-720`).
- The procedure a project names is the one used. Where an instruction left the choice open the project's own procedure is used, and where an instruction named another the project's procedure for that act is named before the instruction is followed — the choice stays the maintainer's, the naming does not (`FR-SKILL-700`, `FR-SKILL-710`).

### Upgrade notes

- A starter `arch/20-shapes.md` arrives where the project keeps the architecture layer. A project that writes no form in it is described exactly as it was before: every rule about a form is silent for a part that holds none.
- Nothing in an installed project has to change. Every new report is a warning or a note, and a project whose parts hold no forms sees none of them.
- `arch/symbols.json` is optional. Without it the checker compares a form with what it reads from Python itself, and a part with code in a language it cannot read is named as such rather than reported as missing the symbols that language declares; supplying the file is the project's claim that it covers that part's code.
- The agent guide gains two rules in the region the installer owns. The procedure the project names for an act is the one used, and a report is not sent inside a code fence; a project's own text outside the region is untouched.
- Three procedures are new and arrive with the rest: `srs-build`, `srs-review` and `srs-commit`.

## [0.24.0] — 2026-10-07

### Added

- The architecture layer can be told what the project runs. A part names the units it ships in with the `units` key — the names the project uses, so one unit may hold many parts and one part may ship as two — and what a unit holds is computed from the parts that name it rather than written down. What the project knows about those units goes in `arch/units.json`: when the facts were taken, from where, the units, optionally the links between them, and optionally how many days their producer says they stay true. The checker compares the two in both directions and reports a unit the facts do not hold, a unit no part names, and a link no part's dependencies account for — all three as notes by default, because the far end is usually a repository this one does not own (`FR-ARCH-700`, `FR-ARCH-710`, `FR-ARCH-720`, `FR-ARCH-730`, `IF-ARCH-100`).
- Facts that have gone stale are used for nothing. Past the life the file states, the checker uses none of them and says so with their date and source, because a run that compared nothing must not read like one that found nothing; a file stating no life cannot go stale, and the document says that with the rest of its provenance (`FR-ARCH-740`).
- The document states the units and where the facts came from. Each unit with the parts it holds, and the provenance of the facts in every state — fresh with a life, fresh without one, stale, or none supplied (`FR-ARCH-760`).
- A malformed file of facts is refused. It is refused before anything is read and the refusal names what is wrong: not an object, no date or source, a date that is not one, no units, a link missing a side, a life that is not a whole number of days (`FR-ARCH-750`).
- The framework reads one format and no technology. There is no reader here for any descriptor, manifest, pipeline or trace, and the checker never looks at a running system: what turns a project's world into these facts is the project's own, and a project that generates the file runs its producer before the checker, in the same pipeline.

### Changed

- The landing page describes the architecture layer. It gave the layer one clause and the grounds register three paragraphs; it now gives the layer the same three things — what it holds, what its checker reports, and when a project should decline it — with the parts and their nesting, the four policies a project can set over them, and the units. The benefits list and the reading section gained what they were missing: an entry for the layer, and the layer's own commands (`FR-DOC-070`, `FR-DOC-060`, `FR-DOC-120`).

## [0.23.0] — 2026-10-07

### Added

- The architecture layer answers four questions it could not. `python3 srs-dd/tools/srs_arch.py --draft` prints a cut to argue with — one candidate record per directory holding files no part carries, with the requirements that name them — so a project adopting the layer on a mature codebase starts from the specification's own answer instead of a blank file. `--price parts|areas|proposed` says what a cut costs: links inside each group, links leaving it, links arriving, for the parts the layer holds, for the areas the specification declares, and for a cut proposed from the links themselves with the drivers as its seeds. The document gained the ground under each part — the hypotheses its obligations rest on and the state of each, where the project keeps a register — and the checker gained `element-ungrounded` for a part standing on something `refuted` or `expired`. Two procedures ship with the layer: `srs-arch-harvest` recovers a cut from a project that has one, in batches the maintainer approves, and `srs-arch-audit` judges a cut against the specification, the code, its cost and its ground, ending every finding in an act and none in a score (`FR-ARCH-540`, `FR-ARCH-550`, `FR-ARCH-560`, `FR-ARCH-570`, `FR-ARCH-580`, `FR-SKILL-520`, `FR-SKILL-530`).
- The documentation is three published pages. `srs-dd/tools/srs_arch_doc.py --html` prints the architecture document as one self-contained page — the parts, what each answers for, and the dependency diagram drawn as an SVG the command lays out rather than a script the reader's browser must fetch — and `srs-dd/tools/srs_grounds.py --html` prints the grounds dashboard the same way. With the specification's page they are one set with fixed names, `index.html`, `arch.html` and `grounds.html` side by side, each told by `--link` which others are beside it and linking exactly those, so no page promises one that was never rendered; the pipeline starters render and publish the set for whichever layers the project keeps (`FR-ARCH-520`, `FR-ARCH-530`, `FR-GND-580`, `IF-SPEC-050`, `INV-SPEC-130`, `FR-CI-190`, ADR-0048, ADR-0049, ADR-0050).
- A project can forbid a dependency. The layer's configuration takes a `forbidden` list — two ends, an element or `*` on either side, and the sentence its failure prints — and an edge it names is reported under `dependency-forbidden` whether an element declares it or the code has it; an entry naming a part nobody has is an error, and one missing a side, missing its reason or carrying `*` on both sides is refused (`IF-ARCH-060`, `FR-ARCH-470`, `FR-ARCH-480`).
- A part is held to the boundary its interface states. A part entered by a name its own `interface` does not state is reported under `interface-bypassed`: until now the field was prose nothing read, so a part could declare one boundary and be entered through another with every dependency rule satisfied (`FR-ARCH-490`).
- A part says what it was cut to keep. `protects` names the requirements that would be lost if the boundary moved — a subset of what the part carries, usually an invariant or a quality the specification already states — and the document prints that short list before the long one; empty is ordinary and silent (`FR-ARCH-500`, `FR-ARCH-510`, `FR-SKILL-510`, ADR-0046).

- The layer prints a document for a person. `python3 srs-dd/tools/srs_arch_doc.py` projects `arch/` and what `specs/` says about it into one Markdown — the parts with their responsibilities, interfaces and obligations by title, the declared dependencies as a Mermaid drawing, the dependencies the code has and no element declares, and what the layer leaves unsaid — and writes nothing, so where it lands is the caller's (`FR-ARCH-410`, `FR-ARCH-420`, `FR-ARCH-430`, `FR-ARCH-440`, `FR-ARCH-450`).
- The architecture procedure says what a part is judged against. Five readings before a part is written down, each ending in rename, split or merge rather than a score; and it says how a move's files change hands — complete units rather than line ranges, write and verify before deleting, the project's own checks between one file and the next (`FR-SKILL-480`, `FR-SKILL-490`).
- A procedure can be measured against not having it. `python3 tools/srs_proc_eval.py --baseline` asks every scenario a second time with the tool that loads a procedure out of reach, and reports what each half met and the difference (`FR-SKILL-500`).

- The framework ships no constitution. A project's own principles are a file the project writes, and everything the framework asserts is an article of the method: `SRS-DD-ART-120` holds simplicity, `SRS-DD-ART-130` says where a project's own articles live, how they are numbered and how they change, and `skeleton/specs/constitution.md` is gone — with it the starter's own amendment log, which gave a project four amendments it never made and named five numbers in the project's own space. `docs/install.md` shows a constitution to copy for a project that wants one; a project that already has one keeps it untouched, as it always did, and may drop the articles the method now carries (`FR-INIT-390`, `FR-SKILL-430`).
- The method asks for minimal comments. `SRS-DD-ART-110` holds a comment that explains how the code works to a line or two, asks for the logic to be improved where it needs more, and exempts a docstring documenting arguments, a returned shape or a format — that being what the code cannot say more briefly than the shape itself. It arrives with `srs-dd/` on every upgrade, unchanged and in its own number space, with no number of the project's to choose. A project that took this rule from a pre-release clone as an article of its own may drop it and keep the method's (`FR-SKILL-470`).
- A cut can be designed before it is built. A part with `status: proposed` is read as a design: the files it names need not exist, it owns none of them, and it answers for the obligations it names — so the layer can say what a design is missing before any code exists. An approved requirement no part answers for is reported under `requirement-unassigned`, and a design whose files are all present and whose obligations are all realized is reported under `element-built`, which is the moment to change its status to `built` (`FR-ARCH-310`, `FR-ARCH-320`, `FR-ARCH-330`, `FR-ARCH-340`, ADR-0042).
- What moving to a designed cut requires is computed. `python3 srs-dd/tools/srs_arch.py --plan` prints every path the design claims — with the part losing it, or with the fact that the repository does not have it yet — the obligations that change part, the dependencies the design adds, and the built parts it empties, whose declared dependencies go with them; it reports no finding and fails nothing (`FR-ARCH-350`, ADR-0043).
- A redraw is recorded as a move. `M-<NNN>` records — `status`, `from`, `to`, `moves` and the `adr` they stand on — are the second kind of record the layer holds, held to the readings an element is held to; a move whose every path is at the receiving end and none at the leaving one is reported under `move-complete`, a path at neither end under `move-orphan`, and the map says what is moving while anything is (`IF-ARCH-050`, `FR-ARCH-360`, `FR-ARCH-370`, `FR-ARCH-380`, `FR-ARCH-390`, `FR-ARCH-400`, ADR-0043).

- The hook and the pipeline run one gate, shipped as a tool. `srs-dd/tools/srs_gate.py` runs the checker and, where the project keeps them, the register's and the layer's, then refuses naming every generated file that differs from what git holds; the pre-commit hook and both CI templates call it and hold no step of their own, and it is refreshed with the tooling on every upgrade (`FR-CI-180`, ADR-0037).

- The installer reports whether the gate runs. After every install and upgrade it says whether git runs a pre-commit hook, whether that hook — or the pre-commit framework, husky or lefthook configuration it is a shim for — calls `srs-dd/tools/srs_gate.py`, and whether any workflow under `.github/workflows/` or `.gitlab-ci.yml` does, printing what to add where not (`FR-INIT-300`, `FR-INIT-310`).
- The installing procedures wire the gate in. `srs-init` and `srs-upgrade` say how to add the call to whatever runs the project's hooks and pipelines, and end at the installer's report saying it is there (`FR-SKILL-410`, `FR-SKILL-420`).
- The framework's files live in one directory. Everything the framework owns in a project is under `srs-dd/` — the tools under `srs-dd/tools/`, the standard of the specification (`srs-dd/standard.md`) and of each layer (`srs-dd/grounds.md`, `srs-dd/arch.md`), the articles of the method (`srs-dd/method.md`, `SRS-DD-ART-*`), the framework's guide (`srs-dd/guide.md`) and the licence; every upgrade rewrites the files the framework owns there, and the installer refuses a `srs-dd/` that is not its own (`FR-INIT-320`, `FR-INIT-330`, ADR-0039).
- The method's articles are the framework's. The hierarchy of truth, requirement before code, the boundaries of an agent's autonomy, testing discipline, quality gates and nothing sensitive in the repository ship as `SRS-DD-ART-010` to `SRS-DD-ART-060` and `SRS-DD-ART-100` in `srs-dd/method.md`; the constitution the installer ships holds only the project's own articles (`FR-SKILL-430`).
- The constitution a project receives starts at its first number. Its two starting articles are `ART-010` — simplicity — and `ART-020` — the amendment procedure; the rule that a project's tooling stays standard-library only has left it, since that holds of this framework's Python tools and of nobody else (ADR-0003, ART-070). The starters that pointed at the Annotations and Baselines sections of `README.md` point at `srs-dd/standard.md`, where those sections went in this release.
- The framework's guide is a region of the project's. `AGENTS.md` is the project's file, written once; the region between the first line holding nothing but `<!-- srs-dd -->` and the next holding nothing but `<!-- /srs-dd -->` holds `srs-dd/guide.md` and is rewritten in place by every upgrade, with the endings the file already uses and nothing outside it touched, so every agent reading the file has the current rules. A sentence naming the two markers is not a border (`FR-INIT-360`, `FR-INIT-370`, `FR-SKILL-440`, ADR-0041).
- An area named like a directory the checker skips is refused. `ADR` and `ARCHIVE`, grouped into their folders, vanished without a word; the installer and the checker now refuse the name (`FR-INIT-350`, `FR-CHK-300`).
- Every file that stays the framework's says whose it is. The tools, the skills, the standards and the documents of the framework's own directory — `srs-dd/README.md`, `srs-dd/method.md` and `srs-dd/LICENSE` — carry `Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License` in their first lines, and the local gate refuses a file of code this repository keeps without it. `srs-dd/guide.md` is excused by name: its text is written into the region of the project's own `AGENTS.md`, where a line of ours would claim their document (`FR-INIT-280`, `FR-CI-170`, ADR-0038).

- The installer names what it does not own in its directory. After every install and upgrade it lists every path under `srs-dd/` it did not write and leaves each where it is: the directory is declared the framework's, so a file somebody else put there stayed for ever and nothing said so, and deleting what it did not write is reserved for the user's word (`FR-INIT-380`, ADR-0040).
- The installing procedures confirm where the region landed. `srs-init` and `srs-upgrade` say to read the target's `AGENTS.md` after the run and see that the framework's region stands where the rules an agent reads belong, rather than inside an example or a fenced block — a judgement the installer cannot make, since it finds the region by a border and a border shown as an example reads to it like the real one; the procedure budget rises to 1 550 own words, the reason recorded beside the number (`FR-SKILL-460`, `NFR-SKILL-020`, ADR-0041).

- The architecture layer can be given an order of its parts. A dependency that runs against it is reported: `layers` in the layer's configuration is an ordered list of groups of elements, read top down: a part may lean on its own group and on any group below it, and an edge running upward is reported as `dependency-upward` — in the declared model, in the imports the checker reads and in the edges the project supplies. Saying the same thing with prohibitions took one entry per pair of parts and a rewrite whenever a part was added. An order that is not a list of groups, holds something that is not an identifier, or places one part twice is refused rather than enforced in silence (`FR-ARCH-590`, `FR-ARCH-600`, `IF-ARCH-070`).
- What a part may not build with can be said too. `forbidden_imports` names a part, a top-level module and the sentence the failure prints, and a file of that part importing the module is reported as `import-forbidden` where the language can be read; `only` says instead which parts may reach a part — the mirror of a prohibition, one entry where prohibitions needed one per other part — and a dependency from anywhere else is reported as `dependency-unpermitted` (`FR-ARCH-610`, `FR-ARCH-620`, `IF-ARCH-080`, `FR-ARCH-680`, `FR-ARCH-690`, `IF-ARCH-090`).
- A part may sit inside another, by one rule. The most specific claim wins — the element carrying the path itself before the one carrying a directory above it — and a path two elements claim equally belongs to neither and is now reported as `carrier-contested` rather than quietly dropping out of every rule that needs an owner. Before this the map from file to part was filled per record, so the last record in the file won and the same two records gave opposite answers depending on the order they were written in; the layer's standard states the rule it had twice promised, and says that the advice against cutting as finely as the file tree is about granularity, not hierarchy (`INV-ARCH-020`, `FR-ARCH-640`).
- The hierarchy and the order are visible to a reader. The map states where each part sits — inside which part, and at which place in the order — in one `Where` column; the architecture document states the order, what each group holds and which parts stand outside it, and says of every nested part which part it is inside; the drawing the command lays out takes its heights from the declared order instead of the depth it computes (`FR-ARCH-650`, `FR-ARCH-660`, `FR-ARCH-670`).
- A run of the architecture checker that read nothing from the code says so. Where no carried file is in the language it reads and the project supplied no edges, it notes that the declared model was compared with nothing: for every language but that one this is the default state until somebody writes a generator, and a run with no findings proved nothing there. The note is not one of the rules and cannot be priced away (`FR-ARCH-630`).
### Changed

- The viewer is three parts. `srs-dd/tools/srs_view_model.py` reads the specification — the model, what a query selects from it, the difference against a revision, the baseline row; `srs-dd/tools/srs_view_page.py` renders the page and its graph; `srs-dd/tools/srs_view.py` is the command, and keeps every flag, every message and every exit code exactly as they were, the page it writes byte for byte the same. The baseline command imports the model rather than the whole viewer, and the renderer is imported only where `--html` and `--svg` are served, so a terminal answer does not need it (`IF-VIEW-010`, `FR-VIEW-050`, `FR-VIEW-060`, `FR-VIEW-120`, `NFR-VIEW-010`, ADR-0047).
- The gate's refusal reads the same in the hook and the pipeline. It names each stale generated file and says to stage it and commit again, and in a pipeline it also prints the difference (`FR-CI-010`, `FR-CI-020`, `FR-GND-570`, `FR-ARCH-300`).
- The pre-commit hook and the pipelines are the project's files. The installer writes `.githooks/pre-commit`, `.github/workflows/srs.yml` and `.gitlab-ci.yml` as starters only where the file is absent, and never again — with `--force` or without — so they leave the list of precious files (`FR-INIT-290`, `FR-INIT-060`).
- Nothing is precious any more, and `--force` is gone. A file is the framework's and lives under `srs-dd/`, or the project's and is written once as a starter — the hook, the pipelines, `AGENTS.md`, `CLAUDE.md`, `.gitattributes` — or the project's and never written; adopt no longer sets a project's `specs/README.md` aside, since the standard does not go there (`FR-INIT-060`, `FR-INIT-230`, `FR-INIT-240` and `FR-INIT-250` superseded).
- A project's own hook gets no copy of the gate beside it. Where something already runs on commit the installer writes no hook at all and says what to call from theirs; `.githooks/pre-commit.srs-dd` is no longer written (`FR-INIT-080`).

### Fixed

- The installer refuses a target it cannot write into. A path inside a directory with no write bit, or on a read-only filesystem, took the whole interview and then died with a `PermissionError` traceback and exit 1 — the code reserved for a checker error in the target — leaving whatever had been copied where it fell. It now says what is wrong before anything is written and exits 2, the code for a refusal that changed nothing (`IF-CI-010`).

### Upgrade notes

- **Incompatible with earlier versions.** The tools moved from `tools/` to `srs-dd/tools/` and the standards from `specs/README.md`, `grounds/README.md` and `arch/README.md` to `srs-dd/`; the upgrade moves them for a project installed before and deletes the old copies, and every call — in the hook, the pipelines, the guide and anything of the project's own — becomes `python3 srs-dd/tools/<tool>`. The articles ART-010, ART-020, ART-030, ART-050, ART-060 and ART-100 of the shipped constitution are `SRS-DD-ART-*` in `srs-dd/method.md`; a reference to the old number in a record of the project means the article of the same number there, and the copies in `specs/constitution.md` may be deleted. `--force` is gone.
- Your `specs/constitution.md` is untouched, as it is at every upgrade. The starter a new project receives now numbers its two articles `ART-010` and `ART-020` instead of `ART-040` and `ART-090`, which were the numbers they held while the method's six stood around them; yours keeps the numbers it has, and the copies of the six may be deleted as the note above says.
- `AGENTS.md` gains the region. A guide installed before 0.23.0 carries no `<!-- srs-dd -->` … `<!-- /srs-dd -->`; the upgrade reports that and the next run fills the region once the two lines are added where the framework's rules should stand — the rules the guide holds today are the ones that were shipped with it, so nothing is lost by waiting.
- The pre-commit hook and the pipelines are now the project's files: an upgrade never rewrites `.githooks/pre-commit`, `.github/workflows/srs.yml` or `.gitlab-ci.yml`, with `--force` or without. Both keep working as they are; to have the gate move with the tooling from now on, replace their gate steps with `python3 srs-dd/tools/srs_gate.py --staged` in the hook and `python3 srs-dd/tools/srs_gate.py` in the pipeline — the installer's report, printed after every upgrade, says whether each calls the gate and what to add where not.
- Two new files arrive under `srs-dd/tools/`: `srs_view_model.py`, which `srs_view.py` and the baseline command import, and `srs_view_page.py`, which `--html` and `--svg` import. Nothing you run changes name, and a hand install copies both beside the others — each is missed with a sentence rather than a traceback.
- The architecture layer reads the register where a project keeps both, which is a new dependency between two optional layers and nothing to do: install order does not matter, and a project with no register sees no section and no finding. A project that keeps the layer receives two more procedures with it.
- Nothing changes until you publish. The two layer tools gain `--html`, every page gains `--link`, and the pipeline starters gain the step that renders the set — but a starter is written once (`FR-INIT-290`), so an upgrade leaves your pipeline as it is; the step to copy is in `ci/github-workflow.yml`. The region of `AGENTS.md` gains the published set, as every upgrade rewrites it.
- A `.githooks/pre-commit.srs-dd` laid beside a hook of the project's own by an earlier install is no longer written or refreshed; replace the line that calls it with `python3 srs-dd/tools/srs_gate.py --staged` and delete the file.

## [0.21.0] — 2026-09-30

### Added

- The standard names every rule the checker reports. A table under *Configuration* gives each rule's name and what it reports — the names `rules` sets the cost of and `exempt` excuses a requirement from — and `tests/standard-rules.sh` holds it to the checker's own list both ways (`FR-SPEC-050`).
- An annotation stands above what it marks, and its end is marked. Directly above the declaration or statement that carries the requirement out, its doc comment and attributes included; a block of annotations marks the lines down to the first `srs-end:` naming one of its requirements, a block inside it included; an annotation after code marks its line, and `file implements:` the whole file. Nothing is parsed, so the reading is the same in every language, and `--where --source` prints the marked region with a header of the viewer's saying where no marker ended it (`FR-SPEC-040`, `FR-VIEW-380`, `FR-VIEW-400`, ADR-0035).
- The shipped guide names every command the installer ships. It gained lines for `srs_dates.py`, the grounds register and the architecture layer — the layers' opening with "where the project keeps", so one guide serves a project with them and without — and a test reads the installer's own list of commands (`FR-SKILL-380`).
- A file that restates a changed requirement is re-read with it. The `srs` procedure's closing lookup now takes in the files a requirement's `code` field names that restate it, and the standard is named in the fields of the rules it restates (`FR-SKILL-370`).
- The standards name every value their tools define. Types, verification methods, the files the checker does not read, the register's kinds, keys, statuses, grades, classes, periods, confidence levels and configuration, and the layer's statuses and required keys are held to the code by `tests/standard-vocabulary.sh`, which also holds the viewer's tables of the checker's vocabulary — its names for methods, labels for links and colours for statuses (`FR-SPEC-070`, `FR-VIEW-390`).
- Every account of what an upgrade leaves alone names each kind of file. The nine places that say which files need `--force` are read and asked for each kind `FR-INIT-060` lists (`FR-INIT-250`).
- A code field that claims a set names all of it. Every procedure, every Python tool, every command and the procedures that name records are derived from the repository and compared with the fields that claim them (`INV-SPEC-100`).
- The upgrade procedure relays the framework's identifiers as written. The identifiers in an upgrade note are the framework's, and `--cite` in a project would find the project's own requirement under the same number (`FR-SKILL-200`).
- The tooling arrives without this framework's decision numbers. The installer takes `(ADR-NNNN)` out of each tool it copies, as it takes out annotations, leaving the sentence and every line where it was; the procedures and the standards state the reason instead of the number, and the installed target is scanned for any (`FR-INIT-260`, `CON-SPEC-020`, ADR-0022).
- A copy of a list another file defines matches it. Hand-written usage lines, the installers' `--period` choices, the viewer's expected prose, the citation measurement's record kinds, the release procedure's list of what it edits, and the guide's generated files are held to what defines them (`INV-SPEC-110`).
- The framework is stated to serve any work an agent does. Code in any programming language, documents, diagrams, configuration and data: a rule the standard sets for a project's files means the same for every kind of them, and a tool that reads one kind more closely only reproduces that meaning; the constitution gains ART-080, and the places where the framework still leans on code are recorded as open issues (`CON-SPEC-040`).

- The checker reports end markers that end nothing, and blocks none ends. An `srs-end:` naming a requirement no open block above it names, or sharing a line with an annotation, is a warning, and so is a block whose region holds nothing but blank lines — a comment counts as content, and a requirement a blank line carries out says so with `exempt`; a block no `srs-end:` ends is reported at `report` — said, never fatal — unless the project raises it in `rules`, the first rule to arrive with a default cost of its own (`FR-CHK-270`, `FR-CHK-280`, `FR-CHK-290`).
- Nothing sensitive goes into the repository. The shipped constitution gains ART-100 and the agent guide a rule to match: no credentials, personal data beyond what the authors published, documents shared in confidence or a machine's raw output, untracked files read before staging, and a file that stays local named in `.gitignore` before it is written (`FR-SKILL-390`).
- The hook refuses a stale dashboard or map. Where a project keeps a grounds register or an architecture layer, the pre-commit hook regenerates `grounds/90-dashboard.md` and `arch/90-map.md` and refuses the commit until they are staged, as it does for the matrix and as the pipeline already did; every file is regenerated before any is compared, so one refusal names every stale file and one retry is enough (`FR-GND-570`, `FR-ARCH-300`).
- Closing a change removes the open issue it settles. The `srs` procedure's closing step and the standard's table of files now say it, not only the header of `specs/91-open-issues.md`, which an agent reading the file by ranges never sees (`FR-SKILL-400`).
- An area may be named in several words and grouped in a folder. `MAP_ILAND` joins its words with an underscore, and `specs/MAPS/10-fr-map_iland.md` beside `specs/10-fr-maps.md` groups it for a reader, the folder meaning nothing to the tools; the configuration check, the heading net, the annotation grammar, the installer, the viewer and the dates tool read one grammar, and a heading in an area nobody declared is refused by name instead of read past as prose (`IF-SPEC-040`, ADR-0036).

### Changed

- The standard's *Annotations* section matches the checker. It said unannotated files were never reported, while `annotation-unpaired` and `annotation-absent` have reported them since 0.14.0; it now says the field and the annotation are two claims compared both ways, and names every annotation rule (`FR-CHK-080`, `FR-CHK-200`, `FR-CHK-210`).
- `exempt` is explained where the fields table points. *Configuration* now says that `rules` sets a rule's cost across the project and `exempt` excuses one requirement, under the same names, with the reason in its rationale (`FR-CHK-160`).
- The agent guides may run to 1 650 words, the procedures to 1 350. The shipped guide's new lines are carried by this repository's guide too, and passages cut from the guide and the `srs` procedure to stay under the old numbers had lost criteria and reasons and were put back; the budget of a procedure with what it tells the reader to open first rises to 7 000, because the register's standard it opens gained its table of rules (`NFR-SKILL-020`, ADR-0030, `FR-GND-560`).

- A line is answered from the narrowest region holding it. `--code <path>:<line>` used the nearest annotation above, which answered a line of an unannotated function with the requirements of the one before it and a line under a block of two with only the second; it now reads the regions `--where --source` prints, falls back to the file's `file` annotations, and says where the region has no end marker (`FR-VIEW-300`).
- The installer takes `srs-end:` out of the tooling it copies. It does so as it takes out annotations, leaving the line where it was (`FR-INIT-180`).
- The downstream check runs against a real product. The pipeline's advisory job now checks Crawl Call, a cartoon snake game built with the framework and keeping both optional layers, with every checker and the viewer, instead of an example written for the purpose (`FR-CI-060`, `FR-DOC-030`).
- An area's single file holds the first thousand in whatever folder it lies. A file named as the map names one — two digits and a hyphen first — is bound by `file-range` in a folder as it is directly under `specs/`, and a piece cut by subject stays free (`FR-CHK-260`).
- The `srs` procedure's searches without the viewer read subfolders too. `specs/*.md` missed an area written as a directory and one grouped in a folder.
- One upgrade rule is two requirements. `FR-INIT-060` keeps the files that may be the project's own, refreshed only with `--force`, and `FR-INIT-270` the tooling and the skills, refreshed without a flag; under one number and one status a gap in one half had twice stood under the other, and nothing an upgrade does has changed (`FR-INIT-060`, `FR-INIT-270`).

### Fixed

- A dry run of the baseline or release command writes nothing. Both ran the checker without `--no-write` before looking at `--dry-run`, rewrote the traceability matrix, and then printed "Dry run: nothing was written"; the suites asserted a clean tree over a fresh matrix, which rewriting leaves clean, and now make it stale first (`FR-SPEC-060`, `FR-CI-140`).
- An upgrade refreshes the CI template with `--force`. It visited CI only when `--ci` was passed, which `srs_upgrade.py` cannot pass, so the documented `--force` never reached the pipeline; the upgrade now finds the template the project carries as ours (`FR-INIT-060`).
- The standards say what their checkers do. The register's and the layer's standards now name every rule their checkers report, in tables a suite holds to the code (`FR-GND-560`, `FR-ARCH-290`); the three standards' descriptions of errors, notes, unnamed tables, test roots and the dry run were brought to the code, and the procedures' and documents' claims about precious files, refreshed tools, release staging and exit codes with them.
- `.gitattributes` pins every file a gate compares byte for byte. It pinned the matrix and not the register's dashboard or the architecture map, which the CI templates compare the same way (`FR-CI-150`).
- Every list of this repository's tools names each of them. The map on the landing page, the agent guide and the hand install had each fallen behind a tool added later (`FR-DOC-220`).
- Checks that could not fail can. A `grep -F` fed an alternation it reads literally, a rule's name that no finding prints, a `note:` any lab prints, an environment variable unset where it was never set, a legend drawn for every edge, a version token read as a stamp, a version line every release shares, steps read over the file list above them, and a status captured after `set -e` had already ended the suite — each was found by reading the suites for what could not go red, and each now does when the behaviour goes.
- The checker exits 2 without its parser beside it, as `IF-CI-020` now says, and a suite holds it (`IF-CI-020`).
- The suites leave no bytecode under `tools/`. Five imported a tool without `sys.dont_write_bytecode` and left `tools/__pycache__` behind; each now sets it, and the local gate fails on the suite that leaves the directory where there was none (`FR-CI-160`).
- The page's filter by file tells every file apart. It named a file by its name alone, so two areas split by the thousand gave one `000-999.md` button that selected both; each file is now a choice of its own, named by its path under `specs/` (`FR-VIEW-410`).

### Upgrade notes

- The specification's standard, the agent guide, and the standards of the grounds register and the architecture layer — each gained a table of its checker's rules, and the specification's standard the rules for an area's name of several words and for folders that group areas — changed, and an upgrade refreshes them only with `--force` and only where the file still carries the framework's marker; the skipped list says which of them differ. A project whose `AGENTS.md` is its own adds the lines headed *Date requirements*, *Grounds register* and *Architecture layer* from `skeleton/AGENTS.md` of the framework it upgrades from — the address is `framework_url` in `specs/srs-config.json`.
- `.gitattributes` is refreshed only with `--force`, where it still carries the framework's marker; a project whose `.gitattributes` is its own adds `grounds/90-dashboard.md text eol=lf` and `arch/90-map.md text eol=lf` for the layers it keeps.
- Where an annotation stands changed, and nothing turns red. An annotation at the top of a function's body, or a list at the top of a file, is now a block over what follows it: with no `srs-end:` it runs to the next annotation, sixty lines or the end of the file, not to the end of the function, and a list speaks for the whole file only when it says `file implements:` or `file verifies:`; move a function's annotation above it, add `file` to a list that speaks for the whole file, and end a block with `srs-end:` where what it marks ends — the checker now reports each block no marker ends, at `report`, which fails nothing. A project that wants every block ended sets `"annotation-unended": "warn"` in `rules`.
- The constitution is the project's own and an upgrade never touches it, even with `--force`: a project that wants ART-100 copies it from `skeleton/specs/constitution.md` of the framework it upgrades from, under a number its own constitution leaves free. The agent guide carries the matching rule, refreshed with `--force` where it still carries the framework's marker; a project whose `AGENTS.md` is its own adds the line headed *Nothing sensitive goes into the repository*.
- The pre-commit hook is refreshed only with `--force`, where it still carries the framework's marker; a project whose hook is its own adds the block that runs `srs_grounds.py` and `srs_arch.py` from `ci/pre-commit` of the framework it upgrades from. The hook runs only where it was activated once with `git config core.hooksPath .githooks`. Since 0.23.0 that block is gone from `ci/pre-commit`: a hook of the project's own calls `python3 srs-dd/tools/srs_gate.py --staged` instead, as the 0.23.0 notes say.

## [0.20.1] — 2026-09-24

### Added

- An upgrade says which skipped files differ from what it ships. Each file with the marker that an upgrade leaves alone for want of `--force` is marked "same as this version ships" or "differs from what this version ships", the marker's version aside, so the files to read before `--force` are the ones named rather than all of them (`FR-INIT-240`, ADR-0033).

### Changed

- A tuned value is not a decision. The standard's *Workflow* now says that a value a decision leaves to tuning — a speed, a radius, a timing kept where the project keeps its tunables — is governed by that decision, so a change that tunes one records no ADR; "a threshold or a constant" in the list of decisions read as an ADR for every number (`FR-SKILL-350`).

### Upgrade notes

- The sentence on tuned values is in `srs-dd/standard.md`, which an upgrade refreshes only with `--force` and only where the file still carries the framework's marker; without it, a project's agents keep reading every threshold or constant as a decision to record. From this version on, the skipped list says whether `srs-dd/standard.md` differs from what ships.

## [0.20.0] — 2026-09-24

### Added

- A repaired check is followed by the whole set. The check procedure, having named the checks a change calls for and reported a failure, offers the same list again once the failure is repaired rather than the check that was red — a fix is a change like any other, and what it broke beside itself is what the list is for; offered, never run unasked (`FR-SKILL-340`).
- The shipped guide names what a commit owes. A commit that alters behavior names the requirement identifiers it implements, bare, in a trailing parenthesis — `ART-060` asked for it and no shipped text said so.
- A rule settled in conversation is offered as a requirement. Where something agreed will bind the work after the task at hand is over and no requirement says it, the agent says so in that same exchange and offers to author it, naming what it would oblige and the area it belongs to — offered, never written, since a status is approval. Both agent guides carry it and no procedure does: the sentence that settles a rule is said wherever the conversation happens, and a guide is read in every session. A scenario under `tests/eval/scenarios/` measures whether a fresh agent offers (`FR-SKILL-330`).
- A change records the decisions its requirement left open. Where a change met a requirement that could have been met another way — an algorithm, an order of steps, a heuristic, a threshold, a format, a fallback — the way it took is a decision whether or not alternatives were weighed, and before the loop is closed it goes into `specs/adr/`, or the report says the change made none; a reading of an ambiguous requirement is not a decision and goes into the statement. The standard's *Workflow* defines what counts, and the `srs` procedure and both agent guides point at it. A scenario under `tests/eval/scenarios/` measures whether a fresh agent does it (`FR-SKILL-350`).
- A decision that chose a mechanism says how it works. Where the path a decision took is an algorithm or a mechanism, the decision describes it in words — its steps, the invariants it keeps, the inputs where it stops working — and the shipped decision template has a *How it works* section for it (`FR-SPEC-030`).
- The framework's own guides carry what the shipped guides carry. This repository is the first project the framework is applied to, and its `AGENTS.md`, `CLAUDE.md` and pre-commit hook are its instances of what a target gets: each now states every rule its shipped counterpart does — the constitution, the generated files, ART-030, `srs-check`, `srs-page`, `srs-baseline`, the procedures being plain markdown, `srs` for any change to behavior, and the report of the bets a commit touches — and `tests/guide-parity.sh` holds the pairs, by the requirements that name a shipped guide and by a list of tokens per pair; the measurements of `FR-SKILL-290` and `FR-SKILL-310` run on these files and stand for the shipped ones only while they do (`INV-SKILL-010`).
- The pipeline runs every suite the local gate runs. Five suites — the line width, the procedure budget and instructions, and the two evaluation smokes — ran only in the local gate, each added without a step; they are steps now, and `tests/pipeline-suites.sh` holds the pipeline's list of steps to `tests/`, so the next suite cannot be left out (`FR-CI-120`).
- Where a rationale ends and a decision begins is said. A rationale explains why a requirement says what it says; a decision, why the system meets it the way it does — and a choice between ways of meeting a requirement goes to `specs/adr/` even where a rationale mentions it (`FR-SKILL-350`). The three such choices the guide changes made are ADR-0030, ADR-0031 and ADR-0032.
- A build ends at the check procedure, not at the checker. The `srs` procedure's last build step, and its plan's last step, now hand the change to `srs-check` — the suites the touched requirements name, offered, and what a person has to inspect — where they used to end at `python3 srs-dd/tools/srs_check.py`, which proves the specification's form and verifies nothing a requirement asks for (`FR-SKILL-360`).
- The verification document names every file in `tests/`. `specs/50-verification.md` listed thirteen suites of twenty-two and said all thirteen ran in CI; it names each now, and `tests/pipeline-suites.sh` holds its table to the directory beside the pipeline's steps (`FR-CI-130`).

### Changed

- The decision template ships from `specs/adr/`, not from `skeleton/`. The file is `specs/adr/template.md`, identical in every project, so it joins the standard as a file with one copy, kept where this repository's own decisions are written; a target gets the same file as before. Anyone scripting against a framework clone finds it at the new path (`INV-SKILL-010`, ADR-0004).
- Agent guides have a word budget of their own. `tests/skill-budget.sh` holds the two guides to 1 500 words and the procedures to 1 300 as before, so that a guide carrying every shipped rule does not loosen the number for every procedure (`NFR-SKILL-020`).

### Upgrade notes

- The procedures are refreshed on upgrade; the standard and the agent guides only with `--force`, and only where the file still carries the framework's marker. Without that a project keeps a `srs-dd/standard.md` with no paragraph under *Workflow* on what counts as a decision — the paragraph the refreshed `srs` procedure now points at — and an `AGENTS.md` without the loop step *Record what you chose* and the two rules the shipped guide gained: offering a requirement for a rule a conversation settles, and naming in a commit the requirements it implements.
- An upgrade does not install starter files, so `specs/adr/template.md` keeps the sections it had. To give it the new one, add after *Decision outcome* a `### How it works` heading followed by: "Only where the chosen option is an algorithm or a mechanism: its steps in words, the invariants it keeps, the inputs where it stops working. The code is how it is done today; this is what a rewrite must keep."

## [0.19.0] — 2026-09-21

### Added

- A listing can carry the statement of each requirement. `srs_view.py --list --statements` and `--code PATH --statements` print beneath each line the sentence the requirement obliges, never its rationale, so that a procedure chooses what to open by what a requirement says rather than by its title — and then opens the chosen ones in full instead of the area's file (`FR-VIEW-350`).
- The vocabulary of the block is printed by the tool that enforces it. `srs_view.py --vocabulary` prints the types, statuses, verification methods, fields and required fields the checker accepts, with the areas and modal verbs the project declares — some forty words in place of the standard read whole for them; a test holds the printed statuses and fields to the Lifecycle section and the Fields table of `srs-dd/standard.md` (`FR-VIEW-360`).
- What a procedure costs a fresh agent, and what it yields, is measured. `tools/srs_proc_eval.py` runs a fresh Claude Code instance through each scenario in `tests/eval/scenarios/` — a task put to one of the shipped procedures — and reports per run the tokens added to the context beyond the session's first turn, the tokens burned over all the turns, the turns, and whether every check the scenario states was met; every trace is kept under `.srs-eval/`. A measurement on request, never a gate, and framework-only (`FR-SKILL-310`).
- A procedure fits a budget. `tests/skill-budget.sh` holds every shipped procedure and both agent guides to a budget of words — the file itself, and the file together with what a `Read first:` line tells the reader to open — with each number's reason beside it; the budget falls as procedures are shortened (`NFR-SKILL-020`).
- A procedure keeps its instructions when it is shortened. `tests/skill-instructions.sh` holds each procedure to the commands, articles, files and procedures its list in `tests/skill-instructions/` says it must name, written off the original before any cut (`FR-SKILL-300`).
- Where a requirement is realized, by line. `srs_view.py <ID> --where` prints every annotation that names the requirement as `path:line` with its keyword, and each file the `code` and `tests` fields name that carries none, said so — the specification pointed at code on two levels and printed only the file (`FR-VIEW-370`). `--where --source` prints the region under each annotation: for a Python file the function or class it belongs to, whole; for any other file the lines up to the next annotation or sixty of them (`FR-VIEW-380`). Measured with the everyday procedure reading the code through it, three runs: the search for the function — three to six calls a run — is gone, every run finished and cited, and the tokens burned stayed level while the runs before it had one in three cut off by the turn limit.
- What is put to a person for a decision is in the message that asks. A sentence for a document, a requirement's text, a step of a plan: the message carries the text as it would be written, never "as shown above" — a pointer to an earlier message is a key handed over instead of the thing, the failure a bare identifier is. Stated in both guides and in the `srs` and `srs-new` procedures (`FR-SKILL-320`).
- A number widens, and nothing is renamed. An identifier's number has three digits or more, written without a leading zero beyond the third — after `990` comes `1000` — in every grammar the framework reads: a requirement's, a register record's, an element's; and every tool orders identifiers by their number, so `1000` follows `990` and not `100`. What was written stays as it is (`INV-SPEC-080`, `INV-SPEC-090`, ADR-0028).
- An area is a file or a directory of files, by the thousand. `10-fr-<area>.md` holds the first thousand; the first number past it moves the file whole to `10-fr-<area>/000-999.md` and opens `1000-1999.md`, and the checker reads both forms alike, a `README.md` inside the directory left to people. A number outside the range its file's name states is a warning named `file-range`, with the move in the message; the `srs-new` procedure makes the move at the one moment it happens (`FR-CHK-250`, `FR-CHK-260`).
- A path an element carries and nobody has is reported. The architecture checker warns, under `carrier-missing`, of a `carries` entry that is not in the repository, naming the element and the path — and, where git can tell, the path the file was renamed to and the commit, or the commit that deleted it; a project may turn the rule off like any other. The record stays the project's to fix: the layer writes the map and nothing else (`FR-ARCH-280`).
- A class III verdict is the reader's. The grounds checker no longer compels a verdict from how far a small sample can miss where the hypothesis is class III — a reading of two people is a reading, and the interval at that size compelled `supported` whatever both said; the threshold stays required and still binds by its own words, and the reader stays named (`FR-GND-550`).
- The register carries the hypothesis this release rests on. `H-040` — a procedure is followed within a bounded cost — with bets from the five requirements above; the measurement command is its instrument.
- Adoption installs the standard. A project that adopts the framework with a `specs/README.md` of its own has that file set aside as `specs/archive/README-before-srs-dd.md`, byte for byte, and the standard installed in its place with the marker; the installer names both paths, lists the move under `--dry-run`, and stops before writing anything when the archive path is already taken. The checker enforced the standard's rules from the first run either way, and the document that claimed to win was the one that had no say; the `srs-init` procedure now sorts what the former document said beyond the standard — a rule of the project's own to the constitution, a description of the system to the introduction and the glossary (`FR-INIT-230`, ADR-0029). `FR-INIT-040` narrows to the files that carry requirements, which adoption still never touches.

### Changed

- Five procedures are rewritten as numbered procedures. `srs`, `srs-bet`, `srs-new`, `srs-audit` and `srs-arch` — one command per step, one clause of reason where it is not obvious, the rest left to the rationales and decisions that already carry it — and read the listings with `--statements`, the vocabulary with `--vocabulary` instead of the standard, and the code with `--where --source` instead of a search. Every instruction of the originals is kept, and the suite holds each to its list. Measured on this repository with the new command, three runs a side: `srs` went from 2 902 words to 1 198 and a run under it from 44 905 tokens added and 2 575 341 burned to 24 831 and 1 479 961; `srs-new` from 1 306 to 1 032 and from 31 946 and 1 499 585 to 18 256 and 1 008 145; `srs-bet` from 2 362 to 1 218 and from 23 485 and 729 339 to 21 037 and 535 673; `srs-audit` from 1 657 to 1 106 and from 21 033 and 1 148 565 to 19 758 and 996 066 — with the checks met as before.
- What a procedure tells the reader to open is one `Read first:` line. The path is on that line, and it is one file read whole: measured on `srs-bet`, one whole read of the register's standard in one turn burned fewer tokens over the run than three section reads in three, because every turn re-reads the context before it.
- Two identifiers on the viewer's line get one sentence. `srs_view.py FR-A-010 FR-A-020` used to answer with the usage block and `unrecognized arguments`; it now says that the card shows one requirement at a time, names both, and points at `--cite` for several — the commonest misuse an agent makes, answered where it is made (`FR-VIEW-010`).
- The agent guides are shorter, with every rule kept. `AGENTS.md` and `skeleton/AGENTS.md`; measured with `srs_cite_eval.py`, a fresh instance cited as printed in 86 cases of 100 after, against 84 to 87 before.

### Fixed

- The dating tool orders what it could not date by number. `srs_dates.py` named uncommitted requirements sorted as strings, `FR-CORE-1000` before `FR-CORE-200`; it now orders them as every other tool does, and `INV-SPEC-090` names it.
- A decision that opens with a front matter is cited. `srs_view.py --cite ADR-0019` answered "no decision" for a file whose heading stood after a `---` block with `status: принято` in it — the reader took the first non-blank line as the heading. The head a decision has is now stated in the standard and read as stated: the heading after nothing but an optional front matter, the status from the front matter's `status` key or a `- **Status:**` line, cited as written (IF-SPEC-030, FR-VIEW-330).

### Upgrade notes

- A project adopted before this release still holds its own `specs/README.md`, and an upgrade does not replace a file without the marker. To bring it to the same state a new adoption reaches: `git mv specs/README.md specs/archive/README-before-srs-dd.md`, then `python3 <framework-clone>/tools/srs_init.py <target> --defaults` installs the standard in its place; the `srs-init` procedure's adopt step says what to do with the archived file.

- The rewritten procedures replace the shipped ones on upgrade; nothing a target wrote into its own `AGENTS.md` is touched without `--force`. The two viewer flags are additions: a listing without `--statements` prints what it printed before.

## [0.18.0] — 2026-09-19

### Added

- The architecture checker reads the edges a project computed. `arch/edges.json` lists what the code depends on as pairs of files, each with an optional note; the checker resolves each end to the element that carries it and compares the edge with the declared model exactly as it compares a Python import, reporting an undeclared one under the existing `dependency-undeclared` rule. A project in any language gets the reflexion check; the file is the project's to produce and keep fresh, and an element identifier as an end is refused with the reason (`FR-ARCH-260`, `IF-ARCH-040`, ADR-0026).
- Every layer cites its own records. `srs_arch.py --cite E-NNN…` and `srs_grounds.py --cite ID…` print an element or a register record in the form the viewer prints a requirement — identifier, title, file, status — and `srs_view.py --cite ADR-NNNN` cites a decision by the number in its heading. The viewer reads the specification and nothing else, so each tool resolves what it holds (`FR-ARCH-270`, `FR-GND-540`, `FR-VIEW-330`).
- A listed requirement names the file it is written in. `--list` and `--code` print identifier, status, title and file, the four parts of a citation, so a procedure reading the list before naming a requirement has all of them (`FR-VIEW-320`).
- The graph of a selection can be written as an image. `srs_view.py --svg PATH` writes the graph of the requirements the filters select as one self-contained SVG, colours resolved, deterministic; `--around` widens the selection by one link in either direction, which is what shows an area's place in the specification rather than a column of boxes (`FR-VIEW-340`). This repository's pipeline publishes `readme-graph.svg` beside the page at every deploy (`FR-CI-110`).
- The agent guides carry three more rules. A report to a person is written in sentences that follow one another, with a list or a table kept for what the reader counts or compares (`FR-SKILL-270`); a statement about what the project's files say is checked against the source before it is sent, not against a memory of an earlier reading (`FR-SKILL-280`); and every procedure the framework ships is a plain markdown file an agent without a skill system, or a person, can follow as written (`NFR-SKILL-010`).
- Whether a fresh agent follows the guide is measured. `tools/srs_cite_eval.py` asks a fresh Claude Code instance the questions in `tests/eval/citation-questions.txt` and scores how each answer names records — as the tools print them, retyped, or bare. A measurement run by hand before and after a change to the guides, never a gate; it stays in the framework repository (`FR-SKILL-290`).
- This repository's landing page is specified. A `DOC` area of twenty-one requirements says which eleven sections the page consists of and why in that order (ADR-0027), what each section owes its reader and which requirements it restates, and holds what a test can read to the repository: documented flags accepted by their tools, headings in order, the example requirement passing the checker, the skills table equal to what the installer copies, the map equal to the top level, exit codes equal to the installer's, every link resolving, the picture named as the pipeline publishes it (`FR-DOC-010` to `FR-DOC-210`). The grounds register carries the hypothesis it rests on, `H-030`, and a bet for every one of them.

### Changed

- `FR-SKILL-200` covers any record named to a person, not requirements alone. An element, a grounds record and a decision are cited as a requirement is, and the guide states the unit (the first mention in a message, a plan or a report, never a session), the form (as printed, no bold, no backticks, nothing inside the brackets), that a mention in passing is a mention, that a span named as a set is one name, that a report under any procedure's template is bound, that the check happens at sending, and that commit messages and the changelog name identifiers bare.
- `CLAUDE.md` imports `AGENTS.md` instead of pointing at it. One `@AGENTS.md` line, here and in the skeleton, puts the guide into every Claude Code session; measured with the new tool on this repository: a fresh instance behind the pointer named records bare in 87 cases of 100, and with the guide imported in 16.
- The landing page is reworked under the new `DOC` requirements. A plain sentence before the standards, the agents it is built for named, a two-command dry run, the agent pointed at its section, a picture of the page's own requirements after the problem section, five benefits where there were nine, the agent section shortened with the installer's modes and exit codes moved to `docs/agents.md`, a row for the architecture procedure and rows for the five top-level paths the map lacked.
- The `srs-arch` procedure names the two dependency findings it had left out. A dependency the code has and the model does not, and a circle, were reported by the checker and unread by the procedure; and `docs/upgrade.md` names both settings of the layer where it said one.
- The `srs` procedure reads before it reports and cites from `--cite`. What it hands a person is read off the files in the same report, and `srs-bet` and `srs-arch` point at their own tools' `--cite`.

### Fixed

- Three stale claims on the landing page, found by the new instruments on their first run. It credited `srs_baseline.py` with the viewer's `--diff`, listed nine procedures while ten shipped, and mapped no row for `.github/`, `.githooks/`, `AGENTS.md`, `CLAUDE.md` or `LICENSE`.
- `docs/upgrade.md` said the architecture layer had one setting; it has two. `requirements` had been the second since 0.17.0, and the sentence stood for the whole release.

### Upgrade notes

- The agent guides changed and are precious, so a project that has installed already keeps its old `AGENTS.md` and `CLAUDE.md` until `--force`. To get the two changes without a forced refresh: in `AGENTS.md`, the rule on naming a record to a person now covers elements, register records and decisions, states the form of a citation and exempts commit messages; in `CLAUDE.md`, replace "Read `AGENTS.md` first" with a line holding only `@AGENTS.md`, which imports the guide into every Claude Code session — measured on the framework's own repository, that one line took bare identifiers in a fresh instance's answers from 87 in 100 to 16.
- Where you keep the architecture layer, the checker now reads `arch/edges.json` if it exists and does nothing new if it does not. To get the dependency check for a language other than Python, write the file as a JSON list of objects with `from` and `to` naming repository-relative files and an optional `via`, by a script of your own or by hand; `srs-dd/arch.md` says the shape. The checker never writes it, and a stale file is silent the way an absent one is.
- `srs_arch.py --cite` and `srs_grounds.py --cite` are new flags on tools you already have; nothing to change, and the upgraded `AGENTS.md` names them.
- `srs_view.py --list` and `--code` print one more column, the file; a script that parsed those lines by position reads the file as a fourth field now.

## [0.17.0] — 2026-09-17

### Added

- The architecture layer can derive what a part carries from the files it owns. `arch/arch-config.json` takes `"requirements": "derived"`; under it an element's `requirements` key is optional, the checker counts as carried every `implemented` or `partial` requirement whose `code` names a file the element owns, together with whatever the record still names, and nothing is written back into a record. A specification written by capability puts every requirement in two or three parts, and a list of two hundred identifiers kept by hand is a list that stops being read; the projection lives in the generated map instead, which the gate already compares (`FR-ARCH-240`, ADR-0025).
- The map marks what the record names apart from what was derived. Under `derived`, a written entry is bold and a computed one plain, with a legend above the table saying so, because the two are different claims — that a part answers for an obligation, and that it owns the files the obligation names (`FR-ARCH-250`).
- Elements that depend on each other in a circle are reported. A new architecture rule, `element-cycle`, names the elements on a circle of declared `depends_on`, once, from where it closes; a warning the project prices like the rest, because nothing the checker computes is broken by one (`FR-ARCH-220`).
- An element's dependency has to name an element the layer carries. A `depends_on` entry naming no element is an error naming both, the way a `requirements` entry naming no requirement already was; a cancelled element is present and is not this rule's finding (`FR-ARCH-230`).
- A cycle in `depends_on` links is an error of the specification checker. A set where each requirement is declared meaningless without the next is meaningless without itself; the walk is separate from the derivation fields, so a path alternating between the two graphs is reported by neither, and the error carries no rule name and cannot be lowered (`FR-CHK-240`).
- The viewer states every declared area with how many requirements it holds. Beside the count it already prints ahead of a search, of what describes a file and of the coverage gaps, and on request through `--areas`; an area a project drew and has not filled reads as 0 rather than going missing (`FR-VIEW-250`).
- The page links every document in `specs/` that states no requirement. The introduction, the overview and the verification notes were never offered, because the list was a copy of the checker's skipped set kept by hand; it is derived from the parse now, and `specs/archive/` stays out (`FR-VIEW-260`).
- A text search reads the prose as well as the requirements. `--grep` reaches the glossary, the introduction, the overview, the verification notes, the constitution and the decision log, naming the file and the line of each hit; the standard, the matrix, the open issues, the baseline log and the archive stay out, each for a reason written beside the exclusion (`FR-VIEW-270`).
- A search says what it left out. The prose because a filter asked about requirements, a document the project does not have, or hits past the fortieth — each is stated rather than silently cut (`FR-VIEW-280`).
- A search for text that is a path is pointed at the mode for paths. In addition to the results rather than instead of them, and only for a path inside the repository (`FR-VIEW-290`).
- `--code <path>:<line>` names what the annotation covering that line marks. And how many requirements the whole file answers for, with the command that lists them; beside the path mode rather than folded into it: the path mode answers from `code`, `tests` and annotations, this one from annotations alone (`FR-VIEW-300`).
- The page links into the repository when told where it is. Files by path and requirements by line; `--repo-url` on the command line wins over `repo_url` in `specs/srs-config.json`, since the pipeline knows the commit and the configuration names a branch; the behaviour had a flag since 0.5.0 and no requirement, and the suite never exercised it (`FR-VIEW-310`).
- A question about how the system works starts from its own vocabulary. The `srs` procedure and the agent guides start such a question at the glossary, the introduction and the overview, then the areas, then one requirement — a lookup by number needs a number nobody has handed you, and a search over requirement text finds the word you guessed (`FR-SKILL-240`).
- A procedure that searches reports what it searched, not only what it found. The area asked, the words tried and the paths given, in the authoring dialog, the harvest sweeps, the everyday loop and the check procedure, so that "found nothing" can be told apart from "looked for nothing" (`FR-SKILL-250`).
- The audit proposes the links an area lacks. A third dimension beside spec ↔ code drift and test adequacy: area by area, one link at a time, stopping at the proposal — because the checker proves that every link written resolves and cannot prove that any was left out (`FR-SKILL-260`).
- Fifteen requirements in all, none removed.

### Changed

- Every area has been read once for missing links. Twenty-nine links were written and three reversed across the eight areas, two of the reversals found by the new cycle rule refusing the new edge while the old one stood; the register's and the layer's invariants now derive from the ones they mirror in the specification, and `FR-ARCH-220` records its deliberate divergence from `FR-CHK-240` — the first use of `conflicts_with` in this specification.
- `FR-CI-040` obliges the pipeline to hand the viewer the repository URL. At the built revision, standing on `FR-VIEW-310`, where it used to ask for links back to the source without saying who made them; `ci/github-workflow.yml` is named among its files.
- `FR-ARCH-070` and `FR-ARCH-080` say `carries` where they said `names`. Nothing changes for a layer that keeps the field written; what an element carries under `derived` is defined by `FR-ARCH-240`.
- `FR-SKILL-050` binds the audit to report what it finds and change nothing. It said "drift between the specification and the code" — a missing link is drift inside the specification with the code no part of it. `FR-SKILL-100` is titled "The check procedure names what to run" and points at the two gates its statement names conditionally.
- Three fields were tightened by a word or a path. `FR-ARCH-140` names `skeleton/arch` among its files, as its twin `FR-GND-300` names `skeleton/grounds`; `FR-VIEW-250` binds the viewer's answers rather than the baseline row it also prints, and `FR-VIEW-260` says document where it said file.
- The specification standard says more of what the checker does. It names the files it skips outright, states under Links that a resolving link is all the checker proves, and names the self-link and the dependency cycle among what the checker catches. The `srs-audit` skill's title and description, and the four places that route a request to it, name the third dimension.
- `specs/91-open-issues.md` was re-measured by running its claims. The entry on frames became ADR-0024, and three entries opened during this cycle — the link graph on the floor the checker sets, an element's dependency resolved against nothing, the page's source links promised in one area and built in another — were settled by it.
- The landing page stops counting requirements. The count went stale the day it was written; the page also puts the register's own sentence back beside the register.

### Fixed

- The architecture checker refuses a configuration whose top level is not an object with exit 2 and one line, where it used to raise a traceback on `[]` (`IF-ARCH-020`).
- One rationale claimed that searching for the path it names returns nothing, which its own sentence had made false.

### Upgrade notes

- A cycle in `depends_on` links is now an error, and the upgrade ends by running the checker in your project. If it reports `cycle in depends_on links`, the tools are already in place and nothing is lost: break the cycle in the requirements it names and run `python3 srs-dd/tools/srs_check.py` again. Neither project carrying this framework held one when the rule was written.
- Where you keep the architecture layer, two rules are new. An element whose `depends_on` names no element is an error, so a layer that carried such a slip fails until it is corrected; and `element-cycle` is a warning that fails `--strict`, lowered under that name in `arch/arch-config.json` like the rest.
- Deriving what a part carries is opt-in. Nothing changes until `arch/arch-config.json` says `"requirements": "derived"`; the default is `written`, and a layer written before this release reads exactly as it did. The standard describing the mode, `srs-dd/arch.md`, is refreshed only with `--force`, so a project keeps its old copy until `python3 srs-dd/tools/srs_upgrade.py --yes --force`; the `srs-arch` skill, which points at the mode, is refreshed either way.
- The agent guides gained the vocabulary entry and are precious, so a project that has installed already keeps its old `AGENTS.md` and `CLAUDE.md` until `--force`; the `srs` skill carries the same entry and is refreshed either way.

## [0.16.0] — 2026-09-04

### Added

- The architecture layer is an optional register in `arch/`. Its records name the parts the system is cut into, the files each one carries and the requirements it holds; it is a sibling of `specs/` with its own standard, configuration and checker, and `ADR-0023` records why it is not a sixth requirement type and not an external model.
- `srs-dd/tools/srs_arch.py` reads that layer against the specification. It reports a file a requirement names and no element carries, a realized requirement no element carries, an element that answers to nothing, and an import crossing into another element the model does not declare; it regenerates `arch/90-map.md` on the same terms the grounds dashboard is regenerated.
- `srs_arch.py --drivers` ranks the requirements that drive structure. Incoming links decide the order and the type breaks ties, and it prints the few that lead as candidates for a person to accept.
- `srs_init.py --arch yes|no` installs the layer or declines it. `srs_upgrade.py --arch yes` adds it to a project that has none, and an upgrade refreshes the layer only where it already is.
- `srs_view.py --cite <ID>…` prints a citation ready to paste. It gives the identifier, the title, the file and the status, for several identifiers in one call.
- The `srs-arch` skill travels with the layer. The `srs` procedure gains a step beside the one it has for the grounds register: before changing a file, read which element carries it.
- A project's gate compares its architecture map. The CI templates regenerate `arch/90-map.md` and fail when the committed copy differs from it, on the same terms the grounds dashboard is already compared, and the step is inert in a project that keeps no layer; until now the map was generated and committed in every target and looked at again by nobody (`FR-ARCH-170`).
- Twenty-eight requirements in all, none removed. They are the `ARCH` area, `FR-VIEW-240`, `INV-SPEC-070` and `FR-INIT-200`.

### Changed

- A citation of a requirement carries its title, its file and its status. The line number is out of it, because a line moves with the next edit above it while the file and the status keep, and `srs_view.py --cite` prints the whole thing rather than leaving it to be typed (`FR-SKILL-200`).
- `srs-dd/standard.md` no longer tells a plan to name requirements by number. That instruction sat closer to the writing than the rule asking for the full name, so the rule lost every time; the `srs` procedure changed with it.
- Markdown written by hand is no longer wrapped to a width. A line breaks where the meaning breaks and never inside a sentence, because the renderer does the wrapping (`INV-SPEC-070`), and the specification, the guides and the standards were reflowed accordingly.
- A statement counts as different by its words, not by where its lines end. Comparing the raw text made that reflow report every statement as changed, which is the reading `srs_view.py --diff` exists to spare its reader (`FR-VIEW-050`).
- Three requirements now name every file they govern. `NFR-SPEC-010`, `CON-SPEC-030` and `FR-SKILL-020` quantify over all tools, all commands and all skills, and their `code` fields had stopped at the files that existed when each sentence was written — so asking what governed the architecture checker, its procedure or its standard answered as though no such rule reached them.
- Two statements name the architecture layer where the code already did. `FR-INIT-060` counts its standard among the files an upgrade replaces only with `--force`, and `FR-SKILL-100` names its checker among the checks a finished change calls for.
- `FR-CHK-100` names two configuration faults it always refused. An empty list where the checker needs one, and an area name no identifier could carry, both exited 2 already; the suite asserted the second of them, which made it a test proving what the specification did not say.
- The citation rule reaches every procedure that reports requirements. `srs-new`, `srs-harvest`, `srs-baseline`, `srs-bet`, `srs-arch` and `srs-release` now name what they found the way `AGENTS.md` asks; the rule bound them all along, and only the three carrying a reminder obeyed it. In `srs-release` it binds the difference shown to the maintainer and not the changelog section, where a citation would break the one-line print of an upgrade and record a status that moves (`FR-SKILL-200`).
- The overview, the standards and the landing page say what ships now. Each enumerated the parts of the system and had fallen behind the layer, the two suites it added and the requirement count; the overview names its commands rather than counting them.
- An upgrade refreshes the agent guides under `--force`. They were listed among the files it replaces with that flag and were replaced by nothing, because a guide is filled in rather than copied and an upgrade had no answers to fill it with; `specs/srs-config.json` now records the project's name beside the width it already kept, and a project installed before that falls back to its directory (`FR-INIT-200`).
- The pre-commit report names the bets on every file a commit changes. A requirement owns the files its `code` and `tests` fields name, and somebody changing one of those is exactly who the report was written for; it spoke only when a specification file moved, which is not the commit that matters (`FR-GND-310`).
- `FR-ARCH-060` says which requirements its rule speaks for. It reports a file no element carries for a requirement that is `implemented` or `partial`, which is what the checker filtered on from its first commit while the sentence left it out — and a rule narrower than its sentence fires correctly on everything anybody tries.
- The upgrade procedure says which standards it leaves alone. Its list of untouched files was written before the standards became precious in 0.14.0, so a maintainer who had edited one was never told that `--force` would replace it.

### Upgrade notes

- Your `AGENTS.md` and `CLAUDE.md` are now replaced by `--force`, and were not before. The flag always said so and the installer always declined; if you have edited either, run the upgrade without the flag first and read what it lists as skipped, and use the guided merge the `srs-init` skill offers rather than the flag. That is also how to take the new form of a citation, which changed in the guides this release ships.
- The map check does not reach a project that already has the layer. The CI template is a file a project may have edited, so an upgrade refreshes it only with `--force` (`FR-INIT-060`); to take the check, re-run the installer with `--force`, or copy the `arch/arch-config.json` block out of `ci/github-workflow.yml` or `ci/gitlab-ci.yml` by hand.
- The architecture layer is not added by an upgrade. To install it, run the upgrade with `--arch yes`; to be rid of one, delete `arch/`, `srs-dd/tools/srs_arch.py` and the `srs-arch` skill, and nothing else refers to them.
- A project that installs the layer starts with no elements and a map of none, which its own checker accepts. The ownership rule reports every file a requirement names until elements are written, so `arch/arch-config.json` is where that rule is lowered while the parts are being described.
- Markdown line width is this framework's own rule and reaches no target. Nothing reflows a project's files, and no gate looks at markdown in a target or here.

## [0.15.1] — 2026-08-31

### Changed

- The guides and procedures the framework ships cite no requirement number.
  Where one was illustrated with a number the shape `FR-<AREA>-<NNN>` stands instead: a project whose first area is `CORE` — the one a fresh install offers — could look `FR-CORE-020` up and find a requirement of its own under a title the guide never meant.
- `CON-SPEC-020` no longer qualifies what may not travel by area.
  What it forbids is a citation of any requirement identifier, not only one of this framework's, and it says cite rather than contain; `FR-INIT-180` drops the same qualifier, which is what the installer's annotation removal always did.

### Fixed

- The advisory job that reads the example project takes its list of files to copy from the installer instead of a hand-written pair.
  That pair went stale when the checker was split from its parser, and the job had been failing on the missing file rather than on the specification it exists to read.
- The check that guards the payload reaches any area in the guides and skills it walks, and walks a target installed with both CI templates and the grounds register — neither was examined before, and the templates become a project's pipeline and hook.
- `CONTRIBUTING.md` no longer says a leaked identifier fails a stranger's checker, which it does not, and no longer tells contributors to keep annotations out of the shipped tooling, which `ADR-0022` reversed.

## [0.15.0] — 2026-08-28

### Added

- A grounds register records what the requirements stand on.
  It is optional, and a project that declines it receives none of what follows.
  `grounds/` holds five kinds of record — an ideology says who the product is for, a frame says what it will not do for anyone, a hypothesis says something about the world that could turn out false, a bet joins a requirement to the hypotheses it rests on, and a declaration says a requirement rests on nothing and why.
  `srs-dd/tools/srs_grounds.py` checks them and regenerates `grounds/90-dashboard.md`; the `srs-bet` skill is the procedure.
- A hypothesis is judged against its own arithmetic rather than by eye.
  The threshold is declared before the first measurement in a fixed grammar, and a verdict that disagrees with what the numbers compel is reported — including a value that crosses the threshold by less than a sample of that size can miss by, which has refuted nothing.
- The register reads its own history, not only its files.
  A threshold moved after the first measurement was recorded under it, an evidence row that once existed and no longer does, and a widening of what may move an ideology are each reported from the git history, and a history that cannot be read says so instead of passing in silence.
- A specification can be dated from its own history.
  `srs-dd/tools/srs_dates.py` fills the `created` field of every requirement that lacks one, reading the date from the commit that introduced it, and the installer offers this to a project adopting the framework with an undated specification.
- The rendered page explains its own notation.
  The verification method is drawn as a single letter and the page now says which letter means what, both in a legend above the list and on the mark itself.
- Authoring a requirement asks what it stands on.
  Where the project carries the register, the `srs-new` dialog asks whether a hypothesis already recorded carries the new requirement, whether it rests on none, or neither — and never invents a hypothesis to fill the gap.

### Changed

- The bet's `served_by_any` key is gone before it was ever released.
  It was declared in the standard and asked for by the procedure, and nothing read it — not the checker, not a requirement, not a test.
  The format may gain keys and may not lose them, so this was the last release that could take it back.

- The record shape is read by one parser instead of copied.
  `srs-dd/tools/srs_parse.py` is a new file, and `srs-dd/tools/srs_check.py`, `srs-dd/tools/srs_grounds.py` and `srs-dd/tools/srs_dates.py` all import it; none of the three works without it.
- The framework's version has one home.
  It lives in `srs-dd/tools/srs_parse.py`, the one file both checkers must have beside them, and each re-exports it;
  the release command bumps that file.
  The grounds checker used to carry a second copy that nothing bumped, which would have announced 0.14.0 from this release onwards.
- The tooling ships without this framework's identifiers.
  Its `implements:`/`verifies:` annotations are how this repository checks its requirements against its code, and the installer now removes them as it copies, leaving each line in place so line numbers still match.
  A project that declared one of this framework's requirement areas used to receive an annotation resolving to its own requirement under that number.
- An install can record the line width a project's code follows.
  The setup procedure reads it out of whatever the project already states it in — an `.editorconfig`, a formatter's configuration, a contributing guide — and confirms it before passing it on; the installer writes it to `line_width` in the configuration and names it in the agent guide.
  A project that states nothing gets no key and no line, and no gate checks source formatting: that is a linter's job, not this framework's.
- A run that could not read the history says so.
  One rule compares baseline tags against the log, and outside a repository — or with no git on the path — it could not run at all while the run still reported no errors.
  The checker now prints a note naming what went unchecked.
  A repository with no tags stays silent, because that answers the question rather than leaving it unasked.
- A hypothesis is put against the frames before it is admitted.
  The layer recorded frames and never applied them: nothing connected a frame to a hypothesis, so a claim a frame forbids could be recorded, staked on and built against in silence, and no procedure ever wrote a refusal into a frame's journal.
  The `srs-bet` dialog now asks, and a refusal takes a row in that frame's journal.
- Every copied tool says which release it came from.
  The version is stamped in the header of each one, so a tree copied by hand or left half-upgraded can be read rather than guessed at.
- The page compares every field the terminal's `--diff` does.
  Three of them — `conflicts_with`, `superseded_by` and `exempt` — were compared by the command and missing from the snapshots the page carries, so a pair of baselines differing in one of those alone read as changed in the terminal and unchanged on the page.
  The snapshots grow by three mostly empty fields and the two answers agree again.
- The graph's note names what was left out, not only how many.
  Past the node limit the page said how many nodes went undrawn and nothing about which, while the cut runs down the sorted identifiers and takes whole families at once — on this repository's own page every interface, every invariant and every non-functional requirement.
  The note now lists each family with its count.

### Fixed

- Freezing a baseline and cutting a release refused on different terms while every document said they refused on the same ones.
  The baseline command runs the checker plainly and the release runs it strictly, so a project carrying warnings can freeze and cannot ship; the two requirements, the Baselines section of the specification standard and both procedures now say which is which.
  Neither command changed.
- Three sentences in the specification standard stated a checker rule narrower than it fires.
  An empty `code` field is reported for `partial` as well as `implemented`; `superseded_by` is reported on anything but a `superseded` requirement, not only where a replacement is missing; and an annotation pointing at a withdrawn requirement is warned about as one pointing at a superseded requirement is.
  The rules were already doing all three.

### Upgrade notes

- The register standard says where the names of its rules come from, the way the specification standard already did: the checker lists them when you name one it does not know.
- The register standard states two limits it used to leave silent, and both are limits rather than changes: how a hypothesis is measured lives in its prose and no rule reads it, and where a measurement came from is not recorded at all — so several hypotheses measured off one stream read as well grounded as several measured separately, and only a person knows the difference.

- Upgrading rewrites more of `tools/` than a version bump would suggest.
  Every tool loses this framework's `implements:`/`verifies:` comments and gains a version stamp in its header, and the comments that cited a requirement by number now say the same thing in words.
  No executable line changed, and the removal keeps each annotation's line, so a traceback still names what it named in the framework's own copy of that release.
- The register is not added by upgrading.
  `python3 srs-dd/tools/srs_upgrade.py` refreshes the tooling and leaves your project exactly as opted-out as it was; `python3 srs-dd/tools/srs_upgrade.py --grounds yes` adds `grounds/`, its configuration and the `srs-bet` skill.
  Nothing about the specification changes either way, and no rule of this release requires a requirement to be named by a bet — that absence is the register's most useful reading and is protected rather than filled.
- `srs-dd/tools/srs_parse.py` must be present.
  Three of the shipped tools import it — the specification checker, the grounds checker and the dating command — so a project that copies tools by hand, one file at a time, has one more file to copy than in 0.14.0.
- Where you take the register, its findings are warnings and a `--strict` gate fails on them.
  Every rule name is a key under `rules` in `grounds/grounds-config.json` and can be lowered to `report` or silenced with `off`, the same way `specs/srs-config.json` tunes the specification checker.
- The corrected specification standard arrives only with `--force`.
  `srs-dd/standard.md` is one of the files an upgrade leaves alone unless asked, so a project keeps its own copy — including the Baselines paragraph this release corrected — until `python3 srs-dd/tools/srs_upgrade.py --yes --force` refreshes it, and then only where that copy still carries its `SRS-DD-<version>` marker.
  The skills are refreshed either way, so for one cycle the baseline procedure points at a paragraph the project has not received yet.

## [0.14.0] — 2026-08-18

### Added

- The annotation check works in both directions now.
  A file a requirement names in its `code` or `tests` field is expected to carry `implements:`
  or `verifies:` for that requirement, and a file neither the specification nor an annotation claims is reported by name.
  Both are warnings, `annotation-unpaired` and `annotation-absent`, so a project decides when to take the queue (FR-CHK-200, FR-CHK-210, ADR-0014).
- A path a requirement names is checked to exist by a rule of its own.
  It was stated inside the rule that obliges a realized requirement to name something, and a stale path turns the traceability matrix into fiction whether or not the field is empty (FR-CHK-055).
- The rendered page lists what outlived a cancelled requirement.
  A live requirement still deriving from it, a file its `code` field named that nothing live claims now, an annotation still naming it: three rules report these one line at a time to whoever ran the checker, and the reviewer being asked to approve the cancellation reads the page (FR-VIEW-210).
- The JSON the viewer emits is a published interface now.
  What is promised is every requirement with the fields of its block, where it was read from, and the reverse links computed for it; two suites already parsed it, one of them the guard that no requirement of this framework leaks into a target (IF-VIEW-010).
- Narrowing the list of requirements is stated rather than implemented.
  The viewer has filtered over metadata and over text since it was written, which made it the one behaviour here that could have been deleted without a requirement noticing (FR-VIEW-220).
- A rule name the checker has published keeps its meaning.
  It is never renamed and never given to a different rule: those names are a vocabulary other people's `specs/srs-config.json` and `exempt` fields are written in, and a rename breaks them by refusing to start (IF-SPEC-020).
- A requirement states exactly one obligation.
  The mechanical half is the two-verb rule the checker already enforces; the half no script reaches — one verb carrying a list of separable objects — is held by whoever writes and reviews a statement (INV-SPEC-060).
- A suite asserting something is absent has to be able to fail (FR-CI-080).
- A suite working on a target leaves its own repository's git state alone.
  What it creates under `/tmp` is its business; the repository it was started from is not (FR-CI-090).
- An observation is reported as a finding only once it is one.
  The procedure reporting it establishes what follows and says so with the finding, or drops it: an agent reading a specification notices far more than matters, and a list that mixes the two is skimmed entirely (FR-SKILL-170).

### Changed

- The installer refreshes the standard, `srs-dd/standard.md`, under `--force`.
  It moves with the framework now instead of staying at whatever version installed it, and it joins the files a project may already own rather than the tooling, because adopt deliberately keeps a project's own copy and refreshing without a flag would undo that at the first upgrade (FR-INIT-060).
- The marker on an installed file now carries the framework version.
  `SRS-DD-<version>`, matched as a pattern, because the bare name turns up in ordinary prose (FR-INIT-060).
- A `partial` requirement with an empty `code` field is now an error.
  It is what `implemented` already was: the two statuses differ by how much is built, not by whether anything is (FR-CHK-050).
- A cancelled requirement no longer hides the code its `code` field named.
  The proportion of source files no requirement references counts only requirements that have not been cancelled (FR-VIEW-040).
- The checker's exit codes state the condition for exiting 0. It is no error, and under `--strict` no warning either — which was true before and left implied (IF-CI-020).
- Links are recorded in one direction between two requirements.
  That is what the rule always meant and not what it said (INV-SPEC-020).
- The skills point at the standard rather than restating it.
  The requirement template went out of the `srs` skill, where it was a second copy of the markup rules that nothing referenced (FR-SKILL-020).
- The standard-library-only promise is made of every Python tool.
  It names all six, the three commands added since it was written included (NFR-SPEC-010).

### Fixed

- Ten assertions in the test suites could not fail.
  Each was written `! grep -q PATTERN file`, and POSIX exempts a command negated with `!`
  from `set -e`, so the suite walked past whether the pattern was there — including the checks that `--up` prints no downward subtree, that a shallow clone offers no baseline picker, and that a refused baseline left no row behind (FR-CI-080).
- The suites no longer write into the index of the commit being prepared.
  A pre-commit hook exports `GIT_INDEX_FILE` and `GIT_DIR`, every suite inherited them, and a `git add -A` meant for a throwaway target under `/tmp` staged that target's paths into this repository's commit; `git commit` then answered "invalid object … Error building trees" with no hint why (FR-CI-090).

### Upgrade notes

- Two new warnings may report on your project the first time you upgrade.
  `annotation-unpaired` names a requirement whose `code` or `tests` field points at a file that does not carry `implements:` or `verifies:` for it; `annotation-absent` names a file under your code or test roots that no requirement references and that claims nothing itself.
  Both are warnings, so only a `--strict` gate fails on them.
  Lower or silence either in `specs/srs-config.json` under `rules`, and excuse `annotation-unpaired` for one requirement with `exempt: [annotation-unpaired]` in its own block.
  A project that adopted the framework starts with `annotation-absent` set to `off`, because that rule fires on every unclaimed file in a codebase of thousands; switching it on is what finishing the adoption means.
- A requirement with status `partial` and an empty `code` field now fails the checker where it used to pass.
  Only `implemented` was an error before.
  Fill the field with the files carrying the part that is built, or move the requirement to `deferred`, which is the status for approved and not begun.
- `--force` does not recognize the files it installed in a project set up before this release, and says so: `.gitattributes`, `.githooks/pre-commit` and `srs-dd/standard.md` are reported as "no SRS-DD marker — not ours, merge manually" and left alone.
  The marker the installer looks for now carries a version and the files earlier releases wrote carry the bare name.
  To hand those files back: in `.gitattributes` and in `.githooks/pre-commit`, change `SRS-DD` to `SRS-DD-0.14.0` in the comment on the first lines; in `srs-dd/standard.md`, which earlier releases installed with no marker at all, insert `<!-- SRS-DD-0.14.0 — installed by the framework; --force overwrites local edits -->` as the second line.
  `--force` refreshes all three from then on and keeps the marker current by itself.
  Check what a refresh would overwrite with `--dry-run` first if you have edited any of them.

## [0.13.0] — 2026-08-12

### Added

- The metadata block declares which keys are required.
  `status` and `verification` are; everything else is optional, and a key the checker does not know stays a warning — which is what lets a later version add one without breaking a specification written against an earlier one (IF-SPEC-010, FR-CHK-170).
- The `srs-check` skill names and runs the checks a change calls for.
  It reads the `verification` method and the `tests` field of every requirement the change touched, offers exactly those, and says in words what a person still has to look at (FR-SKILL-100).
- The `srs-page` skill renders the specification and opens it.
  It also says what the commands do not: the file is self-contained and can be sent to somebody, `--repo-url` is what makes its links to the code work, and CI may already publish the same page (FR-SKILL-110).
- Authoring a requirement and building it are two acts now.
  `srs-new` ends at the written requirement and the decision the discussion settled, and `srs` gained a second way in — from an approved requirement nobody has built yet, not only from a file about to change (FR-SKILL-090, ADR-0006).
- Whoever writes a statement judges what no checker reaches.
  One capability, verifiable, unambiguous, about behavior rather than implementation — no word list can do it, because what reads as vague depends on the sentence and a specification may be written in any language.
  It is asked of every procedure that puts a statement in the file, not only the authoring dialog: `srs-harvest` judges a mined batch before showing it, where a sentence read off an `if` sounds precise and says nothing testable, and `srs` judges a statement it rewords while closing the loop, which is where a repair quietly grows a second capability (FR-SKILL-120).
- The authoring dialog checks the verification method against the statement.
  `T` declared over a sentence no test could assert used to surface much later, when the requirement was built and somebody had to write a test that could not be written; the sentence and the method are on the table together in one step, which is where the question costs nothing (FR-SKILL-140).
- The baseline procedure offers an audit before it freezes.
  Scoped to the requirements the diff names, because auditing everything at every baseline is the step people stop taking (FR-SKILL-130).
- The graph draws every kind of link, told apart by its own form.
  Layers still come from `derives_from` and `refines` alone — a layer claims a level of abstraction, and a requirement must not sink because something it needs sits above it (FR-VIEW-160, ADR-0010).
- The graph can be narrowed to one requirement's surroundings.
  Pick a root and a distance, and the rest is hidden; a drawing of everything is the one view a specification of any size cannot use (FR-VIEW-150).
- `srs_view.py --open` renders the page and opens it.
  It implies `--html` when no path is given, so reading the specification is one word (FR-VIEW-140).
- A requirement that says it is verified by test and lists none is reported.
  Only where the method is `T` — one verified by inspection or analysis has no test by design, and reporting those would bury the ones that mean something (FR-CHK-140).
- A requirement no link touches is reported.
  Total isolation is the one case where a forgotten link shows: the checker can prove that what is written resolves, never that something was left out (FR-CHK-150).
- What a rule costs is the project's to set.
  Every rule short of an error now carries a name, and `rules` in `specs/srs-config.json` lowers one to a note that never fails `--strict`, or silences it; a single requirement excuses itself with `exempt: [rule-name]` in its own block, where the excuse is diffed in review and shows on the page (FR-CHK-160, ADR-0008).
- A retired key is reported by name.
  Where a later version of the format renames or withdraws one, the checker says which version did it and what replaced it; the framework never rewrites your specification, it tells you what to change (FR-CHK-180, ADR-0009).
- A requirement is reachable from every view of the page.
  Links in the dashboard and in a baseline comparison, and nodes in the graph, now open the requirement they name — switching to the view that renders it and clearing a filter that would hide it (FR-VIEW-130).
- A requirement can be withdrawn as well as replaced.
  `withdrawn` is the status for one cancelled with nothing to take its place: the record and its number stay dead as they do for `superseded`, and no successor is named or expected (INV-SPEC-050).
  Until now the only way out of the lifecycle demanded a replacement, so a dropped requirement stayed `deferred`, where it reads as approved and merely late.
- A requirement left standing on a withdrawn one is reported.
  Withdrawing is the one edit that breaks requirements it never touches, so the checker names both ends and what the dependant would have to become (FR-CHK-190).
  `conflicts_with` is not counted — a divergence from a withdrawn requirement has lost nothing it stood on.
- A kind of link can be left out of the graph.
  Every swatch in the link legend is a control now: press it and that relation goes from the drawing, wherever it runs.
  Drawing all four and subtracting is what FR-VIEW-160 argued for, and the subtracting half had never been built — a root and a radius, which cuts by distance rather than by kind, had been taken to satisfy it (FR-VIEW-150).
- The audit counts a test as proof only if it could fail.
  For each case it would call covered it names the change to the code that would turn that test red, because reading a test says what it mentions and not what it would catch.
  A statement carrying two obligations with a suite that exercises one, or a rule firing on several fields with a fixture for one, both read as covered and both stay green when the behaviour is deleted (FR-SKILL-160).
  Named, not run — the audit executes nothing.
- The `srs` skill gained a withdrawal procedure.
  It shows what points at the requirement, grouped by which field breaks, and offers eight ways to settle each dependant before the status changes (FR-SKILL-150, ADR-0013).

### Changed

- Both approval warnings now name the requirement they are about.
  A draft carrying code (FR-CHK-070) and a realized requirement resting on a draft (FR-CHK-075) were identified by file and line only — enough to open the file, not enough to grep a pipeline log or to cite in a plan that references numbers, and a line number moves with the next edit above it.
  FR-CHK-075 named the draft being rested on but not the requirement resting on it, so the one that had to change was the one the reader could not name.
- The two approval warnings are two requirements.
  FR-CHK-070 keeps the draft carrying code; a realized requirement resting on a draft is now FR-CHK-075. One statement covering both is why the second had no fixture while the first had two — the requirement read as verified because half of it was.
- The graph is grouped by area instead of layered by derivation.
  A column is an area and a row is a requirement's number, so a line crossing columns is a link that leaves its area; this specification's drawing goes from 8825 by 179 — a ribbon in which a node fitted to a screen is thirteen pixels wide — to about 1005 by 956. Sixty-five of its eighty-seven requirements have no derivation parent, so the axis the layers claimed was never there (FR-VIEW-060, ADR-0012, superseding ADR-0010).
- A node in the graph shows its status in colour, with a legend.
  The class had been on every node since the graph was drawn and a neutral stroke in the stylesheet painted over it, so the one view that could have shown the statuses was the one that did not (FR-VIEW-180).
- Dragging a node is now collapsing an area.
  A position means membership of an area and a place in its ordering, so a dragged node is a node lying about where it belongs; clicking a column's name folds it away, which is what pulling a node aside was for (FR-VIEW-110).
- The graph lights a node's links on hover, not on click.
  That leaves the click free to open the requirement the node names (FR-VIEW-110, FR-VIEW-130).

### Fixed

- The filters work again.
  The graph's transform function and the filters' were both called `apply`, and a function declared inside a block is also assigned to the enclosing function's binding of the same name — so every click on a status, type or area chip moved the graph a little and filtered nothing.
  Silently, in every page this framework has rendered.
- A wide layer is no longer folded into rows.
  Wrapping put the eleventh node under the first, nowhere near its parent, discarding the only thing the ordering pass computes; the canvas pans and zooms, so the drawing is free to be wide instead.
- The graph's node order is settled by sweeping in both directions and swapping adjacent pairs, as `dot` does.
  One downward sweep left every lower layer at the mercy of whatever the upper one happened to be.
- The rendered page is a text file again.
  Its comparison script joined values on a unicode escape for NUL, written for JavaScript and eaten by the Python string that carries the script, so every page shipped with real NUL bytes in it — enough for grep, diff and an editor to call it binary.
- Omitting a required key is answered by naming it.
  `verification` left out used to be reported as `method '' is not one of T/D/I/A`, which describes the symptom and hides the cause (FR-CHK-170).
- Clicking a graph node does something again.
  Cancelling `pointerdown` suppressed the compatibility mouse events, and with them every click the graph relied on, so neither the highlight nor the jump to a requirement had been firing (FR-VIEW-110).

### Upgrade notes

- Two skills arrive with this upgrade, `srs-check` and `srs-page`.
  Ask an agent to check a finished change or to show you the specification, and they are what answers.
- Two new rules may report on your specification the first time you upgrade:
  a requirement claiming `verification: T` with an empty `tests` field, and one no link touches.
  Both are warnings, so only a `--strict` gate fails on them.
  Fill the field or the link where the report is right, and where it is not, lower the rule in `specs/srs-config.json` or excuse the one requirement with `exempt: [test-missing]` or `exempt: [unlinked]` in its own block.
- A cancelled requirement is no longer reported as touching no link.
  The `unlinked` rule spared `superseded` only by accident — its `superseded_by` counts as a link, and one is mandatory — and would have fired on every `withdrawn` requirement, turning a `--strict` gate red for having cancelled something nothing pointed at.
  Both are outside the rule now, on purpose (FR-CHK-150).
  Nothing changes for a specification you already have: the only case the rule could newly reach arrives with this release.
- One new rule may report on your specification: a requirement that derives from, depends on or refines a `withdrawn` one (`rests-on-withdrawn`).
  It is a warning, so only a `--strict` gate fails on it, and like every other it can be lowered in `specs/srs-config.json` or excused per requirement with `exempt: [rests-on-withdrawn]`.
- The `withdrawn` status arrives with this upgrade, and upgrading is what has to come first.
  A status the checker does not know is a hard error, not a warning, so a specification that uses `withdrawn` is rejected outright by any older copy of `srs_check.py` — including one still running in a pipeline that was not upgraded with your working copy.
  Nothing you already have changes meaning: `superseded` keeps demanding its `superseded_by`, and every existing requirement is untouched.

## [0.11.1] — 2026-08-09

### Changed

- The CI templates check out the whole history.
  The page compares baselines by reading the commits they name, and both templates asked for the shallow clone their platform gives by default.

### Fixed

- A baseline is no longer reported from a checkout that cannot hold it.
  Given a shallow clone — or a history that was squashed or imported — `srs_view.py` answered every baseline with the one commit it had, so the page showed six baselines agreeing that nothing had ever changed between any two of them; it now names only the states its repository actually holds, and says how many it could not reach (FR-VIEW-090, INV-SPEC-040).
- The page reads the current baseline from the log rather than from the snapshots it managed to load, so it names one even where the history to compare against is absent (FR-VIEW-090).

### Upgrade notes

- Your rendered page shows baselines only where CI checks out the whole history.
  Refresh the shipped CI template with `python3 srs-dd/tools/srs_upgrade.py --force`, or add it by hand: `fetch-depth: 0` under `actions/checkout` on GitHub, `GIT_DEPTH: 0` in the job's `variables:`
  on GitLab.
- If your page has been showing baselines that all report no changes, that is this defect and not your specification.

## [0.11.0] — 2026-08-09

### Added

- `srs-dd/tools/srs_baseline.py` freezes the specification with one command.
  It writes the row into `specs/92-baselines.md` — version, date, and what changed since the previous baseline — and stops there; it ships with the framework, because every project baselines its own specification (FR-SPEC-010).

- The `srs-baseline` skill installs into every project.
  It is the way to ask for a baseline by name: it reads what changed, proposes the version for you to confirm, runs the command, and hands back the commit (FR-SKILL-080).

### Changed

- A baseline is the row in the log, not the tag.
  The commit that adds the row is the baseline, a `spec/vX.Y.Z` tag is an optional bookmark, and where there is none the baseline is found by that commit (INV-SPEC-040).
- No command commits, tags or pushes any more.
  `srs_release.py` and `srs_baseline.py` prepare files and report what to commit, so neither needs a console git set up (CON-SPEC-030).
- `tools/srs_release.py` cuts no baseline any more.
  It dates the changelog section, bumps the checker's version and stops; freezing the specification is its own command with its own number (FR-CI-070).
- `srs_view.py --diff` accepts a baseline version, not only a revision.
  Asked for `0.9.0` it finds that baseline whether or not anybody tagged it (FR-VIEW-050).

### Upgrade notes

- A release and a baseline are independent from now on (INV-SPEC-030): they need not share a number, neither implies the other, and one command each prepares them.
- `srs-dd/tools/srs_baseline.py` and the `srs-baseline` skill arrive with this upgrade.
  Ask an agent for a baseline, or run `python3 srs-dd/tools/srs_baseline.py X.Y.Z` yourself, then commit the row it writes — that commit is the baseline, and a `spec/v*` tag on it is optional from here on.
- Nothing in the framework runs `git commit` or `git tag` for you.
  If you drive git through an application rather than the console, the commands now stop where that application takes over.
- A `spec/v*` tag with no row in `specs/92-baselines.md` is no longer a baseline, and drops off the rendered page.
  The checker has been warning about exactly those tags; where your log fell behind them, `python3 srs-dd/tools/srs_baseline.py X.Y.Z` writes each missing row from the tagged revision, so nothing has to be retagged or deleted.

## [0.10.0]

### Added

- `tools/srs_release.py` cuts a release in one command.
  It dates the changelog section, bumps the checker's version, adds the baseline row, commits those files and creates both tags — refusing before it touches anything if the tree is dirty, the section is missing, a tag exists or the checker does not pass.
  It writes no prose and does not push (FR-CI-070).
- The `srs-release` procedure carries what the command will not decide.
  Which number the release takes is a claim about compatibility and belongs to the maintainer; the changelog section an agent may draft, provided it knows that the first sentence of every entry stands alone, because an upgrade prints that sentence and cuts the rest.
  Framework-only, like `srs-init` (FR-SKILL-070).
- `srs_view.py --baseline X.Y.Z` prints the baseline row, ready to paste.
  It carries the version, the date, the tag and what changed since the previous baseline.
  Four rows of this project's own log were reduced by hand from a matrix and a diff — mechanical work that invites a wrong count nobody would ever notice (FR-VIEW-120).

### Changed

- Closing the loop now includes re-reading the statement.
  The `srs` procedure asked for a requirement before the code and, at the end, only for bookkeeping — status, `code`, `tests` — so nothing ever asked whether the statement still described what had been built.
  A change that starts as a fix needs no new requirement, and that exemption covers whatever else is added along the way: it is how a control reached the rendered page with no statement mentioning it (FR-SKILL-010).
- The Baselines procedure in the standard now writes the row before the tag.
  Tagging first leaves the tag pointing at a state the log does not describe until a later commit fixes it — and that later commit is the one that gets forgotten, three times here.
  Written in this order there is no gap to forget.

### Fixed

- The graph now fills its panel.
  Its canvas used to be sized from the drawing, so a small specification got a postage stamp to drag nodes around in, and a node left it at the first tug; the panel is the canvas now, the drawing is fitted into it, and a reset control brings back whatever was dragged out of sight.
  The gestures convert screen pixels into the drawing's own units, which they never had to while an unstretched canvas made the two the same by accident — and zooming converts a point rather than a distance, so it also accounts for the margin a centred drawing leaves inside its panel.
  FR-VIEW-110 says both now: the graph fills its area, and the view can be returned to where it started.

### Upgrade notes

- An upgrade brings three things into a project.
  `srs-dd/tools/srs_view.py` gains `--baseline X.Y.Z`, which prints the row for your own baseline log.
  The `srs` skill gains a step: closing the loop now means re-reading the statement and asking whether it describes what you built.
  And the release command is framework-only — nothing of it is installed.
- What an upgrade does not bring is the standard itself: `srs-dd/standard.md` is yours once installed, and this release reordered its Baselines procedure to write the log row before the tag.
  Copy that paragraph over if you want the order that keeps a tag from ever pointing at a state the log does not describe; a project that keeps tagging first loses nothing but the guarantee.

## [0.9.0] — 2026-08-08

### Added

- The checker reports a `spec/vX.Y.Z` tag the baseline log has no row for.
  Cutting a baseline is a tag and a row, in that order and so in separate commits — the gap between them is where it gets forgotten, twice in this repository already.
  A warning, which `--strict` turns into a failed build; silent where git or the tags are absent (FR-CHK-130).
- The rendered page says which baseline it shows and what rendered it.
  A page lives at a stable address and outlives a dozen releases; a reader arriving from a bookmark could not tell a fresh one from a six-month-old one (FR-VIEW-090).
- The graph can be explored.
  Pan it, zoom around the pointer, pull a node aside with its edges following, and click one to light what it links to and what links to it while the rest dims.
  Written in the page's own script: the layout is layered, which is the right shape for a derivation DAG and not what a force layout gives, so a graph library would have been paid for in every reader's download and every installed project in exchange for panning (FR-VIEW-110).
- Nodes within a layer are ordered by the barycentre of what they derive from.
  Edges run down the page instead of across it — three crossings became none in this repository's own graph — and the order is still computed the same way on every run, so the page stays byte-identical.
- The page compares any two baselines.
  It carries a snapshot of the specification at each, so a reader picks a pair and sees what was added, removed, or changed — without a clone and without the network.
  Statements travel as fingerprints: a reworded statement shows up as a change, and the page does not grow by the length of the whole specification per baseline (FR-VIEW-100).

### Upgrade notes

- A project that already cut baselines will see a warning for every tag its `92-baselines.md` has no row for.
  That is the point; write the rows or, if the log is not how the project records them, the warning is harmless outside `--strict`.
- The page carries the specification at every baseline: the oldest in full, each later one as its change.
  Sixty requirements and three baselines cost 14 KB, and the cost grows with what changes rather than with the size of the specification.

## [0.8.0] — 2026-08-08

### Added

- `srs-dd/tools/srs_upgrade.py` ships with every project.
  One command picks up a new framework version: it fetches the framework the project was installed from, prints the version transition, the upgrade notes and the file list, asks, and then applies — removing what it fetched either way.
  No clone to keep around, no address to look up.
  `--ref` pins a release, `--from` uses a clone already on disk and never touches the network, `--yes` is required where there is no terminal to confirm at (FR-INIT-120, FR-INIT-130).
- The `srs-upgrade` skill ships with it.
  An agent working inside an installed project can now upgrade without being handed the framework's address — which until now it had to be, because nothing in a project mentioned upgrading at all (FR-SKILL-060).
- A fresh install ends with the first steps, agent procedures first.
  It names every skill it just installed and what each is for, then where the first requirement goes, what validates the specification, what renders it as a page, and how the framework is upgraded later — the two lines it printed before said none of that.
  The skills lead because they are the point: the framework exists so that code written with agents still has requirements behind it (FR-INIT-150).
- An upgrade reports what arrived, not only what to do about it.
  The versions it crosses are summarized one line per changelog entry, marked `+` for added and `~` for changed, above the upgrade notes and with a pointer to the full text.
  Somebody who upgrades across three versions used to learn nothing about a new tool or skill, and so never used it (FR-INIT-160).
- `framework_url` in `specs/srs-config.json` records where to upgrade from.
  It is written at install time from the installing clone's own remote, SSH rewritten to HTTPS.
  A fork or a mirror sends its projects back to itself; a project installed before this field existed falls back to the framework's canonical address (FR-INIT-140).

### Upgrade notes

- Upgrade once the old way — `python3 path/to/srs-dd/tools/srs_init.py path/to/your-project` — and from then on the project upgrades itself with `python3 srs-dd/tools/srs_upgrade.py`.
- That first upgrade does not add `framework_url` to your config: an upgrade never rewrites `specs/srs-config.json`.
  Without it the upgrader uses the framework's canonical address, which is right unless you install from a fork — in that case add the key by hand, pointing at your fork.

## [0.7.2] — 2026-08-08

### Added

- The specification is published: <https://crellia-s-l.github.io/srs-dd/>.
  The page is rendered on the default branch, only after the suites pass — a page is worth serving exactly when what it renders is valid — and its code links point at the commit it was built from rather than at a moving branch.
  FR-CI-040 is `implemented`.

### Changed

- Every GitHub Action moved to its current major: `checkout` v4 → v7, `setup-python` v5 → v7, `upload-artifact` v4 → v7, `configure-pages` v5 → v6, `upload-pages-artifact` v3 → v5, `deploy-pages` v4 → v5.
  GitHub already forces the Node 20 actions onto Node 24 and will stop doing so.
  `ci/github-workflow.yml` — the template installed into target projects — is bumped with them, including its commented Pages block.

### Upgrade notes

- If your project runs the `.github/workflows/srs.yml` this framework installed, its actions are on the retiring Node 20 runtime.
  That file is precious, so an upgrade will not touch it: refresh it with `--force`, or edit it by hand to `actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/deploy-pages@v5`.
  A GitLab project is unaffected.

## [0.7.1] — 2026-08-07

### Changed

- The repository moved to GitHub, and the canonical URLs moved with it:
  the clone command, and the raw entry point an agent is handed, now `raw.githubusercontent.com/CRELLIA-S-L/srs-dd/main/.claude/skills/srs-init/SKILL.md`.
  The `repo_url` in `specs/srs-config.json` moved too, so the code links on the rendered page point at the new host.
- `.github/workflows/srs.yml` is the framework's own pipeline;
  `.gitlab-ci.yml` is removed.
  The GitLab template for target projects (`ci/gitlab-ci.yml`) stays — a project on GitLab is still installed with one.
- `tools/ci_selftest.sh` no longer derives the local gate from a CI configuration.
  It parses the YAML of the pipeline and of the shipped templates, then runs `tests/*.sh` directly — the same scripts CI runs, so the two cannot drift apart, and the skip list it used to need is gone.
  Two consequences worth knowing: a machine without `ruby` now loses the YAML parse alone instead of skipping the whole run with a zero exit, and the parse happens first, because a suite fails routinely on a regenerated matrix that is not staged yet and that must not hide a broken template.
- FR-CI-040 stands at `partial`: the specification is rendered on every run and kept as a build artifact, but nothing serves it until GitHub Pages is enabled for the repository.
  The workflow carries the three steps for it, commented out — enabling them before the setting exists turns the pipeline red.

### Upgrade notes

- Nothing in a target changes: the checker, the viewer, the skills and the templates are byte-identical to 0.7.0 apart from the version string.
  Re-running the installer is optional.
- If you saved the old GitLab raw URL of `srs-init/SKILL.md` — in a runbook, a prompt, or an agent's memory — replace it with `https://raw.githubusercontent.com/CRELLIA-S-L/srs-dd/main/.claude/skills/srs-init/SKILL.md`.
  The old host no longer serves this project.

## [0.7.0] — 2026-08-07

### Added

- The framework now has a specification of its own: 54 requirements in `specs/` describing the checker, the viewer, the installer, the agent procedures and the gates, across six areas — `SPEC`, `CHK`, `VIEW`, `INIT`, `SKILL`, `CI`.
  Mined from the code with the `srs-harvest` procedure and approved in one batch.
  The repository is now an SRS-DD project like any other, which is also the framework's own example.
- `skeleton/` — the payload the installer copies into a target, separated from the framework's own files.
  Requirements about our tooling can no longer travel into somebody's project, which ART-070 of `specs/constitution.md` now states as a standing principle and `tests/installer-smoke.sh` asserts on every run.
- `tests/` — the four suites the pipeline runs (`spec-check`, `installer-smoke`, `adopt-smoke`, `view-smoke`), moved out of the CI configuration so requirements can cite them by path; the pipeline's jobs are one-line calls to them.
- A `pages` job renders this repository's own specification on the default branch.
- A worked example lives in its own repository, `srs-dd-example-urlshortener`: an ordinary product with eleven requirements, one of them superseded and kept for the record.
  The pipeline checks it as a downstream consumer (FR-CI-060, advisory), and its own CI runs against this framework's `main` — so a change that stops accepting a valid specification surfaces there rather than in a stranger's project.
- `docs/` — install, upgrade, agents, and a demonstration of a specification written in another language, moved out of the README.
- `specs/adr/` — five decisions that had been taken but never written down: the English-only framework with per-project lexicons, the committed traceability matrix, the standard-library-only rule, the `skeleton/` split, and the choice of a classic SRS over the agentic spec formats.

### Changed

- The root `AGENTS.md` and `CLAUDE.md` now describe the framework repository itself.
  The target-facing templates live in `skeleton/AGENTS.md` and `skeleton/CLAUDE.md`; the installer copies them from there.
  An agent handed this repository's URL no longer reads a guide meant for somebody else's project.
- `README.md` is a landing page: what the framework is for, what a requirement looks like, and how to install it.
  Reference material moved to `docs/`.
  The canonical clone and raw-skill URLs stay on it, marked with `canonical-url` comments.
- `srs-dd/standard.md` — the standard itself — remains the single canonical copy and still ships from `srs-dd/`; only the starter files moved to `skeleton/`.
- The `srs-init` procedure now diffs a target's agent guides against `skeleton/`, not against this repository's root copies.
- The `srs-audit` procedure lists all four sections `--coverage` prints.

### Fixed

- `srs-dd/tools/srs_check.py` carried two example annotations in its own header comment without `srs-ignore`.
  In a target that put `tools` in `code_roots`, the shipped checker reported an error against itself (`annotation references unknown requirement FR-UI-020`).
  Both example lines are now exempt.
- `srs-dd/standard.md` pointed at "the repository README" for the viewer's modes — a file that does not exist in a target.
  It now points at `srs_view.py --help`.

### Upgrade notes

- Re-run the installer as usual; nothing in a target changes shape.
  The refreshed `srs-dd/tools/srs_check.py` no longer reports an annotation error against its own header comment, so a project that put `tools` in `code_roots` and worked around that can drop the workaround.
- If you script against a framework **clone**, note that the skeleton moved: `skeleton/specs/`, `skeleton/AGENTS.md`, `skeleton/CLAUDE.md`.
  Installed targets are unaffected.
- Two questions are recorded in `specs/91-open-issues.md` rather than silently resolved: the checker's individual rules have no rule-level tests, and an area holds at most 99 requirements because identifiers carry exactly three digits.

## [0.6.0] — 2026-08-06

### Added

- `--dry-run` for `tools/srs_init.py`: writes nothing at all and prints the created / refreshed / skipped list the real run would produce, in every mode.
  A maintainer — or an agent proposing an install — sees the change before it happens.
  In adopt mode the existing specification is not validated under `--dry-run` (that needs the checker running inside the target); the real run validates first and leaves the target byte-identical when validation fails.
- "Handing this to an agent" in `README.md`: the entry point for a coding agent given nothing but the repository URL.
  Points at `.claude/skills/srs-init/SKILL.md` as the procedure, gives the clone-and-run one-liner (`git` and `python3` are the only prerequisites), the release-pinning form, the exit codes, and states which two decisions — requirement areas and the lexicon — the agent must bring back to the maintainer instead of settling itself.

### Changed

- The pre-commit gate no longer assumes it owns `pre-commit`.
  The installer reads `core.hooksPath`, looks for an existing hook and for husky or the pre-commit framework, and when the repository already runs something it says so instead of advising the `core.hooksPath` switch — which would have silently disabled it.
  Your hook calls the gate (`sh .githooks/pre-commit || exit 1`); when `.githooks/pre-commit` is itself yours, the gate is installed beside it as `.githooks/pre-commit.srs-dd`.
  Existing hooks were never overwritten before either; what was missing was the advice not to shadow them.
- The README's first section says what the framework is for: codebases written with AI coding agents, without depending on one.
  The argument itself stays where it was, at the end.
- The `srs-init` skill runs the installer with `--dry-run` first and shows the file list before installing — the same approval shape it already required for the lexicon.

### Fixed

- `tools/srs_init.py` no longer writes `__pycache__` into the framework clone.
  A cached module is validated by modification time and size alone, so a version string that changes without changing the file size could be served stale — the installer then reported, and picked upgrade notes for, a version other than the one it was installing.

### Upgrade notes

- Nothing to do.
  `--dry-run` is a new flag; no existing command changes behavior, and the checker is untouched apart from its version string.
- If you were told to run `git config core.hooksPath .githooks` by an earlier version and your repository had a hook of its own, check `git config --get core.hooksPath` — that setting redirects every hook, so the old one has not been running since.

## [0.5.0] — 2026-08-06

### Added

- `srs-dd/tools/srs_view.py` — a viewer for the specification the checker validates, on the same dependency budget (standard library, Python ≥ 3.9) and sharing its parser.
  Read-only: it never writes into `specs/` and never gates anything.
  - Terminal: one requirement with every link resolved in both directions; `--list` with filters; `--code <path>` — which requirements describe a file, by the `code`/`tests` fields and by the file's own `implements:`/`verifies:` annotations; `--tree`;
    `--coverage`; `--json`.
  - `--html` — one self-contained page (default `.srs-site/index.html`, a directory that ignores itself): search, filters, clickable links, a status dashboard, and a layered graph of the derivation links.
    No CDN, no fonts, no network; opens from `file://`.
  - `--diff <rev>` — the working tree against a baseline revision, per requirement and per field, with a unified diff of the statement.
- `repo_url` in `specs/srs-config.json` (or `--repo-url`): the blob-URL prefix that turns `code` and `tests` paths into links to your forge.
  Viewer-only — the checker ignores keys it does not know.
- CI templates render the page: `spec-site` in `ci/gitlab-ci.yml` (one rename from GitLab Pages) and an artifact upload in `ci/github-workflow.yml` (a commented block switches it to Pages).

### Changed

- `srs-dd/tools/srs_check.py` gained `parse_text()` beside `parse_file()` and now records each requirement's rationale.
  Both are additive: the checks, the warnings and the generated matrix are unchanged byte-for-byte.

### Fixed

- A specification file that is not readable UTF-8 (an editor saving cp1251, say) is now reported as an error naming the file, in the checker, instead of ending the run with a decoding traceback.
  The viewer reports it as a problem and shows the remaining requirements.
- The installer ships only `.md`, `.json` and `.gitkeep` from `specs/` as skeleton content — anything a maintainer generates under `specs/` in their clone no longer travels into fresh targets.

### Upgrade notes

- Re-run the installer: `srs-dd/tools/srs_view.py` arrives beside the refreshed checker.
  The two must stay in step — the viewer uses the checker's parser and says so if it finds an older one.
- The new CI job and the `AGENTS.md` line about the viewer are in precious files: they reach an initialized project only with `--force` (CI) or a manual merge (`AGENTS.md`, or the guided `srs-init` upgrade).
  The skills carry the same advice and refresh on their own.
- `.srs-site/` writes a `.gitignore` that ignores the directory itself, so nothing needs adding to yours.

## [0.4.0] — 2026-08-05

### Added

- Planning in the `srs` skill: a "Planning multi-requirement work" section — dependency-ordered plans whose steps cite requirement IDs and constitution articles, `draft` requirements flagged as approval blockers (ART-020), plans kept in the conversation and never written into `specs/`.
- Test adequacy in the `srs-audit` skill: decompose an EARS statement into trigger, state, and constraint; derive the implied test cases (including property-style ones for quantified constraints); map them against the `tests` field and report gaps.
  `verification: T` only;
  on explicit request the skill may author the missing tests (the one exception to its read-only rule).
- Agent-doc merge in the `srs-init` skill: the guided upgrade now offers an LLM-performed merge of the target's `CLAUDE.md`/`AGENTS.md` with the framework versions — SRS-DD-marked files only, shown before applying, local content preserved.
- "Other coding agents" documentation: `AGENTS.md` is the cross-agent entry point (read natively by Cursor, Codex, Gemini CLI, Copilot);
  skills are plain markdown readable without a skill system; a two-line pointer snippet for tools that want their own rules file.

### Upgrade notes

- Re-run the installer — the enriched `srs` and `srs-audit` skills refresh automatically.
- `CLAUDE.md` and `AGENTS.md` are still not auto-refreshed: run the guided upgrade (`srs-init` skill, from a framework clone) to have the agent merge the doc changes, or merge manually.
  The framework copies gained a skills note (`AGENTS.md`) and updated skill mentions (`CLAUDE.md`).

## [0.3.0] — 2026-08-05

### Added

- Client pre-commit gate: the installer ships `ci/pre-commit` into targets as `.githooks/pre-commit` (all three modes, precious).
  It runs the checker and fails when the committed traceability matrix is stale — the same gate CI enforces, caught before the commit.
  Activation is one command, printed by the installer:
  `git config core.hooksPath .githooks`.

### Upgrade notes

- Re-run the installer to receive `.githooks/pre-commit`, then activate it once: `git config core.hooksPath .githooks`.

## [0.2.0] — 2026-08-05

### Added

- **Adopt mode** in `tools/srs_init.py`: installing into a project that already has an SRS-shaped specification.
  The spec is validated against the proposed configuration before anything changes; on failure the target is left untouched (exit 3).
  Only tooling and missing service files are installed.
  `--mode fresh|adopt` overrides detection.
- Upgrade mode prints the checker version transition (`checker 0.1.0 → 0.2.0`) and the relevant CHANGELOG upgrade notes.
- `srs-harvest` skill — mine a specification from an existing codebase as approved batches of `draft` requirements; shipped to targets.
- Lifecycle rule: a `draft` recorded for already-existing behavior is approved straight into `implemented`/`partial`.

### Changed

- In **upgrade and adopt** modes the checker and the skills refresh without `--force`.
  Fresh mode stays conservative; precious files (CI config, CLAUDE.md/AGENTS.md, .gitattributes) still require `--force` plus the SRS-DD marker.

### Upgrade notes

- Re-running the installer on an initialized target now refreshes `srs-dd/tools/srs_check.py` and the skills automatically — review the `refreshed:` list in its output.
- After upgrading, commit the refreshed tooling together with the regenerated `specs/90-traceability.md`, or the CI freshness gate will fail on the next push.

## [0.1.0] — 2026-08-05

First release of SRS-DD as a reusable framework.

### Added

- Normative specification rules (`srs-dd/standard.md`): ISO/IEC/IEEE 29148 structure, EARS phrasing, MADR decision log; requirement lifecycle with `draft`; annotations (`implements:` / `verifies:`); baselines; project configuration with a language-independent lexicon.
- `srs-dd/tools/srs_check.py` — integrity checker and traceability generator:
  config-driven areas, roots, and lexicon; annotation cross-checking;
  `--strict` and `--no-write` flags.
- `tools/srs_init.py` — installer for target repositories with interactive and non-interactive modes, collision handling, and an upgrade mode for already-initialized targets.
- Agent integration: `AGENTS.md` (canonical), thin `CLAUDE.md`, skills `srs`, `srs-new`, `srs-init`, `srs-audit`.
- CI templates in `ci/` (GitHub Actions, GitLab CI) with a traceability-freshness gate; `.gitattributes` pinning the matrix to LF.
- `specs/constitution.md` v1.1.0 — standing engineering principles.

### Upgrade notes

- After updating `srs-dd/tools/srs_check.py` in a target project, regenerate `specs/90-traceability.md`: the status table gained `draft` and its rows now follow lifecycle order.
