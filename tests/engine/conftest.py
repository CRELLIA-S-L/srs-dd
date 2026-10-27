# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
"""Where the engine is imported from, for the tests of this directory.

The package is not installed and never will be (`NFR-SPEC-010`), so the
directory it ships in goes on the path here — the one place these tests say
anything about where the code lives.
"""

from __future__ import annotations

import sys
from pathlib import Path

# verifies: FR-CI-220
# The one place these cases say anything about where the code lives.
TOOLS = Path(__file__).resolve().parents[2] / "srs-dd" / "tools"

if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

# srs-end: FR-CI-220
