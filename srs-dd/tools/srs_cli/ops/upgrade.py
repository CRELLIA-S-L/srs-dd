# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The framework in this project, brought to a newer release.

    srs-dd/spec upgrade                   show the change, then ask
    srs-dd/spec upgrade --yes             apply without asking
    srs-dd/spec upgrade --ref v1.2.0      pin a release
    srs-dd/spec upgrade --from ../srs-dd  use a clone you already have
    srs-dd/spec upgrade --grounds yes     add the grounds register
    srs-dd/spec upgrade --arch yes        add the architecture layer

It fetches the framework this project was installed from, runs that
framework's installer against this project, and removes what it fetched.
Nothing is written before the version transition, the upgrade notes and the
file list have been shown. This is the one operation that puts something in
front of the person before its answer exists, and it does so through the
engine's writing, which is also what settles whether there is a terminal to
ask at (ADR-0095).

Where the framework lives is read from `framework_url` in
`specs/srs-config.json`; a project installed before that field existed falls
back to the address below. Beside Python, only `git` is needed.

Exit codes follow the command's: 0 upgraded · 1 the installer reported ·
2 refused before anything was written, or rolled back.
"""

# file implements: FR-INIT-120, FR-INIT-130, FR-INIT-440

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from srs_cli.base.output import Output
from srs_cli.base.surface import Answer, operation, severity
from srs_cli.ops.base import SHIPPED, Voice

SAYS = Voice("upgrade")

# Where the framework is fetched from when the project's configuration names
# nowhere: installed before the field existed, or made by hand.
DEFAULT_URL = "https://github.com/CRELLIA-S-L/srs-dd.git"

# implements: FR-GND-290, FR-GND-480, FR-ARCH-130
# What this call hands the installer, beside `--defaults`: the flag the
# installer spells, and the attribute the parsed call carries it under.
# Asking has to be possible with the command a project has; otherwise adding
# a layer needs the framework clone this operation exists to spare anyone.
FORWARDED = (("--grounds", "grounds"), ("--period", "period"), ("--arch", "arch"))
# srs-end: FR-GND-290, FR-GND-480, FR-ARCH-130


class Framework:
    """The clone this upgrade runs out of: one the caller has, or one fetched for the run."""

    path: Path | None
    temporary: Path | None

    def __init__(self, source: str | None, ref: str | None) -> None:
        """A clone at that path, or one to fetch at that revision."""
        self.source = source
        self.ref = ref
        self.path = None
        self.temporary = None

    @staticmethod
    def installer_of(clone: Path) -> Path:
        """The installer inside a framework clone, which is what makes it one."""
        return clone / "tools" / "srs_init.py"

    @staticmethod
    def url() -> str:
        """Where this project was installed from, or the address to fall back on."""
        try:
            with (SHIPPED.project / "specs" / "srs-config.json").open(encoding="utf-8") as handle:
                named = json.load(handle).get("framework_url", "")
        except (OSError, ValueError):
            named = ""
        return named or DEFAULT_URL

    def reach(self) -> Answer | None:
        """Put a clone in `path`, fetching one where none was handed over; the reason it could not, otherwise."""
        if self.source is None:
            return self.fetch()
        clone = Path(self.source).resolve()
        if not self.installer_of(clone).exists():
            return SAYS.refuses(f"{clone} is not a framework clone: no tools/srs_init.py")
        self.path = clone
        return None

    def fetch(self) -> Answer | None:
        """Clone the framework beside this project, shallow and at one revision."""
        if not shutil.which("git"):
            return SAYS.refuses(
                "git not found, and it is how the framework is fetched; or point at a clone with --from"
            )
        url = self.url()
        self.temporary = Path(tempfile.mkdtemp(prefix="srs-dd-"))
        self.path = self.temporary / "srs-dd"
        call = ["git", "clone", "--quiet", "--depth", "1"]
        if self.ref:
            call += ["--branch", self.ref]
        call += [url, str(self.path)]
        Output().say(f"Fetching {url}{f' at {self.ref}' if self.ref else ''}")
        if self.ran(call) != 0:
            self.discard()
            return SAYS.refuses(f"could not fetch {url}")
        return None

    def install(self, extra: list[str]) -> int:
        """Run this framework's installer against this project, the terminal its own."""
        installer = self.installer_of(self.path) if self.path is not None else Path()
        return self.ran([sys.executable, str(installer), str(SHIPPED.project), "--defaults", *extra])

    @staticmethod
    def ran(call: list[str]) -> int:
        """One child of this process, writing where the person is already looking.

        Nothing is captured: both programs this runs write what the person
        has to read before answering, and a question put into a buffer
        nobody is reading is a run that hangs with an empty screen.
        """
        return subprocess.run(call, check=False).returncode  # noqa: S603 — git and this interpreter, both by path

    def discard(self) -> None:
        """Remove what was fetched; a clone that was handed over is left where it is."""
        if self.temporary is not None:
            shutil.rmtree(self.temporary, ignore_errors=True)
            self.temporary = None


class Upgrading:
    """One upgrade: what it would change, what the person said to that, and what was written."""

    def __init__(self, args: argparse.Namespace) -> None:
        """A run of the call as it was parsed."""
        self.yes = args.yes
        self.framework = Framework(args.source, args.ref)
        self.extra: list[str] = []
        for flag, attribute in FORWARDED:
            value = getattr(args, attribute)
            if value:
                self.extra += [flag, value]

    def refusal(self) -> Answer | None:
        """The first reason this project cannot be upgraded, settled before anything is written."""
        if not (SHIPPED.project / "specs").is_dir():
            return SAYS.refuses("no specs/ beside srs-dd/ — run this from inside a project SRS-DD is installed in")
        if (SHIPPED.project / "skeleton").is_dir() and self.framework.installer_of(SHIPPED.project).exists():
            return SAYS.refuses("this looks like the framework repository itself, which upgrades with `git pull`")
        if self.framework.source and self.framework.ref:
            return SAYS.refuses("--ref decides what to fetch, and --from fetches nothing; drop one of them")
        return None

    def answer(self) -> Answer:
        """The upgrade, after it has been shown and agreed to, or the reason there was none."""
        refusal = self.refusal() or self.framework.reach()
        if refusal is not None:
            return refusal
        try:
            return self.shown()
        finally:
            self.framework.discard()

    def shown(self) -> Answer:
        """Show what would change, ask, and write it where the answer was yes."""
        code = self.framework.install([*self.extra, "--dry-run"])
        if code != 0:
            return SAYS.refuses("the framework's installer refused; nothing was written", severity(code))
        declined = self.declined()
        if declined is not None:
            return declined
        written = severity(self.framework.install(self.extra))
        # Everything the installer said went to the terminal it was handed,
        # so what is left to answer with is the number it ended on and where
        # the words that go with that number already are.
        return Answer(data={"severity": written, "written": "terminal"}, severity=written)

    # implements: FR-INIT-440
    def declined(self) -> Answer | None:
        """The answer to end on where the upgrade may not go ahead, and nothing where it may.

        A run with nobody to ask is a refusal and not a no: the person never
        saw the question, and `--yes` is how a pipeline says yes in advance.
        The writing answers nothing where there is no terminal to read from,
        so that case arrives here as no answer rather than as a wait.
        """
        if self.yes:
            return None
        answer = Output().ask("\nApply this upgrade? [y/N] ")
        if answer is None:
            return SAYS.refuses("nothing was written. Re-run with --yes to apply this without a terminal to confirm at")
        if answer.strip().lower() not in ("y", "yes"):
            return Answer(text="Nothing was written.")
        return None

    # srs-end: FR-INIT-440


# implements: FR-DB-020, FR-DB-040
# The one operation that asks: it shows the version transition, the
# upgrade notes and the file list, and only then asks. Both of the programs
# it runs are handed the terminal, so the answer carries the number the
# upgrade ended on and says where the words that go with it were written.
@operation
class Upgrade:
    """Upgrade the framework in this project, after it has shown what would change."""

    name = "upgrade"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """What to fetch, where from, and which optional layers to arrive with."""
        parser.add_argument("--yes", action="store_true", help="apply without asking")
        parser.add_argument("--ref", metavar="REF", help="the branch or tag to fetch, e.g. v1.2.0")
        parser.add_argument("--from", dest="source", metavar="PATH", help="use a framework clone you already have")
        # implements: FR-GND-290, FR-GND-480
        parser.add_argument(
            "--period",
            choices=("month", "quarter", "year"),
            help="with --grounds yes: the unit the register's dashboard counts arrivals in",
        )
        parser.add_argument("--grounds", choices=("yes", "no"), help="add the grounds register, or say no")
        # srs-end: FR-GND-290, FR-GND-480
        # implements: FR-ARCH-130
        parser.add_argument("--arch", choices=("yes", "no"), help="add the architecture layer, or say no")
        # srs-end: FR-ARCH-130

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Show what the upgrade would change, ask, and apply it."""
        return Upgrading(args).answer()


# srs-end: FR-DB-020, FR-DB-040
