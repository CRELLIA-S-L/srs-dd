# ADR-0119 — A number a tool printed inside a citation is not a mention

- **Status:** accepted
- **Date:** 2026-11-21
- **Related requirements:** FR-SKILL-290

## Context and problem statement

The citation measurement reports, for every record an answer names, whether its first mention carries the citation the project's tools print.
What counts as a mention is read off the answer, and the scorer already passes over one case: the ends of a span are one name for a set rather than a name of each member.

A citation carries the record's own title and status, and a status may carry another record's number — a superseded decision names its successor.
So an answer that cited `ADR-0027` exactly as the guide asks was scored as having named its successor too, bare, which is the one outcome the measurement exists to count.
The guide's reader did nothing wrong and the instrument reported a failure: the suite that holds this scorer had its fixture moved off a superseded decision to keep the count right, which hid the defect rather than fixing it.

## Considered options

1. **Read every place where a citation stands in the answer exactly as a tool printed it as the tool's own text**, and take the record's first occurrence outside those places as the mention.
2. **Count such a record as named bare**, and let the measurement carry the bias.
3. **Pass over an identifier standing anywhere inside a parenthesis**, which is where a status is printed.

## Decision outcome

Option 1.

**The mechanism, because the code shows what it does and not what a rewrite must keep doing.** The citations are resolved first, for every identifier the answer holds. An answer is then searched for each of those lines verbatim, which gives the places a tool's own text occupies. A record's mention is its first occurrence that falls strictly inside none of those places: strictly, because the identifier that opens a citation is the mention the citation carries. A record occurring nowhere else was never named by whoever wrote the answer and leaves the count altogether, rather than being counted as anything; a record named again on its own is scored where the answer names it, which is the second occurrence.

**Option 2 is what the instrument did**, and the bias is one-sided: it can only invent a failure, never hide one, which is the direction that makes a measurement look worse than the thing it measures and is no safer for being pessimistic.

**Option 3 reads the punctuation instead of the citation.** A status is printed in a parenthesis, but so is a number a writer puts there on purpose, and an answer that says "(see `ADR-0012`)" has named that decision bare. The citation is the thing to recognise, and the tools print it, so recognising it costs nothing.

**What is left as it stands.** A retyped citation is the writer's own typing, so an identifier inside one is a mention: the reading is anchored on what a tool printed, and nothing else is passed over.

## Consequences

A record named only inside another record's citation is not in the denominator, so the share of bare mentions is what whoever wrote the answer did and nothing the printing added.

The suite's fixture is anchored on a superseded decision again, and carries the two cases the mechanism divides: the successor named nowhere else, which leaves the count, and the successor cited on its own after it, which is scored where it stands.
