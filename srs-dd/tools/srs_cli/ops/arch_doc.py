# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture layer as a document for a person to read."""

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation, reported
from srs_cli.read import arch_doc


# implements: FR-DB-020, FR-DB-040
# A verb of its own and not a reading of `arch`, because this is not a
# reading of the layer's state: the checker says what is wrong with the
# layer and this says what the layer holds. The file is named for the
# operation with the hyphen written as an underscore, which is what an
# import needs and what the directory's own suite asserts.
#
# What the document is made of is `srs_cli.read.arch_doc`, a module of the engine
# rather than of this plugin, imported at the top for the reason
# `ops/grounds.py` gives: the two travel together or neither travels
# (ADR-0093, ADR-0094).
@operation
class ArchDoc:
    """Print the architecture layer as a document, or as one self-contained page."""

    name = "arch-doc"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """Whether the document comes back as a page, and what is published beside it."""
        parser.add_argument("--html", action="store_true", help="the same document as one self-contained page")
        parser.add_argument("--link", metavar="PAGE,…", help="with --html: the published pages beside it")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """The form of the document the call asked for; it writes nowhere itself."""
        return reported(arch_doc.ArchDoc().report(html=args.html, link=args.link))


# srs-end: FR-DB-020, FR-DB-040
