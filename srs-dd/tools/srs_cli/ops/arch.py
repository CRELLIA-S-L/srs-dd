# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture layer: its checker, its citations, its drivers, its plan, its price."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.read import arch


# implements: FR-DB-020, FR-DB-040
# One verb for the layer's checker and the readings it answers beside the
# check, as the register is one verb: all of them are of the same optional
# layer, and a project without an `arch/` directory has none of them.
#
# What the layer is made of is `srs_cli.read.arch`, a module of the engine rather
# than of this plugin, imported at the top for the reason `ops/grounds.py`
# gives: the two travel together or neither travels (ADR-0093, ADR-0094).
@operation
class Arch:
    """Check the architecture layer, name its parts, or read what a cut would cost."""

    name = "arch"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """The check, the three readings of a cut, and the citation."""
        parser.add_argument("--no-write", action="store_true", help="check only; the map is left as it is")
        parser.add_argument("--strict", action="store_true", help="a warning fails the check as an error does")
        parser.add_argument("--plan", action="store_true", help="what moving to the designed parts requires")
        parser.add_argument("--draft", action="store_true", help="a cut to argue with, from the files no part carries")
        parser.add_argument(
            "--price", choices=("parts", "areas", "proposed"), help="what a cut costs: links inside, out and in"
        )
        parser.add_argument(
            "--drivers",
            nargs="?",
            const="",
            metavar="E-NNN",
            help="the requirements that drive the cut, or the ones inside one part",
        )
        parser.add_argument("--cite", nargs="+", metavar="E-NNN", help="name these parts as a person is told them")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Ask the layer's checker for the reading the call asked for."""
        # In the order the tool itself read the flags in, so that a call
        # naming two readings answers with the same one it always did.
        layer = arch.Arch()
        if args.cite:
            return reported(layer.citations(args.cite))
        if args.drivers is not None:
            return reported(layer.drivers(args.drivers or None))
        if args.plan:
            return reported(layer.plan())
        if args.price:
            return reported(layer.price(args.price))
        if args.draft:
            return reported(layer.draft())
        return reported(layer.report(write=not args.no_write, strict=args.strict))


# srs-end: FR-DB-020, FR-DB-040
