# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the specification gained, lost and changed since a revision."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# The revision is a word of the call rather than the value of a flag: the
# comparison is what the operation is for, and an operation whose one
# argument is optional would have a default nobody agreed on.
@operation
class Diff:
    """Compare the working tree against a revision or a baseline."""

    name = "diff"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """The revision to compare against; a baseline version is one."""
        parser.add_argument("revision", metavar="REV", help="a git revision, or a baseline by version (1.2.0)")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the revision and answer with the comparison it computed."""
        return computed("srs_view", "comparison", revision=args.revision)


# srs-end: FR-DB-020, FR-DB-040
