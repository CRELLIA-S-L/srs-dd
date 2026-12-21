# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The gate: what the pre-commit hook and the pipeline run.

    srs-dd/spec gate            check, regenerate, compare
    srs-dd/spec gate --staged   the same, then the register's report on what
                                the commit touches
    srs-dd/spec gate --strict   warnings fail the checkers too

The specification's checker runs, and where the project keeps them the grounds
register's and the architecture layer's, each regenerating the file it writes.
A layer's checker is a module of the engine this project may not carry, so it
is asked for rather than imported.
Every file is regenerated before any is compared, and the gate fails naming
every one that differs from what git holds for it, or that git does not hold
at all. In a pipeline what git holds is the commit; in the hook it is what is
staged — one comparison serves both.

Exit codes: 0 passed · 1 a checker failed or a generated file is stale ·
2 could not run, or a checker could not.
"""

from __future__ import annotations

import argparse

from srs_cli.base.surface import REFUSED, Answer, operation
from srs_cli.ops.base import SHIPPED, Repository, Voice
from srs_cli.read import check

SAYS = Voice("gate")


class Generated:
    """One file a checker regenerates, and the checker that writes it.

    A class rather than a triple, because the three of them differ in a way a
    position cannot say: the specification's checker travels with the engine
    whatever a project keeps, and a layer's is a module of the engine this
    project may not have at all (ADR-0093).
    """

    def __init__(
        self, written: str, *, config: str | None = None, layer: str | None = None, reading: str | None = None
    ) -> None:
        """The file, the configuration its layer may carry, and which module writes it."""
        self.written = written
        self.config = config
        self.layer = layer
        self.reading = reading

    def __repr__(self) -> str:
        """The file, which is what the gate names when it is stale."""
        return f"Generated({self.written})"

    def declared(self, repository: Repository) -> bool:
        """Whether the layer that writes that file carries a configuration of its own."""
        return self.config is not None and repository.path.joinpath(self.config).is_file()

    # implements: FR-CI-290
    def kept(self, repository: Repository) -> bool:
        """Whether this project keeps what writes that file.

        A layer is kept where its configuration says so, and where its
        directory stands and the engine carries its checker: a directory of
        that name in a project carrying no such checker is the project's own.
        """
        if self.layer is None or self.declared(repository):
            return True
        module = SHIPPED.layer(self.layer)
        return module is not None and module.kept(repository.path)

    # srs-end: FR-CI-290

    def report(self, repository: Repository, *, strict: bool) -> tuple[str, str, int] | None:
        """What that checker said, or nothing where the project keeps the layer and not its checker.

        The repository is the run's own: the specification's checker reads
        the baseline tags through one, and the gate has it already. A layer's
        module is asked for rather than imported at the top, because this
        plugin is one every project has and a layer's module is not
        (ADR-0094).
        """
        if self.layer is None:
            return check.Checker(repository).report(strict=strict)
        module = SHIPPED.layer(self.layer)
        return None if module is None else getattr(module, self.reading)().report(strict=strict)


# implements: FR-CI-180
# Every file a checker of this project regenerates. What the shipped
# .gitattributes has to pin to LF.
GENERATED = (
    Generated("specs/90-traceability.md"),
    Generated("grounds/90-dashboard.md", config="grounds/grounds-config.json", layer="grounds", reading="Grounds"),
    Generated("arch/90-map.md", config="arch/arch-config.json", layer="arch", reading="Arch"),
)
# srs-end: FR-CI-180


class Gate:
    """One run of the gate: what the checkers said, what is stale, and the verdict."""

    text: list[str]
    aside: list[str]

    def __init__(self, *, staged: bool = False, strict: bool = False) -> None:
        """A run comparing against the index or against the commit, strict or not."""
        self.staged = staged
        self.strict = strict
        self.repository = Repository()
        self.text = []
        self.aside = []

    def answer(self) -> Answer:
        """The whole of what this run said, and the number the commit's verdict is."""
        if not self.repository.is_a_repository():
            return SAYS.refuses(
                "this is not a git repository, and the gate compares what the checkers write with what git holds."
            )
        code = self.run()
        if code == 0 and self.staged:
            self.staked()
        return Answer(text="\n".join(self.text).rstrip("\n"), aside="\n".join(self.aside).rstrip("\n"), severity=code)

    def said(self, report: tuple[str, str, int]) -> int:
        """A checker's report, each part kept where that part has always gone."""
        text, aside, code = report
        if aside:
            self.aside.append(aside)
        if text:
            self.text.append(text)
        return code

    # implements: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300
    def run(self) -> int:
        """Every checker the project keeps, then every file they wrote.

        A checker that fails stops the gate with its own exit code, because
        what it found is what has to be read first.
        """
        compared = []
        for generated in GENERATED:
            if not generated.kept(self.repository):
                continue
            report = generated.report(self.repository, strict=self.strict)
            if report is None:
                self.aside.append(
                    f"{SAYS.named}: {generated.config} says this project keeps that layer and its checker "
                    "is not installed — refresh the tooling."
                )
                return REFUSED
            self.undeclared(generated)
            code = self.said(report)
            if code != 0:
                return code
            compared.append(generated.written)
        return self.compare(compared)

    # implements: FR-CI-290
    def undeclared(self, generated: Generated) -> None:
        """Say that a layer is kept and its configuration is missing, which fails nothing."""
        if generated.layer is None or generated.declared(self.repository):
            return
        self.aside.append(
            f"{SAYS.named}: {generated.layer}/ is kept and {generated.config} is missing — "
            "the layer is checked on the format's own fallbacks; write the file to say so on purpose."
        )

    # srs-end: FR-CI-290

    def compare(self, written: list[str]) -> int:
        """Whether git holds what the checkers just wrote, naming every file it does not."""
        found = [path for path in written if self.stale(path)]
        for path in found:
            # A pipeline's log is read after the fact, and the difference is
            # what says whether the file is stale or the checker changed.
            if not self.staged:
                self.text.append(self.repository.difference(path))
            self.aside.append(
                f"{SAYS.named}: {path} was regenerated and differs from what git holds — stage it and commit again."
            )
        return 1 if found else 0

    def stale(self, path: str) -> bool:
        """Whether git holds something other than what was just written.

        Nothing at all, or a copy differing from the index — which in a fresh
        checkout is the commit.
        """
        if not self.repository.holds(path):
            return True
        return self.repository.differs(path)

    # srs-end: FR-CI-010, FR-CI-020, FR-GND-370, FR-GND-570, FR-ARCH-170, FR-ARCH-300

    # implements: FR-GND-310
    def staked(self) -> None:
        """What the requirements this commit touches are standing on.

        A report, never a verdict: a refuted hypothesis may be what the
        committer is repairing. Every staged file counts.
        """
        module = SHIPPED.layer("grounds")
        if module is None or not module.kept(self.repository.path):
            return
        paths = self.repository.staged()
        if paths:
            self.said(module.Grounds().staked(paths))

    # srs-end: FR-GND-310


# implements: FR-DB-020, FR-DB-040
# The operation a hook and a pipeline run, and the one whose answer is a
# verdict: everything the checkers said belongs to it, which is why they are
# asked for their reports rather than run where they would write past it.
@operation
class GateOperation:
    """Run the checkers and compare every generated file with what git holds."""

    name = "gate"

    @classmethod
    def arguments(cls, parser: argparse.ArgumentParser) -> None:
        """What is compared, and what a warning is worth."""
        parser.add_argument("--staged", action="store_true", help="and what the staged files are staked on")
        parser.add_argument("--strict", action="store_true", help="a warning fails the checkers too")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Run the gate and answer with the whole of what it and the checkers said."""
        return Gate(staged=args.staged, strict=args.strict).answer()


# srs-end: FR-DB-020, FR-DB-040
