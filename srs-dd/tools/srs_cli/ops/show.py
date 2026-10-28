# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""One requirement: the record itself, where it is realized, or what derives from it."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# One verb for the readings of a single record, because they answer the same
# question of the same identifier and splitting them would make the caller
# choose between four verbs before knowing which reading they want. The
# selectors are exclusive: `--source` is the region behind the places rather
# than something to ask for beside them, so it brings `--where` with it and
# a call never has to name both.
@operation
class Show:
    """Print one requirement in full, where it is realized, or what derives from it."""

    name = "show"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """The identifier, and which of the readings of it is wanted."""
        parser.add_argument("identifier", metavar="ID", help="a requirement, e.g. FR-CORE-020")
        reading = parser.add_mutually_exclusive_group()
        reading.add_argument(
            "--where",
            action="store_true",
            help="where it is realized: every annotation naming it, and the files that carry none",
        )
        reading.add_argument(
            "--source", action="store_true", help="the region each of those annotations marks; the places come with it"
        )
        reading.add_argument("--tree", action="store_true", help="what derives from it")
        parser.add_argument("--up", action="store_true", help="with --tree: walk to the ancestors instead")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the reading the call asked for and keep what it printed."""
        # The identifier is the value of `--tree` rather than a word of its
        # own there, which is why the two readings build the call differently.
        # `--up` outside a tree is dropped, as the viewer drops it.
        if args.tree:
            return delegate("srs_view", ["--tree", args.identifier, *(["--up"] if args.up else [])])
        flags = ["--where"] if args.where or args.source else []
        if args.source:
            flags.append("--source")
        return delegate("srs_view", [args.identifier, *flags])


# srs-end: FR-DB-020, FR-DB-040
