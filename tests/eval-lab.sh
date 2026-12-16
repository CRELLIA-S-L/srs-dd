#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Every measurement starts the instance in a copy of the project and writes
# into nothing else. A client on the path that writes where it stands and says
# where that was is the whole instrument: the repository must come out as it
# went in, and the directory the run stood in must have been a copy of this
# project rather than this project.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
HERE=$(pwd)

# file verifies: FR-SKILL-1050, CON-SKILL-010

# The client the three measurements call. It writes where it is started, which
# is the act this suite is about, and reports that place and whether the
# project was there with it. It ends in a refusal: what the tool makes of the
# answer is another requirement's, and a stub that satisfied three parsers
# would be a second implementation of all three.
STUB=$WORK/eval-lab-bin
rm -rf "$STUB"; mkdir -p "$STUB"
cat > "$STUB/claude" <<'SH'
#!/usr/bin/env bash
if [ -f specs/srs-config.json ]; then held=carries-the-project; else held=not-the-project; fi
printf '%s %s\n' "$(pwd)" "$held" >> "$SRS_EVAL_PROBE"
printf 'a run wrote this\n' > ./written-by-the-run.txt
exit 1
SH
chmod +x "$STUB/claude"

# One item each, so a measurement makes one run: the whole set is minutes and
# this asks one question of it.
printf 'Name what FR-CHK-050 obliges.\n' > "$WORK/eval-lab-one.txt"

measured() {
    local name=$1; shift
    local probe=$WORK/eval-lab-where
    : > "$probe"
    rm -f "$HERE/written-by-the-run.txt"
    ( cd "$HERE" && PATH="$STUB:$PATH" SRS_EVAL_PROBE="$probe" "$@" ) > "$WORK/eval-lab-$name.log" 2>&1 || true
    if [ ! -s "$probe" ]; then
        echo "FAIL FR-SKILL-1050 — $name started no run at all"; cat "$WORK/eval-lab-$name.log"; exit 1
    fi
    local where held
    where=$(head -1 "$probe" | cut -d' ' -f1)
    held=$(head -1 "$probe" | cut -d' ' -f2)
    if [ "$where" = "$HERE" ]; then
        echo "FAIL FR-SKILL-1050 — $name started the run in this project: $where"; exit 1
    fi
    if [ "$held" != "carries-the-project" ]; then
        echo "FAIL FR-SKILL-1050 — $name started the run somewhere that is no copy of the project: $where"; exit 1
    fi
    if [ -e "$HERE/written-by-the-run.txt" ]; then
        rm -f "$HERE/written-by-the-run.txt"
        echo "FAIL CON-SKILL-010 — $name let the run write into this project"; exit 1
    fi
    echo "eval-lab: $name runs in a copy of the project and writes nothing here"
}

measured proc-eval python3 tools/srs_proc_eval.py --only srs-check --runs 1
measured cite-eval python3 tools/srs_cite_eval.py --questions "$WORK/eval-lab-one.txt"
measured report-eval python3 tools/srs_report_eval.py --tasks "$WORK/eval-lab-one.txt"

rm -rf "$STUB"
echo "eval-lab: all three measurements run in a copy and leave this project as it was"
