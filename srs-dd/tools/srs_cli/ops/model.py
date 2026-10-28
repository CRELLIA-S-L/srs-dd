# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The published model of the specification, as JSON, for a caller's own scripts."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# What the framework promises to keep stable, and what the register's and the
# layer's checkers already read the specification through. Not the same thing
# as the `--json` every operation here answers to: that one is the form of
# this engine's answer, and this is the document the answer carries.
@operation
class Model:
    """Print the published model of the specification as JSON, or write it to a path."""

    name = "model"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Where the model goes, and whether a comparison travels in it."""
        parser.add_argument("path", nargs="?", metavar="PATH", help="where to write it (default the answer itself)")
        parser.add_argument("--diff", metavar="REV", help="carry the comparison against this revision too")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the path to write the model to, and the revision to carry."""
        call = ["--json", *([args.path] if args.path else [])]
        if args.diff:
            call += ["--diff", args.diff]
        return delegate("srs_view", call)


# srs-end: FR-DB-020, FR-DB-040
