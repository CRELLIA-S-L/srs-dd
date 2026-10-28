# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification at a glance: the counts, the areas and every requirement."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, computed, operation


# implements: FR-DB-020, FR-DB-040
# The viewer's default answer, which is three readings in one — how many
# requirements of each status, what the specification is divided into, and
# the whole listing. No filters: narrowing is what `list` is for, and a
# summary of a tenth of a specification is a listing with a header on it.
@operation
class Summary:
    """Print the counts, the areas and every requirement."""

    name = "summary"

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the viewer for its default answer; this operation takes no arguments."""
        return computed("srs_view", "summary")


# srs-end: FR-DB-020, FR-DB-040
