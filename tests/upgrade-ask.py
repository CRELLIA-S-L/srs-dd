# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# Not a suite: tests/upgrade-smoke.sh runs this, and tools/ci_selftest.sh runs
# tests/*.sh, so a helper in Python is neither run as one nor mistaken for one.
#
# file verifies: FR-INIT-130
#
# Runs the upgrade at a pty and answers its question, so that the branch
# `--yes` skips is exercised: the engine asks only where there is a terminal
# to read from, which no redirected run of this suite has.
import os
import pty
import subprocess
import sys
import threading

answer, project, framework = sys.argv[1], sys.argv[2], sys.argv[3]
master, slave = pty.openpty()
proc = subprocess.Popen(
    [sys.executable, os.path.join(project, "srs-dd", "spec"), "upgrade", "--from", framework],
    stdin=slave, stdout=slave, stderr=slave, close_fds=True)
os.close(slave)
held = []


def drain():
    while True:
        try:
            chunk = os.read(master, 4096)
        except OSError:
            return
        if not chunk:
            return
        held.append(chunk)


reader = threading.Thread(target=drain)
reader.start()
os.write(master, answer.encode() + b"\n")
code = proc.wait()
os.close(master)
reader.join(timeout=10)
sys.stdout.write(b"".join(held).decode("utf-8", "replace"))
sys.exit(code)
