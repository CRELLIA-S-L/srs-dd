#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The engine's own behaviour, at the level of its objects.
#
# file verifies: FR-CI-220
#
# A wrapper rather than a step of its own in the pipeline: the suites of this
# repository are files in tests/ and each is one step (FR-CI-120) with one row
# in the verification document (FR-CI-130), and the modules under tests/engine
# are the cases this one runs. Nothing is cached and no bytecode is written,
# because the gate refuses a suite that leaves either behind (FR-CI-160).
set -eo pipefail
cd "$(dirname "$0")/.."

# implements: FR-CI-220
# Optional as the linter and the floor interpreter are (FR-CI-030): a
# contributor without it loses these cases and nothing else, and the pipeline
# installs it pinned.
if ! python3 -c "import pytest" >/dev/null 2>&1; then
    echo "engine: pytest is not installed — these cases were skipped, nothing else"
    exit 0
fi

PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/engine -q -p no:cacheprovider
echo "engine: the cases under tests/engine pass against the engine's own objects"
# srs-end: FR-CI-220
