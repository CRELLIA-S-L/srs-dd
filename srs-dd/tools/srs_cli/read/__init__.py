# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What a specification, a register and an architecture layer are read as.

`parse` is the record shape every checker reads a block through, `check` the
specification's own checker, `view_model` the model behind every reading of
it, `view` the terminal that model is projected into and `view_page` the page
it renders as. Three more travel only where the project keeps their layer:
`grounds` and `arch` are the optional layers' checkers, `arch_doc` the
architecture's document.

A reading is not a plugin: it is imported by name, by whichever operation
answers through it and by the installer, which validates somebody else's
specification in its own process before writing anything (ADR-0090). Which
of the eight are here is therefore a fact about one installation, and the
tooling keys the optional layers on exactly that.
"""

# file implements: INV-DB-020
