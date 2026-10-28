# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The links between the selected requirements, drawn as one image."""

from __future__ import annotations

import argparse

from srs_cli.ops.list import FILTERS
from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# The same selection a listing makes, drawn instead of printed, which is why
# the filters are the listing's own tuple rather than a second copy of them
# here. The path is a word of the call: an image the caller cannot place is
# an image written somewhere they have to look for.
@operation
class Graph:
    """Write the links between the selected requirements as one self-contained image."""

    name = "graph"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Where the image goes, which requirements are in it, and how far around them."""
        parser.add_argument("path", metavar="PATH", help="where to write the image")
        for name, metavar, summary in FILTERS:
            parser.add_argument(f"--{name}", metavar=metavar, help=summary)
        parser.add_argument(
            "--around", action="store_true", help="widen the selection by one step, to what it links to and from"
        )

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the image's path and the selection to draw."""
        call = ["--svg", args.path]
        for name, *_ in FILTERS:
            value = getattr(args, name)
            if value is not None:
                call += [f"--{name}", value]
        if args.around:
            call.append("--around")
        return delegate("srs_view", call)


# srs-end: FR-DB-020, FR-DB-040
