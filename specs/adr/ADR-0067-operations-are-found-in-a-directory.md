# ADR-0067 — Operations are found in a directory and registered by a decorator

- **Status:** accepted
- **Date:** 2026-10-26
- **Related requirements:** FR-DB-040, FR-DB-050, FR-DB-060, FR-DB-070, FR-DB-080, IF-DB-030

## Context and problem statement

Sixteen or more operations are still to be written, and each one lands in the command as well as in its own module unless the set is discovered rather than listed.
A list kept beside the modules that implement it is the shape `INV-SPEC-110` exists to catch.

## Considered options

1. A central list in the entry point — one more copy to keep, edited by every operation added.
2. Explicit imports in a package's `__init__` — the same list, spelled as imports.
3. Packaging entry points — refused by `NFR-DB-010`: they arrive with an installation step.
4. Every module in one directory, discovered, each class registered by a decorator.

## Decision outcome

Option 4, over the payload's own operations directory and nothing else.
A project's own directory was considered and refused for now: cloning somebody's repository and running the command would execute its code, the gate in CI with it, and `FR-INIT-270` would delete such a directory inside the payload on the next upgrade. The scan takes a list of directories, so the decision can be revisited by adding one.

### How it works

The directory is read, its modules sorted by name and imported, with bytecode writing suppressed (`FR-DB-070`).
The decorator checks that the class carries the type's members, registers it as a virtual subclass so that the published type holds without manual inheritance, and adds it to the registry under its name.

**The virtual subclass went on 2026-10-29** (`ADR-0086`). Half of this clause was deliberate and its reason is written there: a base list a module writes is a spelling that can be forgotten or edited, and membership by inheritance publishes whatever happens to carry the members. The other half was a cost — a virtual subclass is exempt from every check `abc` makes, so the published type validated nothing. The declaration gives the type now instead of registering beside it, and a class that is not an operation is refused as its module is read.
A module that does not import, or imports and contributes no operation of the type, is reported by name with the reason (`FR-DB-050`) and the operations of the other modules still run (`FR-DB-060`); a name two modules claim is refused with both named (`FR-DB-080`).
The registry is filled as a side effect of import, so the order the list is printed in comes from sorting at print time and never from the order the modules were read.

### Consequences

Easier: a new operation is a new file, and the command is not edited.
Harder: the failures discovery introduces have to be designed rather than discovered — a broken module, a duplicate name, an import that writes into somebody's repository — which is what the five requirements above are.
Accepted knowingly: the registry's content depends on what is in the directory, so the test of coverage compares the listing against a recorded set of questions rather than against a list in the source.
