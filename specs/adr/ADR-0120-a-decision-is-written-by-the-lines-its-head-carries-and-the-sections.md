# ADR-0120 — A decision is written by the lines its head carries and the sections it words itself

- **Status:** accepted
- **Date:** 2026-11-21
- **Related requirements:** FR-SPEC-080, FR-SPEC-230

## Context and problem statement

The engine took the specification's records away from the agent's hand one write at a time, and the record that holds a decision was the last one still edited by opening its file.
Two things stood in the way, and neither is true of a requirement or an open question.
Its fields are not in a metadata block: the status stands in a labelled line of markdown under the heading, or in a front matter before it, whichever the file carries.
Its prose is not cut into parts the format names: the sections are the project's own words, in the project's own language, and nothing here declares them.

Everything else was already in place — the address is the identifier, the refusal is read off the format, and the answer names the record.

## Considered options

1. **Declare the fields the head carries beside the ones a block may carry, and cut the prose by the record's own headings.**
2. **Move a decision's head into a metadata block**, as every other record of the specification carries one.
3. **Declare the sections of a decision in the format**, so that its prose is addressed by part like a requirement's.

## Decision outcome

Option 1.

**The kinds share the address and not the place.** A record is reached by its identifier, and where a field of it lives is the format's to declare: a block, the heading that names it, or a line of the head. The declaration of a kind gained one entry for the fields it keeps on a line, and the write reads that entry rather than the kind's name — so the operation that writes a status does not know what a decision is.

**The fields are the two a reading of a head returns**, which is what the format reads and what the project's own tools print. A date is not among them: nothing reads it, and declaring a field nothing reads would promise a write whose value no reading could ever show.

**A labelled line wins over a front matter**, because that is what the format reads where a file carries both: a write that preferred the other would set a value the reading then ignores. A head carrying neither is given the line, under the heading where the format shows it, rather than a front matter nobody opened the file with.

**The sections are read off the record.** A heading the record does not carry is answered with the ones it does, so a caller that guessed is told the spelling rather than sent to open the file. The machinery is the one that writes a section of a prose document, which had the same problem already solved; what divides the two is how the file is reached, and the file reached by an identifier is a record.

**Option 2 is a migration of every decision the project holds**, and it buys nothing: it would rewrite a hundred and eighteen files here alone, break the one head shape that every other reading of this format already understands, and make the published history of a decision disagree with its file.

**Option 3 puts this framework's English into somebody else's record.** The sections of a decision are the project's: one writes *Consequences* where another writes what that word is in its own language, and a list of them here would refuse the second project's records or quietly rename them. The format already takes this position for the prose documents of the specification, and a decision is the same case.

## Consequences

An agent reaches a decision's status, the requirements it names, its title and any section of its prose by the identifier alone, and the one record left outside the engine is a record of the architecture layer.

The declaration of what a kind of record is made of now says, for each field, whether the format keeps it on a line rather than inside a block; a kind that keeps none says so with an empty list, which is what the two older kinds say.

**A line is not a block, and two of its limits follow from that.** A value the format cannot keep on a line is refused before the file is opened: one carrying a line break, which would end the record where the value ends, and one carrying nothing at all, because a label with nothing after it is read by no reading — a block writes `[]` and says something by it, where a record that names none carries no such line. And a line the head does not carry yet joins the lines it does, rather than standing between them and the heading: a blank line ends a list of markdown, so a head opened a second time above itself would be read as two.

**The two operations that move a record between files refuse a decision.** An identifier now resolves to one, and both of them were written for a record standing in a file among others: deleting one would take a heading and a head out of a file whose sections would be left behind under no record, and giving one another number would look for the file a type and an area belong in, which a decision's number does not carry. Both say so. Deleting the file, and renumbering the log, are acts nobody has asked for, and neither statement describes them.

**A refusal lists the headings the operation would write, not every heading there is.** A decision's own heading holds every section under it, so the listing that answers a wrong heading was naming, first of all, the one name the next call refuses — and the same held for a prose document, whose first heading holds its sections and whose glossary section holds a table an operation of its own writes. The listing now asks of every heading the question the named one is asked and keeps those that pass; a document where none does says why each of its own was left out, which is what a caller needs there instead. The alternative was to list every heading and mark the ones that cannot be written, which puts the format's reasons into a refusal that exists to give a spelling.
