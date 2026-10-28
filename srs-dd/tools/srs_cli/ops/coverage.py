# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gaps: what is realized with no tests, what is built against a draft, what nothing describes."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# The report a listing cannot be narrowed into: its sections are computed
# against each other — a requirement without tests, a draft with code, a code
# file no requirement names — and none of them is a filter over a status.
@operation
class Coverage:
    """Print the gaps: requirements without tests, drafts with code, code outside the specification."""

    name = "coverage"

    def run(self, args: argparse.Namespace) -> Answer:
        """Ask the viewer for the coverage report; this operation takes no arguments."""
        return delegate("srs_view", ["--coverage"])


# srs-end: FR-DB-020, FR-DB-040
