# ADR-0135 — A layer answers for its own settings and the reading prints what came back

- **Status:** accepted
- **Date:** 2026-12-16
- **Related requirements:** FR-VIEW-480, FR-SKILL-1010

## Context and problem statement

`FR-VIEW-480` printed the settings of `specs/srs-config.json` only.
The register and the architecture layer keep configurations of their own, and nothing printed those: `period`, the unit the register's dashboard counts arrivals in, was reachable only by opening `grounds/grounds-config.json`, which is what `FR-SKILL-1010` forbids a procedure to name — so the one procedure that needs the value had no conforming way to name it, and the two requirements could not both hold.

## Considered options

1. The core reading merges each layer's defaults itself, reading the layer's configuration file.
2. Each layer's reading publishes what that layer is configured with, and the core reading prints it.
3. Narrow `FR-SKILL-1010` instead, so that naming a layer's configuration file is permitted.

## Decision outcome

The second. A layer's defaults are declared in that layer's module — `DEFAULTS` in the register's reading, the dict the architecture layer's `Configuration` is built from — and a merge in the core reading would be a second place for the same fallbacks, which `INV-SPEC-110` exists because of. The third was refused because it gives back the read the requirement was written to remove.

### How it works

Each layer's reading publishes `settings(root)`, which answers with what that layer is configured with over the format's own fallbacks, and with nothing at all where the project keeps no such layer — decided by the directory beside the specification, which is the fact every reading of a layer and both of its operations already decide presence on. A layer kept with no configuration of its own declares nothing and still answers with the fallbacks, because the fallback is in force whether or not a file was written; deciding on the file instead would have eaten that half of the statement, which a case of the suite now holds.
The core reading asks each layer in turn through the same object that already answers whether a layer travelled with this install, and prints a row per key under the layer's own name.
The name stands in front of the key because all three configurations declare `rules`: a bare `rules` row would be read as the specification's.
Where a project keeps a layer whose module did not travel, the reading prints nothing of it and says nothing — a half install is not this reading's finding.

A setting whose value holds groups or objects — the declared order is groups of parts — prints each of them as its own parts with the next divided from it, rather than as the language's rendering of a list inside a list: the row is read by whoever asked for the setting, and a repr is not an answer they can act on.

### Consequences

A key added to a layer's configuration is printed by the reading on the day it lands, with no edit here.
A layer's reading now has one caller in the core, which the core could not have before the question of whether a layer travelled had an object of its own.
