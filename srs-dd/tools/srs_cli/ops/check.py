# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification's own checker, and the matrix it regenerates."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.ops.base import Repository
from srs_cli.read import check


# implements: FR-DB-020, FR-DB-040
# One verb for the checker, with the checker's own two switches: it is one
# answer — whether the specification holds together — and the switches say
# what it may write and how it prices a warning.
#
# What the checker is made of is `srs_cli.read.check`, a module of the engine
# rather than of this plugin: the viewer, the model and the page read a
# specification through the same reading, and a plugin is not something
# another module imports (ADR-0090). What is here is the call.
@operation
class Check:
    """Check the specification and regenerate the traceability matrix."""

    name = "check"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Whether the matrix may be rewritten, and what a warning is worth."""
        parser.add_argument("--no-write", action="store_true", help="check only; the matrix is left as it is")
        parser.add_argument("--strict", action="store_true", help="a warning fails the check as an error does")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Run the checker over this project and answer with what it said.

        The repository is what the baseline rule reads the tags of; the rest
        of the checker asks nothing of git.
        """
        return reported(check.Checker(Repository()).report(write=not args.no_write, strict=args.strict))


# srs-end: FR-DB-020, FR-DB-040
