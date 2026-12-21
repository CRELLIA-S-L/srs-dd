# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Where operations live: one module per operation, found by being here.

A module in this package may reach the surface it writes against either way
— `from srs_cli.base.surface import Answer, operation` or
`from ..surface import Answer, operation` — because this is a package and
its modules are imported as part of it. Nothing imports them by name: the
loader reads the directory, and a file placed here is an operation the
command performs.
"""

# file implements: INV-DB-020

# implements: FR-DB-040
# The file that makes this a package rather than a directory of scripts, and
# with it the relative import above: a module loaded by its file has no
# package to be relative to.
# srs-end: FR-DB-040
