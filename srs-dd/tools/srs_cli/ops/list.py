# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The requirements a set of filters selects, and what each one obliges."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation

# What the call may narrow by, declared once: the name is the viewer's own
# flag, so a filter is added here and passed through without a branch of its
# own, and the help a caller reads is the same text in both passes.
FILTERS = (
    ("area", "AREA", "requirements of this area alone"),
    ("status", "STATUS", "requirements holding this status"),
    ("type", "TYPE", "requirements of this type (FR, NFR, IF, …)"),
    ("verification", "METHOD", "requirements verified this way (T, D, I, A)"),
    ("grep", "WORD", "requirements whose text, or the prose beside it, holds this"),
    ("code", "PATH[:LINE]", "requirements describing this file or directory"),
)


# implements: FR-DB-020, FR-DB-040
# One verb, and the filters narrow together: the viewer takes them in one
# call and intersects them, so a verb per filter would both multiply the
# operations and lose the only way to ask a narrow question.
@operation
class List:
    """List the requirements the filters select."""

    name = "list"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Every filter the listing narrows by, and whether the statements come with it."""
        for name, metavar, summary in FILTERS:
            parser.add_argument(f"--{name}", metavar=metavar, help=summary)
        parser.add_argument(
            "--statements", action="store_true", help="print what each requirement obliges beneath its line"
        )

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the filters the call carried and answer with the listing it computed."""
        # A filter nobody gave is its own absence: the reading takes all six
        # and narrows by the ones that are there, which is what it did when
        # they were flags.
        narrowed = {name: getattr(args, name) for name, *_ in FILTERS}
        return computed("srs_view", "listing", statements=args.statements, **narrowed)


# srs-end: FR-DB-020, FR-DB-040
