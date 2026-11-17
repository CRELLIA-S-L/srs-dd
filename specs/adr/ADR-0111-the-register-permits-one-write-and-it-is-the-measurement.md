# ADR-0111 — The register permits one write, and it is the measurement

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-GND-590, CON-GND-030

## Context and problem statement

Every act over the specification's own files is an operation now, and the grounds register was the largest hand-written thing left. `CON-GND-030` forbade the layer's commands to modify a record, with the title "Records are authored, never written", and its reasons were about a tool improving what somebody wrote — a status set without a measurement, a sentence tidied, a row rewritten.

## Considered options

1. Leave the register hand-written, as the constraint stood.
2. Narrow the constraint to what it was written against — modifying a record — and give the register the writes the specification has: a record under the next free number, a field, a measurement.
3. Narrow it to the one append that is data rather than authorship: a measurement, with its verdict, appended to a hypothesis.

## Decision outcome

The third, which is the maintainer's: editing a record stays forbidden, and appending is permitted where it genuinely means something — the moment a hypothesis is won or lost. A measurement is five cells a measurement produced, its verdict is one of two words the format fixes, and that moment is the one the register has to be right about. Writing a new record stays authorship and stays a person's: that is what the constraint's own title says, and the second option would have taken it back.

### How it works

`srs-dd/spec grounds --measured <H-NNN>` takes the cells as flags and the day as today unless the call names one. The row is refused for what the format cannot hold — an empty cell, a date that is no date, a value or a sample that is no number, a verdict that is neither of the two, a cell carrying the character the table is made of — and for a record this register does not hold or that is not a hypothesis. Whether a sample of that size can carry that verdict is the checker's reading and is left to it, because that is a judgement with an interval behind it.

The row goes under the table the record already carries, found the way every reading of this register finds it — by the one column only the evidence table has — and after the last row already there, because a measurement is appended and the one before it is what it is a change from. A hypothesis carrying no table gets one with the heading the format declares. Everything else of the record and every record beside it is written back exactly as it was read, which the span of a record already knew how to do for the operations that take a record away.

### Consequences

The status a hypothesis carries after a measurement is still a person's: `CON-GND-030` keeps it there, and a tool that set it would be answering a question only the measurement answers.
The register's other acts — a hypothesis, a bet, a `U` declaration, a frame's journal row — stay hand-authored, and the procedure that records them still ends at a file.
The shared span of a record gained the one method this needed, so that the next operation changing one part of a record does not copy it.
