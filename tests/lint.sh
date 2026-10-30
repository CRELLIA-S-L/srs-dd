#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The lint rules the project declares, over the code written against them.
#
# file verifies: FR-CI-200
#
# The scope is named here rather than in `ruff.toml` so that the rules and the
# code they govern are two decisions: the engine is linted whole, by directory,
# so a module added to it is covered without this file being edited, and the
# tools written before the rules existed are left alone deliberately.
set -eo pipefail
cd "$(dirname "$0")/.."

SCOPE="srs-dd/tools/srs_cli srs-dd/spec"

# implements: FR-CI-200
# Optional, as the self-test's YAML parser is (FR-CI-030): a contributor
# without the linter loses this check and nothing else, and the pipeline
# installs it pinned.
if ! command -v ruff >/dev/null 2>&1; then
    echo "lint: ruff is not installed — this check was skipped, nothing else"
    exit 0
fi

ruff check --no-cache $SCOPE
ruff format --no-cache --check --diff $SCOPE

# And the rules bite: a file with a construction the project has retired is
# refused under the same configuration. Written outside the tree, because a
# fixture inside the scope would be a file the gate then governs.
FIXTURE=$(mktemp -d)/retired.py
cat > "$FIXTURE" <<'RETIRED'
import os.path


class Legacy(object):
    def where(self):
        return os.path.join("a", "b")
RETIRED
if ruff check --no-cache --config ruff.toml "$FIXTURE" >/dev/null 2>&1; then
    echo "FAIL: the lint rules accepted a retired construction" >&2
    exit 1
fi
rm -rf "$(dirname "$FIXTURE")"

# verifies: INV-DB-010
# The rule against printing is switched off per file, so the statement holds
# only while it is switched off for one of them: a second name here passes the
# linter and nothing else looks at it.
python3 - <<'LIFTED'
import io
import re
import sys

text = io.open("ruff.toml", encoding="utf-8").read()
section = text.split("[lint.per-file-ignores]", 1)[1] if "[lint.per-file-ignores]" in text else ""
section = re.split(r"^\[", section, maxsplit=1, flags=re.M)[0]
lifted = [name for name, rules in re.findall(r'^"([^"]+)"\s*=\s*\[(.*?)\]', section, re.M | re.S)
          if "T201" in rules]
if len(lifted) != 1:
    sys.exit("lint: the rule against printing is lifted for %d file(s) — %s; one module of the "
             "command writes (INV-DB-010)" % (len(lifted), ", ".join(lifted) or "none"))
sys.stdout.write("lint: the rule against printing is lifted for %s and no other\n" % lifted[0])
LIFTED
# srs-end: INV-DB-010

echo "lint: the declared rules pass over the code written against them, and refuse a construction the project has retired"
# srs-end: FR-CI-200
