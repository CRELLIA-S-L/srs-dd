# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The citation of one record or several, as the guides ask for it."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# One of the two modules the directory is read for: nothing else makes an
# operation exist to be performed. No base class anywhere — the decorator is
# what makes a plain class an operation of the published type.
@operation
class Cite:
    """Print the citation of one record or several."""

    name = "cite"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """One identifier or more, as the citation rule asks for them."""
        parser.add_argument("ids", nargs="+", metavar="ID", help="a requirement, decision or record")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the identifiers to the viewer and answer with the citations it computed."""
        return computed("srs_view", "citations", ids=args.ids)


# srs-end: FR-DB-020, FR-DB-040
