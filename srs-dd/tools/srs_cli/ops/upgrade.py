# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The framework in this project, brought to a newer release."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, operation, spawn, switches

# What the tool takes beside its one switch: the flag it spells and where the
# parsed call carries it. `--from` is `source` here because `from` is a word
# of the language and cannot name an attribute.
VALUES = (("ref", "ref"), ("from", "source"), ("period", "period"), ("grounds", "grounds"), ("arch", "arch"))


# implements: FR-DB-020, FR-DB-040
# The one operation that converses: it prints the version transition, the
# upgrade notes and the file list, and then asks. A question written into a
# buffer nobody reads is a run that hangs with an empty screen, so the tool
# is handed the terminal and the answer is the severity it ended with.
@operation
class Upgrade:
    """Upgrade the framework in this project, after it has shown what would change."""

    name = "upgrade"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """What to fetch, where from, and which optional layers to arrive with."""
        parser.add_argument("--yes", action="store_true", help="apply without asking")
        parser.add_argument("--ref", metavar="REF", help="the branch or tag to fetch, e.g. v1.2.0")
        parser.add_argument("--from", dest="source", metavar="PATH", help="use a framework clone you already have")
        parser.add_argument(
            "--period",
            choices=("month", "quarter", "year"),
            help="with --grounds yes: the unit the register's dashboard counts arrivals in",
        )
        parser.add_argument("--grounds", choices=("yes", "no"), help="add the grounds register, or say no")
        parser.add_argument("--arch", choices=("yes", "no"), help="add the architecture layer, or say no")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the tool the call and the terminal, and keep the number it ended with."""
        call = switches(args, "yes")
        for flag, attribute in VALUES:
            value = getattr(args, attribute)
            if value:
                call += [f"--{flag}", value]
        return spawn("srs_upgrade", call, converses=True)


# srs-end: FR-DB-020, FR-DB-040
