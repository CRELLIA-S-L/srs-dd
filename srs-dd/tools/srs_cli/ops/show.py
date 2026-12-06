# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Requirements: the records themselves, where one is realized, or what derives from it."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check, view


# implements: FR-DB-020, FR-DB-040
# One verb for the readings of a single record, because they answer the same
# question of the same identifier and splitting them would make the caller
# choose between four verbs before knowing which reading they want. The
# selectors are exclusive: `--source` is the region behind the places rather
# than something to ask for beside them, so it brings `--where` with it and
# a call never has to name both.
@operation
class Show:
    """Print requirements in full, or where one is realized, or what derives from it."""

    name = "show"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The identifier, and which of the readings of it is wanted."""
        parser.add_argument(
            "identifier",
            metavar="ID",
            help="a record: a requirement, an open question, a decision, an article or a record of a layer",
        )
        # implements: FR-VIEW-010
        # Several identifiers are one call of the card, because each call is a request and
        # a request re-reads the context before it, so asking once per identifier charges
        # that context again per identifier. The parser takes them rather than refusing
        # them, and a word among them that is no identifier is still refused as a stray.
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
        # implements: FR-VIEW-430
        reading.add_argument("--bare", action="store_true", help="the same, without the rationale")
        # srs-end: FR-VIEW-430
        parser.add_argument("--up", action="store_true", help="with --tree: walk to the ancestors instead")
        # implements: FR-VIEW-440
        parser.add_argument(
            "--linked", action="store_true", help="the requirements its links name, bare as well; brings --bare"
        )
        # srs-end: FR-VIEW-440
        # implements: FR-VIEW-460
        parser.add_argument(
            "--fields",
            metavar="NAMES",
            default="",
            help="the fields of each record to print, comma-separated; --fields=+name adds one and --fields=-name drops one",
        )
        # srs-end: FR-VIEW-460
        # implements: FR-VIEW-540
        reading.add_argument(
            "--value",
            metavar="FIELD",
            default="",
            help="one field of that record, answered as the value it holds and nothing else",
        )
        # srs-end: FR-VIEW-540

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Project the reading of those identifiers the call asked for."""
        stray = cls.stray(args.more)
        if stray:
            return Voice(cls.name).refuses(f"unrecognized arguments: {' '.join(stray)}")
        if args.value:
            return cls.valued(args)
        named = [args.identifier, *args.more]
        selector = cls.selector(args)
        if selector:
            if len(named) > 1:
                return cls.one_at_a_time(selector, named)
            # The three selected readings are one call, because the reading
            # chooses between them on the same fields this parser already made
            # exclusive; `--up` outside a tree is dropped where it is read, as
            # the viewer dropped it.
            return view.answered(
                lambda terminal: terminal.record(args.identifier, source=args.source, tree=args.tree, up=args.up),
                args.fields,
            )
        # implements: FR-VIEW-010, FR-VIEW-430, FR-VIEW-440
        # `--linked` brings `--bare` with it, as `--source` brings `--where`:
        # the linked records exist to be read beside the one asked for, and at
        # their rationales a dozen of them is no longer worth one call.
        bare = args.bare or args.linked
        return view.answered(
            lambda terminal: terminal.cards(named, rationale=not bare, linked=args.linked), args.fields
        )
        # srs-end: FR-VIEW-010, FR-VIEW-430, FR-VIEW-440

    # implements: FR-VIEW-540
    @classmethod
    def valued(cls, args: argparse.Namespace) -> Answer:
        """The value of one field of one record, or the refusal the call earned.

        One field and one record to a call: two values in plain text cannot
        be told apart once they are printed, and a caller that asked for two
        and was given one string would hand that string to a write. The
        other two refusals are the readings this one cannot be combined with
        — the fields a card prints, and the records a card walks to.
        """
        if args.more:
            named = " ".join([args.identifier, *args.more])
            return Voice(cls.name).refuses(
                f"--value takes one record — {named} is {len(args.more) + 1}; call it once per identifier"
            )
        if "," in args.value:
            counted = len([word for word in args.value.split(",") if word.strip()])
            return Voice(cls.name).refuses(f"--value takes one field to a call — {args.value} names {counted}")
        if args.fields:
            return Voice(cls.name).refuses("--value answers one field as a value; --fields chooses what a card prints")
        if args.linked:
            return Voice(cls.name).refuses("--value answers about the record named, never about the ones it links to")
        return view.answered(lambda terminal: terminal.value(args.identifier, args.value.strip()))

    # srs-end: FR-VIEW-540
    @classmethod
    def stray(cls, more: list[str]) -> list[str]:
        """The words beside the first identifier that are no identifier at all.

        Anything else on the line is the stray argument the parser would have
        refused, and is refused in those words rather than mistaken for a
        further record.
        """
        # implements: FR-VIEW-530
        # The shape is the checker's, for every kind of record the project hands an
        # identifier out for, and is asked rather than written again here.
        return [word for word in more if not check.shaped(word)]
        # srs-end: FR-VIEW-530

    @classmethod
    def selector(cls, args: argparse.Namespace) -> str:
        """Which of the readings written for one requirement the call asked for, if any."""
        chosen = [flag for flag in ("where", "source", "tree") if getattr(args, flag)]
        return f"--{chosen[0]}" if chosen else ""

    # implements: FR-VIEW-030, FR-VIEW-370, FR-VIEW-380
    @classmethod
    def one_at_a_time(cls, selector: str, named: list[str]) -> Answer:
        """The sentence a call naming several requirements under a selector is answered with.

        The card takes several; each of the selected readings is written for
        one requirement, so the sentence names the selector that refused
        rather than the operation, which would say the opposite of what the
        call without one does.
        """
        return Voice(cls.name).refuses(
            f"{selector} takes one requirement — {' '.join(named)} is {len(named)}; call it once per identifier"
        )

    # srs-end: FR-VIEW-030, FR-VIEW-370, FR-VIEW-380


# srs-end: FR-DB-020, FR-DB-040
