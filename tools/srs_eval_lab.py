#!/usr/bin/env python3
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# file implements: CON-SPEC-030, NFR-SPEC-010
"""The copy a measurement is given to run in.

One place rather than one per tool: a copy made three ways is three answers to
where a run may write, and the three measurements of this framework all need
the same one.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

# implements: FR-SKILL-1050, CON-SKILL-010
# What no run needs and what would make the copy another project: the bytecode
# of this machine and the two directories a render and a publish leave behind.
# The history travels, because a procedure under measurement reads it — the
# commit procedure's scenario is given `git status`, `git diff` and `git log`,
# and a copy without `.git` would measure a refusal rather than a procedure.
LEFT = shutil.ignore_patterns("__pycache__", ".srs-site", "public")


def copied(root: Path | str) -> Path:
    """A copy of that project, made for one run, under a directory of its own.

    The caller owns it and takes it away afterwards; the directory above the
    copy is what it removes, since that is what this made.
    The copy keeps the project's own name, because a procedure that reports
    where it is reports a path a reader recognises. The name is read off the
    resolved path: a caller handing this the directory it is standing in gives
    a path whose last part is no name at all.
    """
    held = Path(root).resolve()
    into = Path(tempfile.mkdtemp(prefix="srs-eval-"))
    lab = into / held.name
    shutil.copytree(held, lab, ignore=LEFT, symlinks=True)
    return lab


# srs-end: FR-SKILL-1050, CON-SKILL-010
