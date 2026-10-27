# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""The specification engine: one command, and the operations behind it.

Five modules and a directory of operations: `surface` is everything a module
in `ops/` writes against, `registry` is how those modules are found and
held, `command` is what a call becomes, `output` is the one place anything is
written, and `tools` reaches the older tools shipped beside this package.
Importing this package gives a caller the command and nothing else; an
operation's author imports `srs_cli.surface`.

Every module here opens with `from __future__ import annotations`, and that
is the one import in the package with a reason outside itself: `NFR-SPEC-010`
puts the floor at Python 3.9, where `dict | None` in an annotation is a
runtime error, and the future import makes the modern spelling safe there.
The floor is exercised rather than taken on trust: `tests/floor.sh` parses
every tool on 3.9 and asks this package for an answer there (`FR-CI-210`),
and the pipeline installs that version beside the newest release.
"""

# implements: FR-DB-010
# What a caller reaches the command by: the package's name. The
# executable imports this and nothing deeper, so the cut inside can
# move without any caller following it.
from srs_cli.command import Command

# srs-end: FR-DB-010

__all__ = ["Command"]
