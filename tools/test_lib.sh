# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Assertions the suites share, sourced rather than run — hence no shebang
# and no execute bit: there is nothing here to start.
#
# file implements: FR-CI-080
#
# Not a suite: tools/ci_selftest.sh runs tests/*.sh, and this lives here so
# that it is neither run as one nor mistaken for one. Sourced as
# `. tools/test_lib.sh`, after the suite has already cd'd to the repository
# root — a path computed from `$0` breaks when a suite is started from
# inside tests/, because the cd has moved by then and `$0` has not.

# absent <pattern> <file> — the assertion `! grep` cannot make. POSIX
# exempts a command negated with `!` from `set -e`, so `! grep -q X f`
# walks past whether X is there or not; ten checks in these suites were
# written that way and none of them could report. `--` because a pattern
# beginning with a dash would otherwise be read as a flag, and grep would
# then wait on stdin — a suite that hangs rather than one that fails.
absent() {
    if grep -q -- "$1" "$2"; then
        echo "FAIL: $2 still contains: $1" >&2
        exit 1
    fi
}

# engine_into <a target's srs-dd/tools directory> — the engine's package, which
# every tool reads a record's shape through, so a lab holding a tool holds what
# that tool imports. Copied whole: the package's own module imports the command,
# so half of it does not import at all. Bytecode left behind by a run in this
# repository is not part of it and does not travel.
engine_into() {
    mkdir -p "$1"
    cp -R srs-dd/tools/srs_cli "$1/"
    rm -rf "$1/srs_cli/__pycache__"
}

# command_into <a target's srs-dd directory> — the executable a lab calls an
# operation through, where the tool it used to call by path is a module of the
# package now. The package goes in separately: a lab that holds a tool and
# never calls an operation needs what that tool imports and nothing more.
command_into() {
    mkdir -p "$1"
    cp srs-dd/spec "$1/"
}
