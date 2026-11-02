# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the specification is divided into, and how much each part holds."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a reading of `list`: the answer is one line
# per area with a count, and nothing in it is a requirement, so a listing's
# filters have nothing to narrow here.
@operation
class Areas:
    """Print the areas this project is divided into, with how many each holds."""

    name = "areas"

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the areas of the reading; this operation takes no arguments."""
        return view.answered(cls.shown)

    @staticmethod
    def shown(terminal: view.Terminal) -> None:
        """A problem in the specification first, as every terminal reading says it, then the areas."""
        terminal.problems()
        terminal.areas()


# srs-end: FR-DB-020, FR-DB-040
