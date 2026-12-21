# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What narrows a reading of the specification, for the readings that narrow."""

from __future__ import annotations

import argparse


# implements: FR-DB-020
# One vocabulary for two readings: the listing and the image take the same six
# narrowings, and the triples lived in the listing — so the image imported the
# listing to draw a graph, and both unpacked a tuple by position in two places
# each. A filter declares itself into a parser and reads itself back out of a
# parsed call, so neither reading knows what a filter is made of.
class Filter:
    """One way of narrowing a reading: the flag it is spelled with, and what it selects."""

    def __init__(self, name: str, metavar: str, selects: str) -> None:
        """The viewer's own flag name, what its value is called in the usage, and what it narrows to."""
        self.name = name
        self.metavar = metavar
        self.selects = selects

    def declare(self, parser: argparse.ArgumentParser) -> None:
        """Put this filter on a parser, spelled as the viewer spells it.

        The name is the viewer's own, so a filter is added here and passed
        through with no branch of its own, and the help a caller reads is the
        same text in both readings.
        """
        parser.add_argument(f"--{self.name}", metavar=self.metavar, help=self.selects)

    def narrowing(self, args: argparse.Namespace) -> object:
        """What the call narrowed this filter to, or nothing where it did not."""
        return getattr(args, self.name)


FILTERS = (
    Filter("area", "AREA", "requirements of this area alone"),
    Filter("status", "STATUS", "requirements holding this status"),
    Filter("type", "TYPE", "requirements of this type (FR, NFR, IF, …)"),
    Filter("verification", "METHOD", "requirements verified this way (T, D, I, A)"),
    Filter("grep", "WORD", "requirements whose text, or the prose beside it, holds this"),
    Filter("code", "PATH[:LINE]", "requirements describing this file or directory"),
)
# srs-end: FR-DB-020
