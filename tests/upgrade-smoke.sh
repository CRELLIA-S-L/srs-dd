#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-dd/spec upgrade: the one command an installed project runs to pick up
# a new framework version. Exercised against this working tree through
# --from, so the suite never reaches the network.
#
# verifies: FR-INIT-120, FR-INIT-130, FR-INIT-140, FR-INIT-160
# verifies: FR-SKILL-060, FR-GND-290, FR-GND-480, FR-INIT-440
set -eo pipefail

# srs-end: FR-INIT-120, FR-INIT-130, FR-INIT-140, FR-INIT-160, FR-SKILL-060, FR-GND-290, FR-GND-480, FR-INIT-440
# implements: FR-CI-090
# A hook runs with GIT_INDEX_FILE and GIT_DIR pointing at the commit being
# prepared, and everything this suite starts inherits them — so a `git add`
# meant for the throwaway target below would write that target's paths into
# the commit in progress (FR-CI-090). Cleared here, once, before anything.
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
FRAMEWORK=$(pwd)

rm -rf $WORK/srs-upg
python3 tools/srs_init.py $WORK/srs-upg --defaults --ci none >/dev/null

# The upgrade travels with the project, as a module of the command's own
# package, and the project records where it came from.
test -f $WORK/srs-upg/srs-dd/spec
test -f $WORK/srs-upg/srs-dd/tools/srs_cli/ops/upgrade.py
if [ -e $WORK/srs-upg/srs-dd/tools/srs_upgrade.py ]; then
    echo "FAIL FR-INIT-120 — the tool the operation replaced was installed"
    exit 1
fi
test -f $WORK/srs-upg/.claude/skills/srs-upgrade/SKILL.md
grep -q '"framework_url"' $WORK/srs-upg/specs/srs-config.json
# An SSH remote must not travel: the project upgrading is somebody else's
# machine, without this maintainer's keys.
if grep -q '"framework_url": "git@' $WORK/srs-upg/specs/srs-config.json; then
    echo "framework_url must be an address a stranger can fetch"
    exit 1
fi

# Make the version transition visible: pretend the project is a release
# behind. Written where the version lives, which is the parser.
python3 - <<'PY'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
import re
p = WORK + '/srs-upg/srs-dd/tools/srs_cli/read/parse.py'
s = open(p, encoding='utf-8').read()
open(p, 'w', encoding='utf-8').write(
    re.sub(r'__version__ = "[^"]+"', '__version__ = "0.0.1"', s, count=1))
PY

# Without a terminal and without --yes it must refuse, and write nothing:
# the refusal names what a run with nobody to confirm at does instead,
# and the checksums on both sides are what says nothing was written
# (FR-INIT-440).
find $WORK/srs-upg -type f | sort | xargs cksum > $WORK/upg-before.sum
rc=0; python3 $WORK/srs-upg/srs-dd/spec upgrade --from "$FRAMEWORK" \
    > $WORK/upg-refuse.log 2>&1 </dev/null || rc=$?
test "$rc" -eq 2
grep -q "Re-run with --yes" $WORK/upg-refuse.log
find $WORK/srs-upg -type f | sort | xargs cksum > $WORK/upg-after.sum
diff $WORK/upg-before.sum $WORK/upg-after.sum

# The refusal still showed the change: transition, what arrived, what to
# do about it, and the file list.
grep -q "checker 0.0.1 ->" $WORK/upg-refuse.log \
    || grep -q "checker 0.0.1 →" $WORK/upg-refuse.log
grep -q "What is new" $WORK/upg-refuse.log
grep -q "^  + " $WORK/upg-refuse.log
grep -q "Full text: CHANGELOG.md" $WORK/upg-refuse.log
grep -q "Upgrade notes" $WORK/upg-refuse.log
grep -q "srs-dd/tools/srs_cli/read/check.py" $WORK/upg-refuse.log

# One line per entry: no bullet may run past the width the summary cuts to.
python3 - <<'PY2'
import os as _os
WORK = _os.environ.get("SRS_DD_WORK", "/tmp")
longest = max((len(l.rstrip()) for l in open(WORK + '/upg-refuse.log')
               if l.startswith('  + ') or l.startswith('  ~ ')), default=0)
assert longest <= 82, 'a what-is-new entry spans %d columns' % longest
PY2

# A terminal with somebody at it, answering no: nothing is written and the
# run ends on 0. This is the branch --yes skips, and no case above reaches
# it — the question is asked only where there is a terminal to read from,
# which a redirected run has not got.
rc=0; python3 tests/upgrade-ask.py n $WORK/srs-upg "$FRAMEWORK" \
    > $WORK/upg-no.log 2>&1 || rc=$?
test "$rc" -eq 0
grep -q "Nothing was written" $WORK/upg-no.log
find $WORK/srs-upg -type f | sort | xargs cksum > $WORK/upg-after.sum
diff $WORK/upg-before.sum $WORK/upg-after.sum

# With --yes it applies, and the tooling is current afterwards.
python3 $WORK/srs-upg/srs-dd/spec upgrade --from "$FRAMEWORK" --yes \
    > $WORK/upg-apply.log 2>&1 </dev/null
grep -q "refreshed:" $WORK/upg-apply.log
# The number lives in srs_cli/read/parse.py; the checker only re-exports it, so its
# own __version__ line is the same in every release and proves nothing.
current=$(grep -m1 '^__version__' srs-dd/tools/srs_cli/read/parse.py)
grep -q "^$current" $WORK/srs-upg/srs-dd/tools/srs_cli/read/parse.py \
    || { echo "FAIL FR-INIT-120 — the upgrade did not bring the parser to this version"; exit 1; }
(cd $WORK/srs-upg && srs-dd/spec check --strict --no-write) >/dev/null

# The same terminal answering yes: the question is read rather than ignored,
# and the upgrade goes through. The target is current by now, so this is a
# refresh and the assertion is that it ran at all.
rc=0; python3 tests/upgrade-ask.py y $WORK/srs-upg "$FRAMEWORK" \
    > $WORK/upg-yes.log 2>&1 || rc=$?
test "$rc" -eq 0
grep -q "refreshed:" $WORK/upg-yes.log
absent "Nothing was written" $WORK/upg-yes.log

# A path that is not a framework clone is refused before anything happens.
rc=0; python3 $WORK/srs-upg/srs-dd/spec upgrade --from "$WORK" --yes \
    > $WORK/upg-bad.log 2>&1 </dev/null || rc=$?
test "$rc" -eq 2
grep -q "not a framework clone" $WORK/upg-bad.log

# --ref and --from contradict each other; saying so beats ignoring one.
rc=0; python3 $WORK/srs-upg/srs-dd/spec upgrade --from "$FRAMEWORK" --ref v0.0.0 \
    --yes > $WORK/upg-both.log 2>&1 </dev/null || rc=$?
test "$rc" -eq 2
grep -q "drop one of them" $WORK/upg-both.log

# Run inside the framework repository, it refuses: that one upgrades with git.
rc=0; python3 srs-dd/spec upgrade --yes > $WORK/upg-self.log 2>&1 </dev/null || rc=$?
test "$rc" -eq 2
grep -q "framework repository itself" $WORK/upg-self.log

# The newest changelog section is what the next upgrade will summarize, and
# the summary shows one sentence per entry. An entry whose first sentence
# does not fit reaches the reader cut in half — the format contract in
# CHANGELOG.md asks for self-contained ones, and this is what enforces it.
python3 - <<'PY2'
import sys, importlib.util
sys.dont_write_bytecode = True
sys.path.insert(0, 'tools'); sys.path.insert(0, 'srs-dd/tools')
spec = importlib.util.spec_from_file_location('srs_init', 'tools/srs_init.py')
init = importlib.util.module_from_spec(spec)
spec.loader.exec_module(init)
sections = init.changelog_sections(('Added', 'Changed'))
newest = max(sections, key=init.version_tuple)
cut = [init.one_line(b) for h in ('Added', 'Changed')
       for b in init.bullets(sections[newest].get(h, []))
       if init.one_line(b).endswith('…')]
assert not cut, ('%s: first sentence does not fit the upgrade summary: %s'
                 % (newest, cut))
PY2

# The fallback address lives in two files that cannot import each other —
# the shipped upgrade and the framework-only installer. A silent drift
# between them would send every future project to the wrong place.
python3 - <<'PY'
import re
def const(path, name):
    text = open(path, encoding='utf-8').read()
    return re.search(r'^%s = "([^"]+)"' % name, text, re.M).group(1)
a = const('srs-dd/tools/srs_cli/ops/upgrade.py', 'DEFAULT_URL')
b = const('tools/srs_init.py', 'DEFAULT_FRAMEWORK_URL')
assert a == b, 'fallback framework address differs: %s vs %s' % (a, b)
PY

# srs-end: FR-CI-090
# --- verifies: FR-GND-290 — a project adds the register with the command it
# --- has. Reaching for the framework's own installer is the thing this tool
# --- exists to spare anyone from, so a flag it does not forward is a
# --- register most projects would never add.
GU=$WORK/srs-upgrade-grounds
rm -rf "$GU"
python3 tools/srs_init.py "$GU" --defaults --areas APP --ci none \
    --grounds no > /dev/null 2>&1
[ -e "$GU/grounds" ] && { echo "FAIL — the fixture target already has a"
                          echo "register, so the next assertion proves nothing"
                          exit 1; }
# --- verifies: FR-SKILL-970 — the region of the project's guide moves with
# --- the layer in both directions: it names no operation of a layer the
# --- project has not got, and the run that adds one puts its line back.
if grep -q 'srs-dd/spec grounds' "$GU/AGENTS.md"; then
    echo "FAIL FR-SKILL-970 — the guide named the register's operation before the project had it"
    exit 1
fi
( cd "$GU" && python3 srs-dd/spec upgrade --yes --from "$FRAMEWORK" \
    --grounds yes --period month ) > $WORK/upgrade-grounds.log 2>&1 \
    || { echo "FAIL FR-GND-290 — the target's own upgrade refused --grounds"
         tail -5 $WORK/upgrade-grounds.log; exit 1; }
[ -f "$GU/grounds/grounds-config.json" ] \
    || { echo "FAIL FR-GND-290 — --grounds yes did not add the register"
         tail -5 $WORK/upgrade-grounds.log; exit 1; }
# The register's operation arrives with the register, since it travels with
# the layer rather than with the engine (FR-INIT-420).
[ -f "$GU/srs-dd/tools/srs_cli/ops/grounds.py" ] \
    || { echo "FAIL FR-GND-290 — the register arrived without the operation that reads it"; exit 1; }
( cd "$GU" && python3 srs-dd/spec grounds --no-write ) >/dev/null 2>&1 \
    || { echo "FAIL FR-GND-290 — the register's operation does not answer in the project that just took it"
         exit 1; }
grep -q 'srs-dd/spec grounds' "$GU/AGENTS.md" \
    || { echo "FAIL FR-SKILL-970 — the guide of a project that just took the register does not name it"
         exit 1; }
if grep -q '<!-- srs-dd:' "$GU/AGENTS.md"; then
    echo "FAIL FR-SKILL-970 — a mark of ours travelled into the project the upgrade refreshed"; exit 1
fi
# srs-end: FR-SKILL-970
# The register's one setting reaches the target through the command the
# target actually has, and not only through the framework's own installer.
grep -qF '"period": "month"' "$GU/grounds/grounds-config.json" \
    || { echo "FAIL FR-GND-480 — --period did not reach the new register"
         cat "$GU/grounds/grounds-config.json"; exit 1; }
# And a later upgrade leaves that answer alone. This is the whole reason
# the configuration is written rather than copied from the skeleton: a
# skeleton file would arrive with every refresh and reset the project's
# unit to the default without anyone asking.
( cd "$GU" && python3 srs-dd/spec upgrade --yes --from "$FRAMEWORK" ) \
    > $WORK/upgrade-grounds2.log 2>&1 \
    || { echo "FAIL — the second upgrade failed"
         tail -5 $WORK/upgrade-grounds2.log; exit 1; }
grep -qF '"period": "month"' "$GU/grounds/grounds-config.json" \
    || { echo "FAIL FR-GND-480 — an upgrade reset the register's period"
         cat "$GU/grounds/grounds-config.json"; exit 1; }

# srs-end: FR-GND-290
# --- verifies: FR-ARCH-130 — the same promise for the architecture layer,
# --- through the target's own upgrade command rather than the installer.
[ -e "$GU/arch" ] && { echo "FAIL — the fixture target already has a layer"
                       exit 1; }
( cd "$GU" && python3 srs-dd/spec upgrade --yes --from "$FRAMEWORK" ) \
    > $WORK/upgrade-noarch.log 2>&1 \
    || { echo "FAIL — the upgrade failed"; tail -5 $WORK/upgrade-noarch.log
         exit 1; }
[ -e "$GU/arch" ] && { echo "FAIL FR-ARCH-130 — an upgrade added the layer"
                       echo "to a project that never asked for it"; exit 1; }
( cd "$GU" && python3 srs-dd/spec upgrade --yes --from "$FRAMEWORK" --arch yes ) \
    > $WORK/upgrade-arch.log 2>&1 \
    || { echo "FAIL FR-ARCH-130 — the target's own upgrade refused --arch yes"
         tail -5 $WORK/upgrade-arch.log; exit 1; }
[ -f "$GU/arch/arch-config.json" ] \
    || { echo "FAIL FR-ARCH-130 — --arch yes did not add the layer"
         tail -5 $WORK/upgrade-arch.log; exit 1; }
# And the layer's two operations with it, for the same reason.
for f in arch.py arch_doc.py; do
    [ -f "$GU/srs-dd/tools/srs_cli/ops/$f" ] \
        || { echo "FAIL FR-ARCH-130 — the layer arrived without ops/$f"; exit 1; }
done

# What it fetched is removed afterwards, and until now nothing ran that
# path: every invocation above passes --from, and with --from the upgrade
# fetches nothing and has no temporary directory to remove, so the removal
# could go and this suite stayed green (FR-INIT-120).
#
# A `git` of our own, first on PATH, answers `clone` by copying the
# framework and hands everything else to the real one — no network and no
# new dependency. TMPDIR points at a directory this suite owns, so "what
# was fetched is gone" is a question about an empty directory rather than
# about the name mkdtemp happened to choose.
FETCH=$WORK/srs-upg-fetch
rm -rf "$FETCH"
mkdir -p "$FETCH/bin" "$FETCH/tmp"
REALGIT=$(command -v git)
cat > "$FETCH/bin/git" <<STUB
#!/usr/bin/env bash
if [ "\$1" = "clone" ]; then
    for last; do :; done
    mkdir -p "\$last"
    tar --exclude ./.git --exclude ./.srs-site --exclude ./public \\
        -cf - -C "$FRAMEWORK" . | tar -xf - -C "\$last"
    exit 0
fi
exec "$REALGIT" "\$@"
STUB
chmod +x "$FETCH/bin/git"
( cd $WORK/srs-upg && PATH="$FETCH/bin:$PATH" TMPDIR="$FETCH/tmp" \
    python3 srs-dd/spec upgrade --yes ) > $WORK/upg-fetch.log 2>&1 </dev/null \
    || { echo "FAIL FR-INIT-120 — the upgrade that fetches its framework failed"
         tail -5 $WORK/upg-fetch.log; exit 1; }
grep -q "^Fetching " $WORK/upg-fetch.log \
    || { echo "FAIL FR-INIT-120 — it never took the fetch path, so the"
         echo "removal below proves nothing"; exit 1; }
test -z "$(ls -A "$FETCH/tmp")" \
    || { echo "FAIL FR-INIT-120 — what it fetched is still on disk:"
         ls -A "$FETCH/tmp"; exit 1; }
rm -rf "$FETCH"

echo "upgrade-smoke: a target adds the grounds register with its own command"
# srs-end: FR-ARCH-130
