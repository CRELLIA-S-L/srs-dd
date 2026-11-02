# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The command itself: what a call becomes, and what an operation is written against.

Five modules. `surface` is everything a module in `ops/` writes against — the
published type, the answer and the exit codes. `registry` is how those
modules are found and held, `command` is what one call becomes, `output` is
the one place anything is written, and `tools` is where this installation
sits and which of the optional layers travelled with it.

A sibling of `ops/` and of `read/` rather than the package above them, so
that an operation reaching the surface reaches sideways: nothing here is
imported by its enclosing package, and `srs_cli/` itself holds no module
anybody could import.
"""

# file implements: INV-DB-020
