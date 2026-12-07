# ADR-0130 — How a row of a table is divided is one component, in the reading the shape already lives in

- **Status:** accepted
- **Date:** 2026-12-07
- **Related requirements:** FR-SPEC-220, FR-SPEC-190, FR-SPEC-195, FR-SPEC-310

## Context and problem statement

The format has three tables a caller writes into: the terms of a glossary, the files of checks a verification document names, and the recorded measurements. Each was read by a class of its own that counted a row by splitting the line on the character the table is made of and comparing the number of pieces with a constant — `SEGMENTS`, `CELLS`, `ROW_SEGMENTS`. Two of the three split on the raw character, and a cell carrying it writes it escaped.

Q-240 is what that cost. After `srs-dd/spec define` wrote a meaning carrying the character, the escaped row divided into one piece too many, stopped being read as a row, and the table ended above it: a later call was refused with `00-glossary.md holds no table of terms` where that row stood alone, and where it did not, a term written landed above it rather than where the table ends. The same defect in the operation that writes a measurement was fixed where it was found, and the glossary, written the same way, was not. That is the shape of the problem rather than one of its instances.

## Considered options

1. Fix the glossary's operation the way the measurements writer was fixed, and leave each table its own reading.
2. Make how a row is counted one component in the operations' shared base, `srs_cli/ops/base`, which is where the question was first put.
3. Make it one component in the reading the measurements' shape already lives in, `srs_cli/read/check.py`, which the architecture layer declares as the form `S-310` inside the specification checker.

## Decision outcome

Option 3. Option 1 is cheaper by a line and leaves three spellings of one fact, which is the mechanism that produced the defect rather than a consequence of it: the next table, or the next fix, drifts the same way. Option 2 cannot be built — the rule that reads the recorded measurements is the checker's, and a reading may not import an operation, which `S-310` already says in as many words; the shared base imports that reading, not the other way round.

So the division of a row, the cell that shows the shape of one, and the escaping a write owes a cell live in `read/check.py`, and each table says only how many cells it holds: `COLUMNS` is 3 there, 2 in the glossary's operation and 2 in the reading of the files of checks. What each table is found by stays its own — the glossary and the suites table are found by a separator of two columns, the measurements by one of three, and the files of checks by the test root a path begins with.

### Consequences

Three constants of pieces-after-splitting are gone, and with them the arithmetic that let the three readings disagree; a row is a list of cells, and a table's width is a number it states. `FR-SPEC-190`, `FR-SPEC-195` and `FR-SPEC-220` name the reading in their `code` fields, so the two-way check holds over it, and the form inside the checker's part is entered by five callers rather than three.

What is accepted knowingly: a change to how a row is divided now reaches the glossary, the files of checks and the measurements at once, which is the point and also the blast radius; the three suites that cover them are what stands in front of it.
