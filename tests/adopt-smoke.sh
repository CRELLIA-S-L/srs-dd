#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Adopt mode: a project that already has an SRS-shaped specification, in a
# language the tooling has never seen. The invariant under test is that a
# failed adoption leaves the target byte-identical.
#
# verifies: FR-INIT-010, FR-INIT-030, FR-INIT-040, FR-INIT-050
# verifies: FR-INIT-070, FR-INIT-090, FR-CHK-090, FR-CHK-210, IF-CI-010
# verifies: FR-GND-480, FR-INIT-320
#
# One scenario answers for all of them, which is what an end-to-end suite
# is: the mode is detected, the lexicon comes from the flags, a wrong one
# rolls back with its own exit code, the dry run matches the real one, and
# the target that arrives with code already written starts with the
# unclaimed-file rule silenced.
set -eo pipefail

# srs-end: FR-INIT-010
# implements: FR-CI-090
# A hook runs with GIT_INDEX_FILE and GIT_DIR pointing at the commit being
# prepared, and everything this suite starts inherits them — so a `git add`
# meant for the throwaway target below would write that target's paths into
# the commit in progress (FR-CI-090). Cleared here, once, before anything.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}

LEXICON=(--modal-verbs "должен,должна,должно,должны,следует,может,могут"
         --negation-words "не"
         --rationale-markers "Обоснование")

rm -rf $WORK/srs-adopt $WORK/srs-docs

# Fabricate a minimal existing Russian SRS. Two requirements, linked: one
# on its own is isolated by definition, and the `unlinked` rule would then
# be reporting the fixture rather than anything about adoption.
mkdir -p $WORK/srs-adopt/specs/10-fr-app
printf '### FR-APP-010 — Тестовое требование\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\ndepends_on: [FR-APP-020]\n```\n\nСистема **должна** сохранять файл.\n\n### FR-APP-020 — Второе требование\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\n```\n\nСистема **должна** открывать файл.\n' > $WORK/srs-adopt/specs/10-fr-app/000-999.md
# srs-end: FR-CI-090
# verifies: INV-SPEC-080, FR-CHK-250
# The area is a directory, and its second file carries a four-digit number in
# the file of its thousand: adoption reads both files as the area, counts the
# wide number as a requirement, and nothing on the way in narrows it to three
# digits or reads the directory's README as requirements.
printf '### FR-APP-1000 — Тысячное\n\n```yaml\nstatus: deferred\nverification: T\ncreated: 2026-01-05\ndepends_on: [FR-APP-020]\n```\n\nСистема **должна** продолжать.\n' > $WORK/srs-adopt/specs/10-fr-app/1000-1999.md
printf '# Об этой папке\n\nДля людей.\n' > $WORK/srs-adopt/specs/10-fr-app/README.md
find $WORK/srs-adopt -type f | sort | xargs cksum > $WORK/before.sum

# Adopt under --dry-run lists the install and leaves the tree alone.
python3 tools/srs_init.py $WORK/srs-adopt --defaults --dry-run --areas "APP" \
    --grounds yes --period year "${LEXICON[@]}" > $WORK/adopt-dry.log
grep -q "specs/srs-config.json" $WORK/adopt-dry.log
find $WORK/srs-adopt -type f | sort | xargs cksum > $WORK/after.dry.sum
diff $WORK/before.sum $WORK/after.dry.sum
test ! -e $WORK/srs-adopt/specs/srs-config.json

# Wrong lexicon (English defaults vs a Russian spec) must roll back:
# exit 3, tree unchanged. The `|| rc=$?` capture keeps set -e from
# aborting on the expected failure.
rc=0; python3 tools/srs_init.py $WORK/srs-adopt --defaults || rc=$?
test "$rc" -eq 3
find $WORK/srs-adopt -type f | sort | xargs cksum > $WORK/after.sum
diff $WORK/before.sum $WORK/after.sum
test ! -e $WORK/srs-adopt/specs/srs-config.json
test ! -e $WORK/srs-adopt/tools/.srs_check_adopt.py

# Correct lexicon adopts cleanly; skills land, matrix generated.
python3 tools/srs_init.py $WORK/srs-adopt --defaults --areas "APP" \
    --grounds yes --period year "${LEXICON[@]}" | tee $WORK/adopt-real.log

# And what it validated was the target's specification rather than the
# framework's own: the checker is a module of the engine now and runs in the
# installer's process, so the project it reads is the one it was given
# (ADR-0090). The count comes off the fixture, so a fixture that grows is
# compared with what it holds; the section is cut out of the log because the
# installed project's own run prints a count further down.
want=$(cat $WORK/srs-adopt/specs/10-fr-app/*.md | grep -c '^### FR-' || true)
awk '/^Validating the existing specification/,/^created:/' $WORK/adopt-real.log \
    > $WORK/adopt-validation.log
grep -q "Requirements: $want\." $WORK/adopt-validation.log \
    || { echo "FAIL FR-INIT-030 — the validation did not read the target's own specification ($want expected)"
         cat $WORK/adopt-validation.log; exit 1; }

# srs-end: INV-SPEC-080, FR-CHK-250
# verifies: FR-INIT-040
# Every file that carries requirements is byte for byte what it was: the
# comparison above only runs after a rollback, and a successful adoption is
# the one that could have edited them.
grep "$WORK/srs-adopt/specs/10-fr-app/" $WORK/before.sum > $WORK/reqs.before.sum
find $WORK/srs-adopt/specs/10-fr-app -type f | sort | xargs cksum > $WORK/reqs.after.sum
diff $WORK/reqs.before.sum $WORK/reqs.after.sum \
    || { echo "FAIL FR-INIT-040 — adoption changed a file that carries requirements"; exit 1; }
# And the directory is read as the area, the wide number counted, and the
# README beside them read as no requirement at all (INV-SPEC-080, FR-CHK-250).
( cd $WORK/srs-adopt && ./srs-dd/spec model $WORK/adopt.json >/dev/null )
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
ids = sorted(r["id"] for r in json.load(open(WORK + "/adopt.json"))["requirements"])
assert ids == ["FR-APP-010", "FR-APP-020", "FR-APP-1000"], "adopted requirements: %s" % ids
PY

# srs-end: FR-INIT-040
# verifies: FR-INIT-320 — the standard lives in srs-dd/, so adopt writes no
# README under specs/ and sets nothing aside.
test ! -e $WORK/srs-adopt/specs/archive
test ! -e $WORK/srs-adopt/specs/README.md
test -f $WORK/srs-adopt/srs-dd/standard.md
if grep -q "set aside" $WORK/adopt-real.log; then
    echo "FAIL FR-INIT-320 — adopt set aside a standard the project never had"; exit 1
fi

# srs-end: FR-INIT-320
# verifies: FR-GND-480 — the adoption path takes the answer too, and the
# comparison below is what proves the dry run listed the file it writes.
grep -qF '"period": "year"' $WORK/srs-adopt/grounds/grounds-config.json \
    || { echo "FAIL FR-GND-480 — adoption did not carry the chosen period"
         cat $WORK/srs-adopt/grounds/grounds-config.json; exit 1; }

# Adopt is the one mode where --dry-run takes a separate branch, so the
# two lists are compared entry by entry: a file added to the real path and
# forgotten in the dry-run one would be a silent lie.
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
def entries(path):
    out, section = [], None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        head = line.split(':')[0]
        if line.endswith(':') and head in ('created', 'refreshed', 'skipped'):
            section = head
        elif section and line.startswith('  ') and line.strip():
            out.append(section + ' ' + line.strip())
        elif section and not line.startswith('  '):
            section = None
    return sorted(out)

dry, real = entries(WORK + '/adopt-dry.log'), entries(WORK + '/adopt-real.log')
assert dry and dry == real, (
    'dry-run list differs from the real run',
    [x for x in dry if x not in real], [x for x in real if x not in dry])
print('adopt --dry-run matches the real run: %d entries' % len(dry))
PY

test -f $WORK/srs-adopt/specs/90-traceability.md
test -f $WORK/srs-adopt/.claude/skills/srs-harvest/SKILL.md
grep -q "Planning multi-requirement work" $WORK/srs-adopt/.claude/skills/srs/SKILL.md
test -f $WORK/srs-adopt/srs-dd/tools/srs_cli/read/view.py
(cd $WORK/srs-adopt && srs-dd/spec check --strict --no-write)

# Adoption starts with the unclaimed-file rule silenced (FR-CHK-210): a
# project arriving with code already written has files under its roots that
# no requirement names yet, and reporting all of them on the first run is a
# wall rather than a queue. A fresh install has nothing to silence and gets
# no such line — checked from both ends, because a default written for
# everybody would be the opposite decision quietly taken.
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
adopted = json.load(open(WORK + '/srs-adopt/specs/srs-config.json',
                         encoding='utf-8'))
assert adopted.get('rules', {}).get('annotation-absent') == 'off', \
    'adoption did not silence the unclaimed-file rule: %r' % adopted.get('rules')
PY

# srs-end: FR-GND-480
# verifies: FR-INIT-220
# Adopt writes the agent guide too, and builds its substitutions on a path
# of its own — which is how the width marker once travelled into a target
# as itself. No width was passed here, so the line goes rather than filling.
grep -q 'SRS-DD-WIDTH-LINE' $WORK/srs-adopt/AGENTS.md \
    && { echo "FAIL FR-INIT-220 — the width placeholder travelled"; exit 1; }
grep -q 'Line width' $WORK/srs-adopt/AGENTS.md \
    && { echo "FAIL FR-INIT-220 — a width nobody stated was named"; exit 1; }

# srs-end: FR-INIT-220
# verifies: FR-INIT-180, FR-INIT-190
# The checker arrives as a module of the engine, by the walk that copies the
# rest of it. Adopt used to write it itself — it had to run it before any
# tooling was installed — and that path did not go through the copier: it
# shipped 26 of this framework's annotations and an unreplaced version token
# until this assertion existed. The validation reads the target in the
# installer's own process now, and this holds the file it then copies.
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import json
import re
areas = json.load(open('specs/srs-config.json', encoding='utf-8'))['areas']
RE = re.compile(r'(?:implements|verifies):\s*(?:FR|NFR|IF|INV|CON)-(?:%s)-'
                % '|'.join(areas))
text = open(WORK + '/srs-adopt/srs-dd/tools/srs_cli/read/check.py', encoding='utf-8').read()
leaked = [line for line in text.split(chr(10))
          if RE.search(line) and 'srs-ignore' not in line]
assert not leaked, 'adopt shipped our annotations: %s' % leaked[:3]
assert re.search(r'SRS-DD-\d+\.\d+\.\d+', text.split('\"\"\"')[0]), \
    'adopt shipped a checker with no version stamp'
PY2

# The viewer reads a Russian specification without a UTF-8 locale.
(cd $WORK/srs-adopt && LC_ALL=C ./srs-dd/spec list | cat)

# specs/ with markdown but no requirements must refuse, not go fresh.
mkdir -p $WORK/srs-docs/specs
echo "just docs" > $WORK/srs-docs/specs/notes.md
rc=0; python3 tools/srs_init.py $WORK/srs-docs --defaults || rc=$?
test "$rc" -eq 2
test ! -e $WORK/srs-docs/specs/srs-config.json

# srs-end: FR-INIT-180, FR-INIT-190
# verifies: FR-INIT-040, FR-INIT-320
# A project with a README of its own under specs/: it is the project's and
# stays byte for byte, dry run and real run alike; the standard lands in
# srs-dd/ with the marker; no archive appears; no other README is touched;
# and the target's checker reads neither README as requirements.
OWN=$WORK/srs-adopt-own
rm -rf "$OWN"; mkdir -p "$OWN/specs"
cp -r $WORK/srs-adopt/specs/10-fr-app "$OWN/specs/"
printf '# Как мы пишем требования\n\nЭтот файл главный: если что-то ему противоречит, прав он.\nОтменённые требования удаляются.\n' > "$OWN/specs/README.md"
cp "$OWN/specs/README.md" $WORK/own-readme.orig
find "$OWN" -type f | sort | xargs cksum > $WORK/own-before.sum

python3 tools/srs_init.py "$OWN" --defaults --dry-run --areas "APP" "${LEXICON[@]}" > $WORK/own-dry.log
if grep -q "set aside\|->" $WORK/own-dry.log; then
    echo "FAIL FR-INIT-040 — the dry run lists a move of the project's README"; cat $WORK/own-dry.log; exit 1
fi
grep -qF "  srs-dd/standard.md" $WORK/own-dry.log \
    || { echo "FAIL FR-INIT-320 — the dry run does not list the standard being installed"; cat $WORK/own-dry.log; exit 1; }
find "$OWN" -type f | sort | xargs cksum > $WORK/own-after.sum
diff $WORK/own-before.sum $WORK/own-after.sum

python3 tools/srs_init.py "$OWN" --defaults --areas "APP" "${LEXICON[@]}" > $WORK/own-real.log
cmp $WORK/own-readme.orig "$OWN/specs/README.md" \
    || { echo "FAIL FR-INIT-040 — the project's README under specs/ was changed"; exit 1; }
test ! -e "$OWN/specs/archive" || { echo "FAIL FR-INIT-040 — adopt made an archive nothing asked for"; exit 1; }
grep -q "SRS-DD-[0-9]" "$OWN/srs-dd/standard.md" \
    || { echo "FAIL FR-INIT-320 — the installed standard carries no marker"; exit 1; }
grep -qF 'Об этой папке' "$OWN/specs/10-fr-app/README.md" \
    || { echo "FAIL FR-INIT-040 — an area directory's README was touched"; exit 1; }
(cd "$OWN" && srs-dd/spec check --no-write) > $WORK/own-check.log 2>&1
grep -q "Files scanned: 2\." $WORK/own-check.log \
    || { echo "FAIL FR-INIT-040 — the target's checker read a README as requirements"; cat $WORK/own-check.log; exit 1; }
# srs-end: FR-INIT-040, FR-INIT-320

echo "adopt-smoke: a specification of somebody else's is adopted without being rewritten, in either language, and what the installer refuses it refuses before touching anything"
