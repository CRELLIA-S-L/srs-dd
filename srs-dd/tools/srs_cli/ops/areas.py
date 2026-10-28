# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the specification is divided into, and how much each part holds."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a reading of `list`: the answer is one line
# per area with a count, and nothing in it is a requirement, so a listing's
# filters have nothing to narrow here.
@operation
class Areas:
    """Print the areas this project is divided into, with how many each holds."""

    name = "areas"

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the viewer for the areas; this operation takes no arguments."""
        return delegate("srs_view", ["--areas"])


# srs-end: FR-DB-020, FR-DB-040
