# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The citation of one record or several, as the guides ask for it."""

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
class Cite:
    """Print the citation of one record or several."""

    name = "cite"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """One identifier or more, as the citation rule asks for them."""
        parser.add_argument("ids", nargs="+", metavar="ID", help="a requirement, decision or record")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the citation of each identifier the call named."""
        return view.answered(lambda terminal: terminal.citations(args.ids))


# srs-end: FR-DB-020, FR-DB-040
