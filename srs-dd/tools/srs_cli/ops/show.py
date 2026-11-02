# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""One requirement: the record itself, where it is realized, or what derives from it."""

from __future__ import annotations

import argparse
import re

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import parse, view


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

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The identifier, and which of the readings of it is wanted."""
        parser.add_argument("identifier", metavar="ID", help="a requirement, e.g. FR-CORE-020")
        # implements: FR-VIEW-010
        # Two identifiers on the line are the commonest way of asking for more than this
        # reading shows, so they are taken rather than refused by the parser, and answered
        # with a sentence that names both and says what to type instead.
        parser.add_argument("more", nargs="*", metavar="ID", help=argparse.SUPPRESS)
        # srs-end: FR-VIEW-010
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

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the reading of that identifier the call asked for."""
        if args.more:
            return cls.one_at_a_time(args)
        # All four readings are one call, because the reading chooses between
        # them on the same fields this parser already made exclusive; `--up`
        # outside a tree is dropped where it is read, as the viewer dropped it.
        return view.answered(
            lambda terminal: terminal.record(
                args.identifier, where=args.where, source=args.source, tree=args.tree, up=args.up
            )
        )

    # implements: FR-VIEW-010
    @classmethod
    def one_at_a_time(cls, args: argparse.Namespace) -> Answer:
        """The sentence a call naming more than one requirement is answered with.

        Only where every extra word is an identifier: anything else on the
        line is the stray argument the parser would have refused, and is
        refused in those words rather than mistaken for a second record.
        """
        # implements: INV-SPEC-080, IF-SPEC-040
        # The shape the format fixes, whatever an area is called: one joining two words
        # with an underscore is one identifier, not two.
        shaped = re.compile(rf"^[A-Z]+-{parse.AREA}-{parse.NUMBER}$")
        stray = [word for word in args.more if not shaped.match(word)]
        # srs-end: INV-SPEC-080, IF-SPEC-040
        if stray:
            return Voice(cls.name).refuses(f"unrecognized arguments: {' '.join(stray)}")
        named = " ".join([args.identifier, *args.more])
        return Voice(cls.name).refuses(
            f"one requirement at a time — {named} is {1 + len(args.more)}; "
            f"call it once per identifier, or spec cite {named} for the citations"
        )

    # srs-end: FR-VIEW-010


# srs-end: FR-DB-020, FR-DB-040
