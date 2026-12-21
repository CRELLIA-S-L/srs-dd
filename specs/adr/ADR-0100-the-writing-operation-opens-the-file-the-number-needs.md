# ADR-0100 — The operation that writes a requirement opens the file its number needs

- **Status:** accepted
- **Date:** 2026-11-08
- **Related requirements:** FR-SPEC-110, FR-SPEC-120, FR-SPEC-090

## Context and problem statement

`ADR-0028` settled how an area grows — the number widens, the file splits by the thousand, nothing is renamed — and gave the split to a person: "the author of the requirement that crosses a thousand … moves the file and opens the next before writing".
What that costs is paid every time, by everyone. The authoring procedure carries 196 words about it, read by every agent that writes a requirement whatever the number; the listing prints the file of each requirement so that the author can find out where the area lives; and the operation that writes a record refuses the case outright, which is the only refusal it has that a caller cannot act on.
It is also no longer hypothetical. One area's requirements of a type stand at 995 with no free number left below the thousand: the next requirement written there is refused today.

## Considered options

1. A person moves the file, which is what `ADR-0028` says.
2. The operation that writes the requirement does it.
3. An operation of its own that splits an area.
4. Refuse, and let the project open the file by hand.

## Decision outcome

The second. Both halves are computed from what the operation already has: the file's name from the number's range, its heading from the area, and the move from the shape the area is in.

The first was written when nothing else could do it; the price is a paragraph in a procedure and a path in every listing, and the act it buys is mechanical.
The third is a second operation and a second thing to know for an event that happens once per thousand requirements per area — and it would be called by the same procedure, at the same moment, with the same arguments.
The fourth is the state today, and it has reached the one area that would need it.

What `ADR-0028` decided stands untouched: the growth rule itself, the file named by its range, the first thousand left exactly as it is. Only who performs it changes.

### Consequences

The engine creates a file under `specs/` for the first time; it already rewrites the generated matrix and writes records into files that are there.

No history is written: the move is a file moved on disk, and `CON-SPEC-030` holds — git sees the move when somebody commits it.

The authoring procedure loses the paragraph, and the one documented reason an agent needs the file a requirement is written in goes with it.
