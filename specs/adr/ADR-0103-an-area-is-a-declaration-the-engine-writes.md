# ADR-0103 — An area is a named object of settings, declared by a write of the areas reading

- **Status:** accepted
- **Date:** 2026-11-10
- **Related requirements:** IF-SPEC-060, FR-SPEC-150, FR-SPEC-160, FR-SPEC-170, FR-SKILL-1020

## Context and problem statement

An area was a bare string in a list, and what each area is for was written nowhere a tool could reach: the only per-area prose was the heading of the area's first file, which the engine cannot read before that file exists and which stood in three spellings and one stale instance.
An area also could not be created after install, so an agent asked for a requirement in an area the project had not declared had nothing it could do.
Both have to be answered before the writing operation can open an area's first file, which is the next step.

## Considered options

For the declaration: a list of names beside a map of descriptions; a list whose items are a name or an object; a map from the name to the sentence; a map from the name to an object of that area's settings.

For the surface: a write flag on the existing `areas` reading; a new operation named `area`.

## Decision outcome

The map from the name to an object, and the write flag.

A map makes two declarations of one area impossible to write, which a list does not.
The value is an object rather than the sentence itself because an area will carry more than a description — the folder its files are grouped in, whatever the engine comes to need — and each of those is a key of the same object instead of another list to keep in step with the first.
The two-list option loses on exactly that: the names and their descriptions drift apart silently, and nothing reads them together.

The write goes on the `areas` reading, as the register and the architecture layer put their writes on their own nouns.
A separate `area` operation would stand one letter from `areas`, so a typo would print the list of areas instead of refusing.

### How it works

What an area may be named and what it may declare is one call — `Area.refusal`, which returns the complaint rather than raising it.
A reading of the configuration turns what comes back into the error the file is blamed for; the write turns the same sentence into a refusal of the call, where no file is to blame yet.
The alternative was the write holding its own spelling of the grammar, which is the defect two places for one fact always is.

The module that declares an area moved from the part that carries every operation's surface to the part that carries the writes of the specification: it holds write logic now, as `set` and `new` do, and the part that answers for the writes is where that belongs.
That part's own sentence does not cover the four writes it now carries, which is a finding about the cut and not about this change.

### Consequences

The configuration's `areas` key changes shape, which no key of it has done before.
The old form is not read: a list of names is refused, and a project crossing this version converts the key itself, told to by the release's upgrade notes and by the procedure that applies them.
Reading the list would have cost one branch where the declarations are read, and was refused because it leaves two forms in a format that has never had two, for an upgrade a project runs once.
The installer writes the new shape and asks for no description, so a fresh install has areas that declare nothing — the empty case the format allows.
