#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# How the checker addresses a finding about a requirement.
#
# A finding that opens with a file and a line hands the reader a file to
# open, and the next thing done to that record is an edit by hand, past
# every rule the operations hold. This holds every finding about a
# requirement to the identifier instead — one mechanical assertion over the
# whole output rather than a fixture per message, because a message added
# later is covered by it on the day it is added.
#
# Four findings keep their place, and the requirement's own rationale names
# them: an identifier that is no identifier and one used twice, where
# nothing can be looked up and the two occurrences differ by nothing else;
# and a number past the thousand its file holds or outside the range its
# file's name states, where the file is what the finding is about.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh

LAB=$WORK/srs-address
rm -rf "$LAB"
mkdir -p "$LAB/srs-dd/tools" "$LAB/specs" "$LAB/src" "$LAB/t"
engine_into "$LAB/srs-dd/tools"
command_into "$LAB/srs-dd"

cat > "$LAB/specs/srs-config.json" <<'JSON'
{
  "areas": {"CORE": {"description": "what the system does for its user"}},
  "code_roots": ["src"],
  "test_roots": ["t"],
  "code_extensions": [".py"]
}
JSON

# One specification holding a spread of broken requirements: the findings
# accumulate, and what is asserted is how every one of them is addressed.
cat > "$LAB/specs/10-fr-core.md" <<'MD'
# Functional requirements — core

### FR-CORE-010 — A requirement with no statement

```yaml
status: deferred
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

### FR-CORE-020 — Implemented and carrying no code

```yaml
status: implemented
verification: T
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** carry nothing.

### FR-CORE-030 — Leaning on a requirement nobody wrote

```yaml
status: deferred
verification: I
created: 2026-01-05
derives_from: [FR-CORE-990]
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** lean.

### FR-CORE-040 — Two obligations in one sentence

```yaml
status: deferred
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** act and **shall** also report.

### FR-CORE-050 — Carrying a field the format does not define

```yaml
status: deferred
verification: I
created: 2026-01-05
owner: nobody
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** act.

### FR-CORE-060 — Missing a key the format requires

```yaml
status: deferred
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** act.

### FR-CORE-070 — Naming a path that is not there

```yaml
status: implemented
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [src/nothing.py]
tests: []
```

The system **shall** act.

### FR-CORE-080 — Superseded by nobody

```yaml
status: superseded
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** act.
MD

( cd "$LAB" && srs-dd/spec check --no-write --strict ) > $WORK/srs-address.log 2>&1 || true

# verifies: INV-SPEC-200
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
import sys

OPENS = re.compile(r"^(?:error|warning): (?P<address>[^ ]+) ")
IDENTIFIER = re.compile(r"^[A-Z]+-[A-Z_]+-\d+$")
# The findings the requirement's rationale leaves with their place, by the
# words each is made of: three are about a file and one about two records
# that differ by nothing else.
KEPT = (
    "identifier does not match",
    "is already used at",
    "past the thousand this file holds",
    "outside the range this file's name states",
    "cannot read the file",
)

held = [
    line
    for line in open(WORK + "/srs-address.log", encoding="utf-8").read().split("\n")
    if line.startswith(("error: ", "warning: "))
    and not line.startswith(("error: Requirements:", "error: strict mode"))
]
counted = [line for line in held if not any(word in line for word in KEPT)]
if len(counted) < 8:
    sys.exit(
        "FAIL INV-SPEC-200 - the fixture produced %d findings to judge, which is too few to prove anything:\n%s"
        % (len(counted), "\n".join(held))
    )
for line in counted:
    opened = OPENS.match(line)
    if opened is None:
        sys.exit("FAIL INV-SPEC-200 - a finding opens with nothing this can read:\n%s" % line)
    address = opened.group("address")
    if not IDENTIFIER.match(address):
        sys.exit(
            "FAIL INV-SPEC-200 - a finding about a requirement is addressed by %r rather than by an identifier:\n%s"
            % (address, line)
        )
print("%d findings judged, every one addressed by its identifier" % len(counted))
PY
# srs-end: INV-SPEC-200

# The four that keep their place still carry it: an identifier that is no
# identifier is looked up by nothing else.
cat > "$LAB/specs/10-fr-core.md" <<'MD'
# Functional requirements — core

### FR-CORE-1 — Two digits short

```yaml
status: deferred
verification: I
created: 2026-01-05
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: []
tests: []
```

The system **shall** act.
MD
( cd "$LAB" && srs-dd/spec check --no-write ) > $WORK/srs-address.log 2>&1 || true
grep -q "^error: specs/10-fr-core.md:[0-9]* — identifier does not match" $WORK/srs-address.log \
    || { echo "FAIL INV-SPEC-200 — an identifier that is no identifier lost the place it is found by"
         cat $WORK/srs-address.log; exit 1; }

rm -rf "$LAB"
echo "finding-address: every finding about a requirement is addressed by its identifier, and four keep their file"
