# ADR-0109 — A listing of the records beside the requirements is a noun of its own, and its line is a citation

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-VIEW-510, FR-VIEW-520

## Context and problem statement

The engine could write a question and a decision and read either by its identifier, and neither set had a listing: "what is open" and "what has this project decided" were answered by opening a document or reading file names. Those are the two readings the writes left behind.

## Considered options

1. Two nouns — `srs-dd/spec questions` and `srs-dd/spec decisions`.
2. Narrowings of the listing that answers about requirements, as `--questions` and `--decisions`.
3. Flags on the operations that write them, `ask --list` and `decide --list`.

## Decision outcome

The first. The listing that answers about requirements carries filters that are fields — an area, a code path, a verification method, a status out of the lifecycle — and a question has three of them and a decision none, so a kind added there is a kind every filter has to be read against. The third hides a reading inside a verb that writes, where nobody looks for it.

### How it works

Both are the same projection over an index that already existed, and the line each record gets is what the citation prints: identifier, title, status. That is deliberate — a report naming a record owes a citation, and a line of either answer is one, so nothing has to be re-typed or re-asked. The count comes first, and with it the tally of the statuses the format fixes: a question has three and they are the format's, a decision's status is the project's own word in whatever language, so there is nothing to tally and the count stands alone. The narrowing is an exact word for the same reason — this reading translates nothing.

The questions of the archive are listed beside the open ones, because a settled question keeps its number and is still read by it. Ordering is by number through the key every reading orders identifiers with, never as text: a project past `Q-1000` would otherwise read it after `Q-100`.

### Consequences

The journal now has an index that is not its directory listing, which is what the file name of a decision was carrying until now.
Two more nouns on a command that has thirty-three, each discovered the same way: the command with no operation prints them.
A reading of the grounds register and of the architecture layer is still each layer's own command, as it was before this.
