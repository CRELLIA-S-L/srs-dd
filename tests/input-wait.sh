#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# What an operation does with the stream it takes its record on: a stream
# nobody writes to is waited on for a bounded time and then refused, with
# nothing written; a stream that carries the record is read whole however
# long it takes to arrive, since a writer that has written is one whose pace
# is its own; a terminal is told what is being read from it and waited on
# without a limit; and the two streams that answered with a traceback before
# — none at all, and bytes that are no text — are refused in words of their
# own.
#
# The cases that need a stream nobody will close are run from python: a pipe
# held open by a process that writes nothing is what hung a run of this
# project's own checks for nineteen hours, and a shell cannot open one
# without waiting on it itself.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."
WORK=${SRS_DD_WORK:-/tmp}
. tools/test_lib.sh
LAB=$WORK/srs-input-wait
rm -rf "$LAB"
python3 tools/srs_init.py "$LAB" --defaults --areas CORE --grounds no --arch no --ci none >/dev/null

# verifies: IF-DB-040, IF-DB-050, IF-DB-060
python3 - "$LAB" <<'PY'
import os
import pty
import subprocess
import sys
import threading
import time

LAB = sys.argv[1]
SPEC = os.path.join(LAB, "srs-dd", "spec")
BLOCK = """A requirement written by a check

```yaml
status: deferred
verification: T
code: []
tests: []
created: 2026-12-08
```

The system **shall** hold what a check wrote.
"""
failures = []


def fail(text, said=""):
    failures.append(f"FAIL {text}" + (f"\n{said.strip()}" if said.strip() else ""))


def held():
    """How many requirements the lab holds, so a refusal can be shown to have written nothing."""
    done = subprocess.run([SPEC, "summary"], cwd=LAB, capture_output=True, text=True, check=False)
    return done.stdout


def ran(stdin, wait=None, patience=30, env=None):
    """The operation that takes a record on the standard input, with that stream."""
    environment = {**os.environ, "SRS_DD_INPUT_WAIT": wait} if wait else {**os.environ}
    environment.update(env or {})
    began = time.monotonic()
    try:
        done = subprocess.run(
            [SPEC, "new", "--area", "CORE", "--type", "FR"],
            cwd=LAB,
            stdin=stdin,
            capture_output=True,
            text=True,
            timeout=patience,
            env=environment,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "", f"the call was still waiting after {patience}s", time.monotonic() - began
    return done.returncode, done.stdout, done.stderr, time.monotonic() - began


# A stream nobody writes to and nobody closes: the call is refused once the
# time it waits has passed, and the specification is left as it was.
before = held()
read, write = os.pipe()
code, out, err, took = ran(read, wait="0.4")
os.close(read)
os.close(write)
if code != 2:
    fail("IF-DB-040 — a stream nobody wrote to was not refused", f"rc={code} {out} {err}")
elif "standard input" not in err:
    fail("IF-DB-040 — the refusal does not name the stream it waited on", err)
elif took > 10:
    fail(f"IF-DB-040 — the refusal took {took:.1f}s, which is the wait nobody asked for", err)
if held() != before:
    fail("IF-DB-040 — a refused call wrote into the specification")

# The ordinary call: the record is already in the stream and the stream is
# closed. Nothing about the wait may reach it.
read, write = os.pipe()
os.write(write, BLOCK.encode())
os.close(write)
code, out, err, took = ran(read, wait="0.4")
os.close(read)
if code != 0 or "written" not in out:
    fail("IF-DB-040 — a record in a closed stream was not written", f"rc={code} {out} {err}")

# A writer that has written is one whose pace is its own: the first character
# arrives at once and the rest a second after the wait has passed.
read, write = os.pipe()


def trickling(handle, text, pause):
    def writing():
        for line in text.split("\n"):
            try:
                os.write(handle, (line + "\n").encode())
            except OSError:
                return
            time.sleep(pause)
        os.close(handle)

    threading.Thread(target=writing, daemon=True).start()


trickling(write, BLOCK, 0.08)
code, out, err, took = ran(read, wait="0.4")
os.close(read)
if code != 0 or "written" not in out:
    fail("IF-DB-040 — a record that took longer than the wait to arrive was refused", f"rc={code} {out} {err}")

# A wait that is no number of seconds is the environment's mistake and is said
# rather than silently replaced with the one the engine carries.
read, write = os.pipe()
os.write(write, BLOCK.encode())
os.close(write)
code, out, err, took = ran(read, wait="soon")
os.close(read)
if code != 2 or "SRS_DD_INPUT_WAIT" not in err:
    fail("IF-DB-060 — a wait that is no number of seconds was not said", f"rc={code} {out} {err}")

# A terminal is told what is being read from it, before it is read, and is
# waited on past any limit a pipe would have been refused at.
primary, secondary = pty.openpty()


def typing(handle, text, after):
    def writing():
        time.sleep(after)
        os.write(handle, text.encode())
        time.sleep(0.2)
        os.write(handle, b"\x04")

    threading.Thread(target=writing, daemon=True).start()


typing(primary, BLOCK, 1.2)
code, out, err, took = ran(secondary, wait="0.4", patience=30)
os.close(secondary)
os.close(primary)
if code != 0 or "written" not in out:
    fail("IF-DB-050 — a record typed at a terminal after the wait was not written", f"rc={code} {out} {err}")
elif "standard input" not in err:
    fail("IF-DB-050 — a terminal was not told what is being read from it", err)

# No standard input at all, which answered with a traceback before. Closed
# through a shell rather than by handing the call None, which hands a child
# the stream of whoever started it and proves nothing.
done = subprocess.run(
    ["sh", "-c", 'exec "$1" new --area CORE --type FR 0<&-', "sh", SPEC],
    cwd=LAB,
    capture_output=True,
    text=True,
    timeout=20,
    env={**os.environ, "SRS_DD_INPUT_WAIT": "0.4"},
    check=False,
)
code, out, err = done.returncode, done.stdout, done.stderr
if code != 2:
    fail("IF-DB-060 — a call with no standard input was not refused", f"rc={code} {out} {err}")
elif "Traceback" in err:
    fail("IF-DB-060 — a call with no standard input answered with a traceback", err)

# Bytes that are no text, which answered with a traceback before.
read, write = os.pipe()
os.write(write, b"A \xd0 record.\n")
os.close(write)
code, out, err, took = ran(read, wait="0.4")
os.close(read)
if code != 2:
    fail("IF-DB-060 — a record of bytes that are no text was not refused", f"rc={code} {out} {err}")
elif "Traceback" in err:
    fail("IF-DB-060 — a record of bytes that are no text answered with a traceback", err)

# A stream that was closed with nothing in it keeps the refusal it had.
with open(os.devnull) as nothing:
    code, out, err, took = ran(nothing, wait="0.4")
if code != 2 or "standard input" not in err:
    fail("IF-DB-040 — an empty stream lost the refusal it already had", f"rc={code} {out} {err}")

if failures:
    print("\n".join(failures))
    raise SystemExit(1)
PY
# srs-end: IF-DB-040, IF-DB-050, IF-DB-060

rm -rf "$LAB"
echo "input-wait: a stream nobody writes to is refused, one that carries the record is read at its own pace, a terminal is told, and the two unreadable streams are refused rather than crashed"
