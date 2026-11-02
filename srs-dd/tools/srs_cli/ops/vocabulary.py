# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The words a requirement block may use."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# One of the two modules the directory is read for: nothing else makes an
# operation exist to be performed. No base list in the module — the decorator
# is what gives a plain class the published type, so there is no ancestry
# here for anybody to edit (ADR-0086).
@operation
class Vocabulary:
    """Print the words a requirement block may use."""

    name = "vocabulary"

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the vocabulary; this operation takes no arguments."""
        return view.answered(cls.shown)

    @staticmethod
    def shown(terminal: view.Terminal) -> None:
        """A problem in the specification first, then the words a block may be written in."""
        terminal.problems()
        terminal.vocabulary()


# srs-end: FR-DB-020, FR-DB-040
