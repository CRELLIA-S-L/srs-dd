# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The words a requirement block may use."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# One of the two modules the directory is read for: nothing else makes an
# operation exist to be performed. No base class anywhere — the decorator is
# what makes a plain class an operation of the published type.
@operation
class Vocabulary:
    """Print the words a requirement block may use."""

    name = "vocabulary"

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the viewer for the vocabulary; this operation takes no arguments."""
        return delegate("srs_view", ["--vocabulary"])


# srs-end: FR-DB-020, FR-DB-040
