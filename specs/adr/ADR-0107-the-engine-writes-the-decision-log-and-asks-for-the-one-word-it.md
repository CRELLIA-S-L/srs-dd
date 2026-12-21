# ADR-0107 — The engine writes the decision log and asks for the one word it cannot compute

- **Status:** accepted
- **Date:** 2026-11-17
- **Related requirements:** FR-SPEC-260

## Context and problem statement

`FR-SPEC-260` puts the last record an agent still wrote by opening a file under the engine.
A decision differs from every record the engine already writes in three ways: it is a file of its own rather than an entry in a document, its number is sequential and four digits wide rather than stepped, and the only part of it the format fixes is its head — what stands under that is bounded by `INV-SPEC-160` and `FR-SPEC-030`, which no tool can judge.

## Considered options

1. The head from the call, the body from the standard input, both written as given.
2. The head computed wherever anything can compute it, and the one part that cannot — the status — asked for.
3. The whole record from the standard input, the operation choosing only the number and the file name.

## Decision outcome

The second. The third leaves the head to be typed, which is the half the readings depend on and the half a hand gets wrong — the defect behind `IF-SPEC-030` was a head nothing could read. The first invites a default for the status, and a default is where this would have gone wrong: 103 of this project's 104 decisions read `accepted`, so defaulting to that word is almost always right here and wrong in every project that writes its records in another language, which the standard provides for by citing a status as written. So the status is required and free text, and nothing refuses a word for not being one of four.

### How it works

The number is the highest the log carries plus one, read through the same reading the citation uses, so a file whose heading is not a decision — an index, a template, a draft nobody finished — holds no number. The log is the authority rather than the history: a decision is a file of its own, so a number that was ever written is in the log unless somebody deleted the file by hand, and that is the one case this does not cover. Above `ADR-9999` the operation refuses, because the format gives the number four digits.

The head is the heading, the status as given, the day of the write, and a related-requirements line only where the call named requirements — a record naming none is an ordinary decision, and an empty line would make `FR-CHK-310` read one. The file name is the identifier and the title, lowercased, apostrophes dropped, every other run of non-word characters a hyphen, cut at a hyphen below 70 characters. Word characters rather than letters of one alphabet: a project writing in its own language gets its own words in the name. The number is still the record's name, and the standard says renaming the file changes nothing.

Where a file already stands at that path the operation refuses rather than writing over it, and where the log directory is absent it opens it — the engine already opens the first file of a type a project keeps none of (`FR-SPEC-180`), and a directory has no words of the project's in it to invent, which is why the document a question goes in is refused when it is missing and this is not.

### Consequences

A decision now costs one call and cannot be written with a head the readings reject, which is what `spec cite` and the `decisions` field of a requirement rest on.
Three things stay a person's: what the record says, the word its project gives a status, and the status of a record already written — changing `accepted` to `superseded by ADR-NNNN` is a field write nothing offers yet, and one record in this project's hundred has ever needed it.
The reading of a title and a body off the standard input moved into the operations' shared package, since copying it into a second operation is how two copies come to disagree about what a blank first line means.
