# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The links between the selected requirements, drawn as one image."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import FILTERS
from srs_cli.read import view


# implements: FR-DB-020, FR-DB-040
# The same selection a listing makes, drawn instead of printed, which is why
# the filters are the listing's own tuple rather than a second copy of them
# here. The path is a word of the call: an image the caller cannot place is
# an image written somewhere they have to look for.
@operation
class Graph:
    """Write the links between the selected requirements as one self-contained image."""

    name = "graph"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Where the image goes, which requirements are in it, and how far around them."""
        parser.add_argument("path", metavar="PATH", help="where to write the image")
        for narrowing in FILTERS:
            narrowing.declare(parser)
        parser.add_argument(
            "--around", action="store_true", help="widen the selection by one step, to what it links to and from"
        )

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Draw the selection the call carried, where it asked for it."""
        return view.produced(lambda written: written.drawing(args.path, args))


# srs-end: FR-DB-020, FR-DB-040
