# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification engine: one command, and the operations behind it.

Five modules and a directory of operations: `surface` is everything a module
in `ops/` writes against, `registry` is how those modules are found and
held, `command` is what a call becomes, `output` is the one place anything is
written, and `tools` reaches the older tools shipped beside this package.
Importing this package gives a caller the command and nothing else; an
operation's author imports `srs_cli.surface`.

Every module here opens with `from __future__ import annotations`, and that
is the one import in the package with a reason outside itself: the oldest
Python this tooling promises to run on is 3.9, where `dict | None` in an
annotation is a runtime error, and the future import makes the modern
spelling safe there.
That floor is exercised rather than taken on trust — a suite parses every
tool on it and asks this package for an answer there — and the pipeline
installs that version beside the newest release.
"""

# implements: FR-DB-010
# What a caller reaches the command by: the package's name. The
# executable imports this and nothing deeper, so the cut inside can
# move without any caller following it.
from srs_cli.command import Command

# srs-end: FR-DB-010

__all__ = ["Command"]
