# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture layer: its checker, its citations, its drivers, its plan, its price."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation, switches


# implements: FR-DB-020, FR-DB-040
# One verb for the layer's checker and the readings it answers beside the
# check, as the register is one verb: all of them are of the same optional
# layer, and a project without an `arch/` directory has none of them.
@operation
class Arch:
    """Check the architecture layer, name its parts, or read what a cut would cost."""

    name = "arch"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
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

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the layer's checker the reading the call asked for."""
        call = switches(args, "no-write", "strict", "plan", "draft")
        if args.price:
            call += ["--price", args.price]
        if args.drivers is not None:
            call += ["--drivers", *([args.drivers] if args.drivers else [])]
        # Last: the tool reads every word after it as an identifier.
        if args.cite:
            call += ["--cite", *args.cite]
        return delegate("srs_arch", call)


# srs-end: FR-DB-020, FR-DB-040
