# ADR-0132 — What a file points at is read as a host, and what may be pointed at is declared as a prefix

- **Status:** accepted
- **Date:** 2026-12-07
- **Related requirements:** FR-CI-270

## Context and problem statement

`FR-CI-270` asks the local gate to refuse a file this repository keeps that names a web address it has not declared as one of its own, or an absolute path into a home directory. Two mechanisms had to be chosen before anything could be refused: what counts as an address, and how the declaration is compared with one.

Measured on 2026-12-07 over the 406 tracked files: twenty-two distinct strings match, in four groups — this repository's own addresses, the one project the landing page names, the deliberate placeholders, and two names that are not places at all — plus one absolute home path, itself a placeholder. Two of the strings that look like an address name no host: `https://%s/%s`, the form the installer builds a repository address from, and `https://cdn`, a prefix one case searches a published page for to prove the page loads nothing from outside itself.

## Considered options

For what counts as an address: any run beginning `http://` or `https://`; or one whose host is a dotted name ending in letters.

For the comparison: the declaration as prefixes; as the whole of what a line may point at; or as hosts alone, with every path under a permitted host allowed.

## Decision outcome

A dotted host, and prefixes.

Reading any `://` run as an address would have made the two strings above findings that can never be resolved — one is a format, the other is the absence of an address being asserted — and a check whose first two findings are permanent is a check somebody silences. A host with a dot and a letter ending excludes both without naming either.

Prefixes, because what the declaration permits is not a host but a place: `github.com` carries this repository, the one project this repository may name, and everybody else's, so a declaration of hosts would permit the whole forge. The whole-string form was the near miss; it would hold about forty entries instead of ten and grow by one every time a document links a different file of this repository.

The declaration stands at the top of the check rather than in a file beside it, which is not a new decision: `ADR-0032` settled that shape for an exception only one check reads, and the reason it gave — that a separate file splits the exception from the code that reads it and invites entries with no reason attached — is the reason here.

### Consequences

A name that extends a permitted one passes: a sibling repository under the same owner, such as `srs-dd-private`, is read as this repository's address with a tail. The names this check is written against do not extend anything in the declaration, and the check's own header says so rather than leaving it to be found. Closing it would mean matching each entry at a boundary, which the three entries that have no trailing separator would then need spelled twice.

The declaration is ten entries on the day it is written and the check is clean, which is what makes a new hit a finding rather than noise. A project installing the framework receives none of this: the list is this repository's own, and a target held to it would be held to a stranger's.
