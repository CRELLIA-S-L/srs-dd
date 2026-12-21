#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Every shipped procedure, and each agent guide, fits a budget of words —
# the file itself, and the file together with what it tells the reader to
# open before its first step. A procedure is read by an agent at every
# invocation and paid for in tokens each time; this suite is where growing
# back into an essay, or sending the reader to a standard whole, turns red.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."

# file verifies: NFR-SKILL-020
# The budgets, each beside the reason for its number. Raising one is a
# visible act: change the number here and say why in the commit. Lowering
# one follows a procedure that was shortened, so that the floor stays
# under the cost as it falls.
#
# implements: INV-SKILL-020
# Which way to go when a number is in the way of an instruction: the number
# rises, with the reason written beside it, and the room is never made by
# cutting an instruction the file already carries. The budget is a floor
# under what the procedures cost and not a design target, so a sentence
# spent to make room is a loss nobody asked for — and invisible in a diff
# that also adds a section. Measured once, on 2026-10-09: paying for the
# guide's sixth rule out of `AGENTS.md` itself took out the line telling a
# reader to open CONTRIBUTING.md before reformatting anything, the one
# making the `srs-ignore` exemption unconditional, and the one saying this
# repository lives by the framework it ships. All three went back and the
# number rose instead, which is the reading every raise below records.
#
# Two other ways out, neither always available, and neither a reason to
# cut: a rule belonging in a standard the procedure already tells its
# reader to open is moved there and pointed at (FR-SKILL-020), and a
# procedure that has grown slack is rewritten shorter, which is a pass of
# its own and happens before a release (FR-SKILL-620). So the numbers do
# not only ever rise: they rise while the work is going on and are read
# back down before the words reach somebody else's repository.
# srs-end: INV-SKILL-020
#
#   OWN         words of the file itself, frontmatter and description
#               included — the description sits in the prompt of every
#               session. 2 950 was where the longest procedure stood on
#               2026-09-19 (`srs`, 2 902 words); 1 300 is where the longest
#               stands since the five longest were rewritten on 2026-09-20
#               (`srs-init`, 1 250); the number falls with it. 1 350 since
#               2026-09-29: passages cut from `srs` to stay under 1 300 had
#               taken criteria and reasons with them, and were put back
#               (1 344), which the maintainer chose over cutting others.
#               1 450 since 2026-09-30: `srs-init` gained the wiring of the
#               gate into whatever runs a project's hooks and pipelines
#               (FR-SKILL-410, FR-SKILL-420), a section the report the
#               installer prints cannot replace — the procedure is what
#               says to read that report and finish what it names.
#               1 550 since 2026-10-02: both installing procedures gained
#               the look at where the region of `AGENTS.md` landed
#               (FR-SKILL-460), and `srs-init` with it stands at 1 532. The
#               installer cannot make that judgement: it finds the region by
#               a border, and a border shown as an example reads to it like
#               the real one, so what is left is a reading of the document.
#               1 850 since 2026-10-14: `srs-arch` gained designing the form
#               inside a part (FR-SKILL-670), which is six steps and not a
#               clause — where the obligations come from, the guard against
#               a record per class, what closes the design, which keys the
#               code is compared against, what the move costs and who flips
#               the status — and stands at 1 794 with them. The grain is the
#               one an agent with the code in front of it gets wrong by
#               default, so the procedure is where it is stated; raised
#               rather than paid for out of the cut's own steps, which is
#               INV-SKILL-020.
#               1 900 since 2026-10-27: both flip steps of `srs-arch` gained
#               the fifth status — a part whose files are written while an
#               obligation is open, and a form whose symbols are declared in
#               part, are `partial` rather than `built` (FR-ARCH-315,
#               FR-ARCH-935, ADR-0072) — which is the moment a person
#               decides what to write, and the procedure stands at 1 895
#               with them. Raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020.
#   TRANSITIVE  OWN plus the words of every file the preamble — the text
#               before the first `## ` heading — tells the reader to open:
#               a line beginning `Read` that names a file in backticks, or
#               a line beginning `Read first:`. 6 700 is where `srs-bet`
#               stands with the register's standard, which it tells the
#               reader to open whole and once (1 242 + 5 368 on 2026-09-21,
#               after the standard gained the sentences on the minimum and
#               on a class III verdict): measured on 2026-09-20,
#               one whole read in one turn burned fewer tokens over the run
#               than three section reads in three, because every turn
#               re-reads the context before it. The number is a ceiling on
#               what a procedure sends the reader to, not a verdict on
#               reading it. 7 000 since 2026-09-24, when the register's
#               standard gained the table of its checker's rules
#               (FR-GND-560) and `srs-bet` with it stood at 6 944. 7 050
#               since 2026-09-30, when the standard and the procedure each
#               gained the line saying whose they are (FR-INIT-280) and
#               `srs-bet` with the standard stood at 7 014.
#               7 850 since 2026-10-13, when the architecture layer's
#               standard gained the section on what a part is made of
#               inside — the record of a form, what closes its design and
#               the guard against writing one per class (IF-ARCH-110 and
#               the ten rules with it) — and `srs-arch`, which tells the
#               reader to open that standard whole and once, stood at
#               7 812 with it. Raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020.
#               7 950 the same day, when the same standard gained the key a
#               part names its decisions by (FR-ARCH-870) with the reason
#               that an unresolvable number is worse than none, and
#               `srs-arch` stood at 7 919 with it.
#               8 600 since 2026-10-14, when the same standard gained the
#               facts about symbols — the format a project writes for a
#               language the checker does not read, what it reads natively
#               for one that it does, the four rules comparing a form with
#               what the code declares and the limit of what a crossing can
#               be read from (IF-ARCH-120 and FR-ARCH-930 through
#               FR-ARCH-990). `srs-arch` stood at 8 529 with it. Raised
#               rather than paid for by cutting an instruction out of the
#               one file this procedure tells its reader to open whole,
#               which is INV-SKILL-020.
#               8 900 since 2026-10-14, when OWN rose by three hundred for
#               the same procedure: this ceiling counts those words too, and
#               `srs-arch` with the standard stands at 8 868.
#               9 150 since 2026-10-14, when the same standard gained where
#               a form is looked for and on what terms a name not found is
#               absent (CON-ARCH-030, CON-ARCH-040, FR-ARCH-995), and
#               `srs-arch` the sentence saying a part read in half is
#               compared with nothing until the facts cover that half.
#               7 297 of the 9 139 are the standard's. Raised rather than
#               paid for by cutting an instruction, which is INV-SKILL-020:
#               the rule it states is the one a reader meets as silence, and
#               a silence nobody explained is what the paragraph is for.
#               9 200 since 2026-10-24, when the same standard said that a
#               decision is named by the identifier its own head carries and
#               not by the name of its file (FR-ARCH-870, ADR-0065), which
#               is the sentence that had misled an installed project into
#               writing bare numbers. `srs-arch` stands at 9 174 with it.
#               9 400 since 2026-10-27, when the same standard gained the
#               fifth status a part and a form may carry — `partial`, every
#               file of the part written and an obligation it carries still
#               open (FR-ARCH-315, FR-ARCH-935, ADR-0072) — which is the
#               state the standard had already named in so many words and
#               left without a status to record it in. `srs-arch` stands at
#               9 392 with it, the procedure's own two sentences included. Raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020.
#               2 000 since 2026-10-28, for the same reason the guides' rose:
#               `srs-arch` stood six words under the ceiling, so the next
#               instruction any procedure gains would have displaced one it
#               already carries.
#   GUIDE       OWN for the two agent guides, which carry more than a
#               procedure does: every session reads them, whatever it was
#               asked. 1 500 is where this repository's guide stands on
#               2026-09-23 once it carries every rule the shipped guide
#               states (INV-SKILL-010) — the constitution, the generated
#               files, SRS-DD-ART-030, three procedures — beside its own. 1 600
#               since 2026-09-24, when the shipped guide gained the date
#               command and the two optional layers and this repository's
#               had to carry them too (1 575), ADR-0030's note says why.
#               1 650 since 2026-09-29, for the reason OWN rose: passages
#               cut to fit were put back (1 639). 2 000 since 2026-10-01:
#               the guide carries the framework's guide verbatim as its
#               region (FR-SKILL-440) beside the repository's own rules,
#               so what the shipped guide holds is counted here once more
#               (1 960). 2 060 since 2026-10-06: the shipped guide gained the
#               published set of pages and the flag that tells a page which
#               others are beside it (IF-SPEC-050, INV-SPEC-130), and this
#               repository's guide carries that region too, which left it at
#               2 042 against a ceiling it already stood eight words under.
#               2 100 since 2026-10-09: rule 6 gained four clauses written
#               against a measurement (FR-SKILL-540, FR-SKILL-550,
#               FR-SKILL-570, FR-SKILL-590), and paying for them out of this
#               file's own content had begun to remove instructions — the
#               line telling a reader to read CONTRIBUTING before
#               reformatting, that the srs-ignore exemption is
#               unconditional, that this repository is itself a project of
#               the framework, and the three measurement commands in the
#               form they are run. Those were put back and the ceiling rose
#               instead (2 079).
#               2 220 since 2026-10-13: the framework takes over the three
#               steps the work was actually driven by — preparing a commit,
#               the build loop and the review loop (FR-SKILL-630 and the two
#               that follow it) — and each has to be named in the shipped
#               guide, since a procedure nothing names is a procedure nobody
#               invokes (IF-SKILL-010). One bullet each, about forty words,
#               and both guides carry them (INV-SKILL-010); the number is
#               raised for the whole set rather than three times, and the
#               rule that it rises rather than displacing an instruction is
#               INV-SKILL-020.
#               2 290 since 2026-10-14: the shipped guide's line on the
#               architecture layer gained the grain below a path — a part
#               may say what it is made of inside, designed from the
#               obligations it carries and compared with what the code
#               declares (FR-ARCH-780, FR-ARCH-980) — and both guides carry
#               it (INV-SKILL-010), which left this repository's at 2 259.
#               2 230 the same day: that raise was made with two of the three
#               bullets written and forty words assumed for the third, which
#               came in at forty-nine — the review step has a stop condition
#               to state and the other two do not. Ten words, for the same
#               reason as the raise itself.
#               2 320 since 2026-10-14: the shipped guide gained rule 12 —
#               the procedure the project names for an act is the one used,
#               and where an instruction named a general procedure of the
#               agent's own, the project's procedure for that act is named
#               before the instruction is followed (FR-SKILL-700,
#               FR-SKILL-710) — and both guides carry it (INV-SKILL-010),
#               which leaves this repository's at 2 316. Fifty-five words
#               for a rule the measurement in FR-SKILL-640's rationale
#               costed at 135 invocations of a procedure the framework now
#               ships its own version of; raised rather than paid for by
#               cutting an instruction, which is INV-SKILL-020.
#               2 340 the same day: rule 6 gained the sentence that a report
#               is not sent inside a code fence (FR-SKILL-720), which leaves
#               this repository's at 2 330. Fourteen words, written after the
#               maintainer read two reports of this session as raw markup —
#               a fence renders none of what the rule above it asks for.
#               2 440 since 2026-10-16: rule 12 gained the moment at which
#               the procedure for an act is invoked — the first step of the
#               work, the report that calls work done, the message of a
#               commit (FR-SKILL-750) — and rule 13 was added, that a step
#               the procedure asks for and nobody carried out stops the
#               procedure rather than being named on the way past it
#               (FR-SKILL-790). Both guides carry them (INV-SKILL-010),
#               which leaves this repository's at 2 425. Ninety-five words
#               against a measurement of 2026-10-16: three runs of a fresh
#               instance given a plain order to build reached for the
#               single-pass procedure and none for the build one, and three
#               asked to go over a finished change invoked nothing at all —
#               with rule 12 already in force, which says which procedure
#               and said nothing about when the question arises. Raised
#               rather than paid for by cutting an instruction, which is
#               INV-SKILL-020.
#               2 500 since 2026-10-17, when the region gained the line for
#               the unattended procedure (FR-SKILL-820) and rule 9 gained the
#               name of the authoring one (FR-SKILL-810), which leaves this
#               repository's guide at 2 490. A procedure the guide does not
#               name is a procedure nobody invokes, which is what the whole
#               of 0.26.0 measured; raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020.
#               2 700 since 2026-10-28: the shipped guide names every
#               operation the command performs (FR-SKILL-380), which added
#               the five no bullet had reached — the counts, the gaps, what
#               moved since a revision, the links as an image and the model
#               as JSON — and the first attempt paid for them by compressing
#               five passages of this repository's own half, which is the
#               trade INV-SKILL-020 forbids. The compressions that only
#               shortened a sentence were kept; the clause of the published
#               set that said what `--link` links was put back, and the
#               ceiling rose instead of the next one being cut (2 505).
#               The number is above where the files stand on purpose: the
#               release procedure lowers every budget to its file before a
#               release (FR-SKILL-620), and until then a guide that cannot
#               gain a line is a guide that loses one.
#   2026-11-04: 2 700 -> 2 760. Three readings of the command were written
#               into the guide in one day — the requirements named in one
#               call, the same without their rationale and with what their
#               links name, and the search by word an agent otherwise writes
#               by hand 1 083 times a session (FR-SKILL-980, FR-SKILL-985,
#               FR-VIEW-430, FR-VIEW-440) — and the third of them left the
#               guide 21 words over. INV-SKILL-020 raises the number rather
#               than spending a sentence the guide already carries.
#   2026-11-04: 2 760 -> 2 800, the same day and for the same reason. Two
#               operations that write the specification were built — a field
#               by identifier and a requirement under its next free number
#               (FR-SPEC-080, FR-SPEC-090) — and FR-SKILL-380 obliges the
#               guide to name every operation the command performs, so each
#               one costs the guide a line. The ceiling moves with them;
#               FR-SKILL-620 lowers it to the file before a release.
#   2026-11-08: 2 800 -> 2 850, on the maintainer's word. Every reading of a
#               record now prints it in one form and takes the fields to
#               print (FR-VIEW-450, FR-VIEW-460), and FR-SKILL-988 obliges
#               the guide to name those fields: 22 names and the two signs,
#               which is the one part of a call nothing in an answer teaches.
#               It arrives beside two sentences the same change took out —
#               the file in a citation and the two flags the fields replace —
#               and still leaves the guide 37 words over 2 800. Raised rather
#               than paid for by cutting an instruction, which is
#               INV-SKILL-020.
#   2026-11-09: 2 850 -> 2 900, on the maintainer's word. The two operations
#               that write the specification now refuse what the format
#               cannot hold — a value outside what it defines for a field,
#               and a block lacking a field it requires (FR-SPEC-130,
#               FR-SPEC-140) — and the guide says so where the caller types
#               the value rather than leaving an agent to learn it by being
#               refused. The guide stood at 2 838, twelve words under: the
#               field write's clause took eight of them and the record
#               write's nine did not fit, which is what moved the number.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before
#               a release.
#   2026-11-16: 2 900 -> 3 000, on the maintainer's word, who said the word
#               count of these documents may rise as the engine takes work
#               off the agent. An open question became a record the engine
#               writes, reads and checks (IF-SPEC-070), so the guide names
#               the operation that writes one and says that a question is
#               settled by writing its fields rather than by editing the
#               file — which is the instruction that stops an agent opening
#               `91-open-issues.md` by hand. The clause the field write
#               gained, now that it addresses any record, is part of the
#               same sentence. Raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020; FR-SKILL-620 lowers it
#               to the file before a release.
#   2026-11-16: 3 000 -> 3 100, the same word and the same reason. The
#               operation that moves the settled questions into the archive
#               is the third of the three the record form needed
#               (FR-SPEC-210), and the guide names it beside the other two,
#               because an agent that cannot find it edits the document by
#               hand — which is the whole of what this form was written to
#               stop. The guide stood 18 words over 3 000 with that line in
#               it. Raised rather than paid for by cutting an instruction,
#               which is INV-SKILL-020; FR-SKILL-620 lowers it to the file
#               before a release.
#   2026-11-16: 3 100 -> 3 200, the same word and the same reason, for the
#               last two acts the engine took off the agent in this release:
#               a term of the glossary and one part of what a record says
#               (FR-SPEC-220, FR-SPEC-230). Both are named where a caller
#               would look for them, beside the field write and the record
#               write, because an agent that cannot find the operation edits
#               the file — which is what INV-SPEC-210 exists to stop. The
#               guide stood 47 words over 3 100 with the two lines in it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before
#               a release.
#   2026-11-16: 3 200 -> 3 300, the same word and the same reason, for the
#               two acts that close the set: deleting a record nobody has
#               seen and giving one another number (FR-SPEC-240,
#               FR-SPEC-250). One line names both, because the guard they
#               share is what a reader has to know — a published identifier
#               is immutable, and such a record is cancelled rather than
#               deleted — and an agent that does not find the operation
#               edits the file, which is what INV-SPEC-210 exists to stop.
#               The guide stood 15 words over 3 200 with that line in it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before
#               a release.
#   2026-11-17: 3 300 -> 3 400, the same word and the same reason, for the
#               two acts that finish the set INV-SPEC-210 counted: recording
#               a decision and writing a setting (FR-SPEC-260,
#               FR-SPEC-270). Each is named where a caller would look for
#               it, with the one thing a reader has to know before calling
#               it — that the status of a decision is the project's own word
#               and that the areas keep their own operation — because an
#               agent that does not find the operation edits the file, which
#               is what INV-SPEC-210 exists to stop. The guide stood 65
#               words over 3 300 with the two lines in it. Raised rather
#               than paid for by cutting an instruction, which is
#               INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-17: 3 400 -> 3 500, the same word and a reason from the other
#               side: the two readings that were missing (FR-VIEW-510,
#               FR-VIEW-520). The journal and the open questions had no
#               listing — one record was read by its number and the whole
#               set by opening a document or a directory, which is what the
#               guide sent a reader to do. One line names both, because what
#               a caller has to know is the same for the two: a line each in
#               the citation's form, and `--status` to narrow. The guide
#               stood 32 words over 3 400 with that line in it. Raised
#               rather than paid for by cutting an instruction, which is
#               INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-17: 3 500 -> 3 600, the same word and the same reason, for the two
#               writes the optional layers gained: a record of the
#               architecture layer (FR-ARCH-1005) and the one write the
#               grounds register permits, a measurement appended to a
#               hypothesis (FR-GND-590). Each is named in the paragraph of
#               its own layer, with the one thing a caller has to know — the
#               kind the record is of, and that a row is appended and never
#               edited — because an agent that does not find the operation
#               edits the file. The guide stood 21 words over 3 500 with the
#               two sentences in it. Raised rather than paid for by cutting
#               an instruction, which is INV-SKILL-020; FR-SKILL-620 lowers
#               it to the file before a release.
#   2026-11-17: 3 600 -> 3 700, for the write that takes the last prose of the
#               specification away from a hand: a section of a prose document
#               (FR-SPEC-290), said on the line of the operation it extends
#               rather than on a line of its own, with the document names,
#               the refusals a caller meets and the one thing a caller has to
#               know — the heading is the project's own word. The guide stood
#               5 words over 3 600 with it. Raised rather than paid for by
#               cutting an instruction, which is INV-SKILL-020; FR-SKILL-620
#               lowers it to the file before a release.
OWN=2000
#   2026-11-17: the transitive budget 9 400 -> 9 500, for the architecture
#               procedure alone: the layer's three kinds of record are
#               written by an operation now (FR-ARCH-1005), and the two
#               steps that said where a record goes say which call writes it
#               instead. The pair stood 12 words over 9 400, and the words
#               are an instruction rather than prose about one — raised
#               rather than paid for by cutting it, which is INV-SKILL-020;
#               FR-SKILL-620 lowers it to the file before a release.
#   2026-11-23: the transitive budget 9 500 -> 9 600, for the architecture
#               procedure again: a field of a record of that layer and a
#               part of its prose are written by operations now
#               (FR-ARCH-1025, FR-ARCH-1015), and the standard the procedure
#               opens first said how a record is written by hand and named
#               no operation at all. It now names the three — the write of a
#               record, of a field and of a part — and the two words a part
#               of the prose is addressed by, which is what FR-ARCH-1015
#               leans on the layer to declare. Three instructions of the
#               procedure itself gained the call that carries them out: a
#               requirement dropped from a part, a path that moved, and the
#               number of a dissolved part. The pair stands at 9 571. Raised
#               rather than paid for by cutting an instruction, which is
#               INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-24: the transitive budget 9 600 -> 9 650, for the architecture
#               procedure again: a record of that layer no commit of the
#               project carries is deleted whole by an operation now
#               (FR-ARCH-1035), and the standard the procedure opens first
#               named the three operations that write a record and nothing
#               that takes one away. It now names the fourth, with the guard
#               that makes it safe — only a record the history does not hold
#               — and says that one the history holds is cancelled as
#               *Identifier* asks, which is the sentence a reader of that
#               section would otherwise read as a flat prohibition. The pair
#               stands at 9 618. Raised rather than paid for by cutting an
#               instruction, which is INV-SKILL-020; FR-SKILL-620 lowers it
#               to the file before a release.
TRANSITIVE=9650
#   2026-11-18: 3 700 -> 3 800, for the two writes that took the last two
#               files of the specification a hand still opened: an article
#               of the constitution with its amendment (FR-SPEC-300) and a
#               recorded measurement (FR-SPEC-310). Each is a line of its
#               own because neither extends an operation already named, and
#               each says the one thing a caller has to know — what the
#               operation reads off the project's own file instead of
#               carrying. The guide stood 84 words over 3 700 with both.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before
#               a release.
#   2026-11-21: the guide 3 800 -> 3 960, for the third kind of record the
#               engine writes: a decision's fields and the sections of its
#               prose are written by operations now, so the two bullets that
#               name those operations say which kinds they reach, where a
#               decision's field goes — the labelled line, the front matter
#               or a line the operation adds — and by what a section of one
#               is named, the record's own heading, since the format
#               declares no parts of a decision. A third clause went in with
#               the review: the two operations that move a record between
#               files refuse a decision, which is what an agent reaching for
#               one has to be told before it tries. The guide stands at 3 941
#               with all of it. The first two clauses were written tight
#               enough to fit 3 820, and the maintainer had them written out
#               instead: the number is a floor under what the guides cost,
#               and FR-SKILL-620 reads it back down before a release, which
#               is the pass where a sentence is weighed against its words.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020.
#   2026-11-23: the guide 3 960 -> 4 000, for the records of the architecture
#               layer: a field of one and a part of its prose are written by
#               operations now (FR-ARCH-1025, FR-ARCH-1015), and the bullet
#               that names the layer's own write says which two verbs reach
#               its records, that they are the ones that write a
#               requirement's, and that a field or a part the layer declares
#               for no kind is refused. One sentence there rather than a
#               clause in each of the two bullets that name those verbs: the
#               bullet of a layer is the line the installer leaves out of a
#               project that keeps no layer, and a clause inside a bullet
#               every project gets would have told one about a store it does
#               not have. The guide stands at 3 988 with it. Raised rather
#               than paid for by cutting an instruction, which is
#               INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-24: the guide 4 000 -> 4 040, for the deletion of a record of the
#               architecture layer: one no commit of the project carries is
#               taken out whole by an operation now (FR-ARCH-1035), and the
#               bullet that names the layer's own writes says so, with what a
#               deletion is for — a record written by mistake before anybody
#               saw it — and what happens to one the history holds, which is
#               cancelled by its status with the number left dead. On the
#               marked line again, and not in the bullet about deleting a
#               record that every project gets: that bullet is already true
#               of a record of the layer without naming one, and a clause
#               there would have told a project with no layer about a store
#               it does not have. The guide stands at 4 032 with it. Raised
#               rather than paid for by cutting an instruction, which is
#               INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-27: the guide 4 040 -> 4 120, for running a project's checks: the
#               operation that runs every check the verification document
#               names is a bullet of its own (FR-CI-240), standing beside the
#               gate, and says the three things a reader needs before using
#               it — that how many run at once is a setting the project
#               declares, that nothing runs concurrently where it declares
#               none, and that a check that failed does not stop the rest.
#               Its own bullet rather than a clause on the gate's: the gate
#               is one verdict on a commit, this is a run of the checks, and
#               a reader looking for how to run them would not look under a
#               word about committing. The same bullet names the directory
#               each check is handed and the name it reads it by
#               (`IF-CI-030`): it is the one thing a check written in
#               somebody else's project has to know, and a guide that left
#               it out would have that check find its own place to work,
#               which is the collision the operation exists to prevent. The
#               guide stands at 4 119 with it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-27: the guide 4 120 -> 4 180, for the width that is read off the
#               machine and what that obliges of a check: `checks_at_once`
#               takes `auto` beside a count, it is what a project declaring
#               nothing is read as declaring, and `1` is how a project asks
#               for one at a time. All three are named in the bullet about
#               running the checks rather than left to the configuration
#               table, because an agent that does not know the word exists
#               writes a number true of the machine it is standing on and
#               wrong on every other one, and one that does not know the
#               default reads concurrency as something it has to ask for.
#               The same bullet now says that a check writes under the
#               directory it is handed and nowhere else, and sends a reader
#               to the section of the standard holding the three rules: the
#               guide is where an agent learns the mechanism, and a
#               mechanism without the obligation beside it is read as a
#               convenience. The guide stands at 4 163 with it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-11-29: the guide 4 180 -> 4 220, for the model of the operations an
#               agent is handed before it meets any bullet: a write that
#               answered has written, the identifier it answered with is the
#               record's address from then on, and where a record is kept is
#               the store's own business. A positive model rather than a rule
#               against looking for the file a record stands in: a
#               prohibition has to describe the act it forbids, and a reader
#               who did not have the idea of that search has it afterwards.
#               The guide stands at 4 203 with it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-12-02: the guide 4 220 -> 4 260, for where the build ends
#               (FR-SKILL-755): the region's line about the build procedure
#               ended at the closed loop, while the line beside it presented
#               the review as an act of its own, and the region is read
#               before any procedure is opened — so the correction inside
#               the procedure (FR-SKILL-365) arrived against a reading
#               already taken. The clause names the two procedures the work
#               is handed to and what the build does not end at. The guide
#               stands at 4 221 with it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-12-03: the guide 4 260 -> 4 310, for what the table of recorded
#               measurements is not for (FR-SPEC-320, FR-SPEC-330,
#               FR-CHK-370): the write now refuses a requirement a suite
#               asserts, a verb takes such rows back out, and the checker
#               reports one already standing. An agent that reads only the
#               region learns the operation from it or does not learn it at
#               all, and the refusal it would otherwise meet says nothing
#               about where the rows that exist go. The guide stands at
#               4 270 with it.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#   2026-12-04: the guide 4 310 -> 4 650, for every flag the operations
#               accept (FR-SKILL-385): twenty-four of the fifty-four were
#               named nowhere, among them the four readings of one record
#               `show` takes, the `--strict` that closes a loop, and the
#               `--json` every operation answers through. Each goes on the
#               bullet of the operation that accepts it rather than into a
#               list of its own: a reader looking for what a reading can be
#               asked for looks at that reading, and the flags that left
#               this guide left it one at a time from such bullets. The
#               guide stands at 4 598 with them.
#               Raised rather than paid for by cutting an instruction, which
#               is INV-SKILL-020; FR-SKILL-620 lowers it to the file before a
#               release.
#               4650 to 4750 on 2026-12-05 for one clause of rule 6 and one
#               of rule 11: what a report asks for and names no owner of
#               (FR-SKILL-545), and that sensitive data stays out whatever
#               the repository's visibility (FR-SKILL-390).
#               4750 to 4800 on 2026-12-21 for one sentence of rule 6 and two
#               of rule 9: every reply is as short and as plain as saying all
#               of it allows (FR-SKILL-1080), and what the work will need
#               later goes into the project and never into a memory of the
#               agent's own, with the places named (FR-SKILL-1090). The
#               guide stands at 4 756 with them. Raised rather than paid for
#               by cutting an instruction, which is INV-SKILL-020.
GUIDE=4800

# What is measured: every shipped procedure, and the two agent guides —
# this repository's and the one the installer ships — which are loaded by
# every session whether or not a procedure is invoked.
python3 - "$OWN" "$TRANSITIVE" "$GUIDE" <<'PY'
import glob, os, re, sys

own_budget, transitive_budget, guide_budget = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
GUIDES = ("AGENTS.md", "skeleton/AGENTS.md")
RE_PATH = re.compile(r"`([^`\s]+\.(?:md|json))`")


def words(path):
    with open(path, encoding="utf-8") as handle:
        return len(handle.read().split())


def preamble(text):
    body = text.split("\n---\n", 2)[-1] if text.startswith("---") else text
    return body.split("\n## ", 1)[0]


def told_to_open(text):
    """The files the preamble tells the reader to open, in order, once
    each: named on a line that begins `Read` (bold or not) — `Read
    `srs-dd/standard.md` first…` — or on a `Read first:` line. A mention on
    any other line is a mention, not an instruction, and is not counted;
    a `Read it` line that names no file counts nothing, which is why a
    procedure says `Read first:` with the path on that line."""
    opens = []
    for line in preamble(text).splitlines():
        if re.match(r"\**Read\b", line.strip()):
            for candidate in RE_PATH.findall(line):
                if candidate not in opens:
                    opens.append(candidate)
    return opens


def measure(root):
    """[(name, own, transitive, opens, missing)] for every procedure and
    guide under root; missing is what a Read line names that is not there."""
    paths = sorted(glob.glob(os.path.join(root, ".claude/skills/*/SKILL.md")))
    for guide in ("AGENTS.md", "skeleton/AGENTS.md"):
        if os.path.isfile(os.path.join(root, guide)):
            paths.append(os.path.join(root, guide))
    rows = []
    for path in paths:
        rel = os.path.relpath(path, root)
        name = rel.split("/")[2] if rel.startswith(".claude/") else rel
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        opens = told_to_open(text)
        missing = [p for p in opens if not os.path.isfile(os.path.join(root, p))]
        transitive = len(text.split()) + sum(
            words(os.path.join(root, p)) for p in opens if p not in missing)
        rows.append((name, len(text.split()), transitive, opens, missing))
    return rows


def judge(rows):
    over = []
    for name, own, transitive, opens, missing in rows:
        for path in missing:
            over.append("%s: tells the reader to open %s, which does not exist" % (name, path))
        budget = guide_budget if name in GUIDES else own_budget
        if own > budget:
            over.append("%s: %d words of its own, budget %d" % (name, own, budget))
        if transitive > transitive_budget:
            over.append("%s: %d words with %s, budget %d"
                        % (name, transitive, ", ".join(opens) or "nothing opened",
                           transitive_budget))
    return over


# --- Negation first, on a lab: the suite must be able to go red, on each
# --- of the three counts, or a green over the repository proves nothing.
import tempfile
lab = tempfile.mkdtemp()
os.makedirs(os.path.join(lab, ".claude/skills/fat"))
os.makedirs(os.path.join(lab, ".claude/skills/lean"))
os.makedirs(os.path.join(lab, ".claude/skills/lost"))
os.makedirs(os.path.join(lab, "srs-dd"))
with open(os.path.join(lab, "srs-dd/standard.md"), "w") as handle:
    handle.write("word " * (transitive_budget - 10) + "\n")
with open(os.path.join(lab, ".claude/skills/fat/SKILL.md"), "w") as handle:
    handle.write("---\ndescription: x\n---\n\n# Fat\n\n" + "word " * (own_budget + 1) + "\n")
with open(os.path.join(lab, ".claude/skills/lean/SKILL.md"), "w") as handle:
    handle.write("---\ndescription: x\n---\n\n# Lean\n\nRead `srs-dd/standard.md` first.\n"
                 "See also `srs-dd/standard.md` and `specs/other.md`, mentioned only.\n\n## Step\n\n"
                 + "word " * 20 + "\n")
with open(os.path.join(lab, ".claude/skills/lost/SKILL.md"), "w") as handle:
    handle.write("---\ndescription: x\n---\n\n# Lost\n\nRead `specs/gone.md` first.\n\n## Step\n\nword\n")
os.makedirs(os.path.join(lab, "skeleton"))
with open(os.path.join(lab, "AGENTS.md"), "w") as handle:           # past a procedure's budget, within a guide's
    handle.write("word " * (own_budget + 10) + "\n")
with open(os.path.join(lab, "skeleton/AGENTS.md"), "w") as handle:  # past a guide's
    handle.write("word " * (guide_budget + 1) + "\n")
lab_rows = {name: (own, tr, opens, missing) for name, own, tr, opens, missing in measure(lab)}
assert lab_rows["fat"][0] == own_budget + 1 + 6, lab_rows["fat"]      # the frontmatter and the heading count too
assert lab_rows["lean"][2] == ["srs-dd/standard.md"], lab_rows["lean"]  # once, and not the mention
assert lab_rows["lean"][1] == lab_rows["lean"][0] + transitive_budget - 10, lab_rows["lean"]
assert lab_rows["lost"][3] == ["specs/gone.md"], lab_rows["lost"]
lab_over = judge(measure(lab))
assert any(l.startswith("fat: ") and "of its own" in l for l in lab_over), lab_over
assert any(l.startswith("lean: ") and "with srs-dd/standard.md" in l for l in lab_over), lab_over
assert any(l.startswith("lost: ") and "does not exist" in l for l in lab_over), lab_over
assert not any(l.startswith("lean: ") and "of its own" in l for l in lab_over), lab_over
assert any(l.startswith("skeleton/AGENTS.md: ") and "of its own" in l for l in lab_over), lab_over
assert not any(l.startswith("AGENTS.md: ") for l in lab_over), lab_over
import shutil
shutil.rmtree(lab)
print("skill-budget: a lab procedure over either budget, a guide over its own, or opening a file that is not there, is red")

# --- Then the repository.
rows = measure(".")
if not [r for r in rows if r[0] not in GUIDES]:
    print("skill-budget: no procedure under .claude/skills — nothing measured")
    sys.exit(1)
print("%-20s %6s %10s  %s" % ("file", "own", "transitive", "told to open first"))
for name, own, transitive, opens, missing in rows:
    print("%-20s %6d %10d  %s" % (name, own, transitive, ", ".join(opens) or "-"))
over = judge(rows)
if over:
    print("skill-budget: over budget:")
    for line in over:
        print("  " + line)
    sys.exit(1)
print("skill-budget: %d files within %d own (%d for a guide) / %d transitive words"
      % (len(rows), own_budget, guide_budget, transitive_budget))
PY
