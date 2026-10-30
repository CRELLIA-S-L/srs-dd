# ADR-0086 — The declaration gives an operation the published type, and the type refuses a class that is not one

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** IF-DB-030, FR-DB-100, FR-DB-040, FR-DB-050

## Context and problem statement

`ADR-0067` chose how operations are found, weighing four ways of discovering them, and settled a second question in a subordinate clause of its own *How it works*: the declaration "registers it as a virtual subclass so that the published type holds without manual inheritance".

Half of that clause was deliberate and its reason was not written down: the maintainer gave it on 2026-10-29 — a base list a module writes is an unstable spelling, because it is there to be forgotten, reordered or edited, and because membership then becomes structural, so anything in a module that happens to inherit the type and happens to carry the members is published with nobody having declared it.
Measured the same day on a copy of the tree: a class meant as a family's base that lost its exemption and carried a name and a call was listed and answered, and nothing said so.

The other half was a cost nobody weighed. A virtual subclass is exempt from every check `abc` makes — the abstract member is enforced at construction and at no other moment, and a class registered beside the type is never constructed through it, so a virtually registered class with no `run` at all instantiated without complaint.
The three members were checked by a loop inside the declaration, the abstract type validated nothing, and `IF-DB-030`'s rationale said for three releases that the abstract type was what refused a module.

The instance was the other end of the same shape. No operation has ever had an `__init__` or touched `self`: the state of a run lives in the objects an operation makes for it — the baseline's log, the dating's cursor, the gate's two lists, the upgrade's clone. Nineteen objects were built at discovery so that `isinstance` could be true.

## Considered options

1. Leave it: the declaration keeps checking, and the published type stays a claim about a shape nothing enforces.
2. A base list the module writes, with the validation in `__init_subclass__` and no instance — real inheritance, and membership structural.
3. The declaration gives the class the type, and the type carries the validation: no base list in any module, and no instance.

## Decision outcome

The third.

The first keeps the words and drops the mechanism. The second was built and then taken back the same day: it put the validation where it belongs and reopened the spelling this decision exists to close — the second half of the maintainer's reason, which the first option never had to answer, applies to it in full.

### How it works

The declaration returns a class built from the one the module wrote, with the published type behind it. So a module names no ancestor, there is nothing in it to edit, and nothing becomes an operation by inheriting something; and `issubclass` is what the loader asks, because the declaration is the only thing that makes a subclass.

`__init_subclass__` runs as that class is made, which is earlier than `abc`'s own moment and earlier than any call: a class carrying no name or no call is refused at the module's import, and the loader reports that module by name with the reason (`FR-DB-050`) while the rest of the command answers (`FR-DB-060`).
It reads the members rather than `__abstractmethods__`, because the metaclass computes that set after `__init_subclass__` has returned and it is empty while it would be read — measured on 2026-10-29.

`abc.abstractmethod` stays on `run`: it declares which member is the operation's own to supply, and a construction, which nothing does, would still be refused.

Nothing is constructed. `arguments` and `run` are the class's own calls, so an inherited one binds to the operation that reached it — which is what makes a family's shared reading worth having. A family's base is a plain class nothing declared: no subclass of the type, answering for none of the members, refused for none of them, and collected by nobody.

The ancestor is given by building rather than by mutating, because `__bases__` cannot be assigned where the old base is `object` and the new one is not — measured. The class the module wrote therefore stands in the ancestry under its own name, which a reading of `__mro__` shows twice; nothing but such a reading sees it.

### Consequences

A module's author writes one word above a plain class, as before, and the word now buys what it only claimed to buy.

The eleven readings the viewer serves can share a base when they are moved into plugins, and the shared `arguments` will bind to each leaf. Nothing is factored that way yet; the mechanism arrives first.

One spelling is left open and is refused only when it is declared: a class a module both writes `Operation` into and decorates is refused by name, while one that names the ancestor and omits the declaration is structurally an operation and is published. Closing that too would need the loader to refuse a subclass the declaration did not make, which is a mark on the class and a report of its own; it was not written, because no plugin holds a base list for the spelling to be copied from.

`ADR-0071` recorded that the published module is not named after its declaration. The declaration is still there and the reason stands.
