# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What the specification is divided into, how much each part holds, and how a part is declared."""

from __future__ import annotations

import argparse
import json

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check, view

SAYS = Voice("areas")


# implements: FR-SPEC-150
# The declarations as the configuration holds them: the areas are one key of a
# file the project also keeps its lexicon, its roots and the price of every
# rule in, so a write edits that key and writes the rest of the file back as
# it was read.
class Declarations:
    """The areas a project declared, addressed by the name each is declared under."""

    def __init__(self, project: check.Project) -> None:
        """The project whose configuration a declaration is written into."""
        self.project = project

    def __repr__(self) -> str:
        """The project, so a failure in a lab says whose declarations were read."""
        return f"Declarations({self.project.root})"

    def _held(self) -> dict:
        """The configuration as the file holds it, or nothing where the project has written none yet.

        A project the installer never ran in has the file to write rather
        than to edit: the first declaration opens it, as the engine opens the
        first file of a type a project keeps none of.
        """
        config = self.project.config
        if not config.exists():
            return {}
        return json.loads(config.read_text(encoding="utf-8"))

    def add(self, name: str, said: str) -> Answer:
        """Declare that area with the sentence saying what it holds, or refuse the name.

        The whole configuration is read through the checker's own reading
        first: a file no reading can work with is answered as such rather
        than edited, and what comes back is the sentence every other reading
        of it would have raised.
        """
        check.Configuration.load(self.project)
        held = self._held()
        declared = held.get("areas", {})
        # implements: FR-SPEC-160
        # Before the file is opened for writing, and in the format's own
        # words: what an area may be named is declared once, where the
        # reading of a configuration refuses it, so this refusal and that
        # error are the same sentence.
        if name in declared:
            return SAYS.refuses(f"{name} is an area this project already declares")
        wrong = check.Area.refusal(name, {"description": said})
        if wrong is not None:
            return SAYS.refuses(wrong)
        # srs-end: FR-SPEC-160
        held["areas"] = {**declared, name: {"description": said}}
        self.project.config.write_text(json.dumps(held, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # The area, not the file the declaration was written into: the caller
        # named the area and where a project keeps its settings is the
        # tooling's business.
        return Answer(text=f"{name} declared")


# srs-end: FR-SPEC-150


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a reading of `list`: the answer is one line
# per area with a count, and nothing in it is a requirement, so a listing's
# filters have nothing to narrow here. The write of a declaration is a flag
# on this one rather than an operation beside it, as the register and the
# architecture layer put their writes on their own nouns: an operation named
# `area` would stand one letter from this one, and the typo would print a
# list where a refusal was owed (ADR-0103).
@operation
class Areas:
    """Print the areas this project is divided into, or declare one."""

    name = "areas"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The area to declare, and the sentence saying what it holds."""
        parser_.add_argument("--add", metavar="AREA", help="declare an area under that name, e.g. UI")
        parser_.add_argument("--description", metavar="TEXT", help="the sentence saying what that area holds")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Declare the area the call named, or print what the specification is divided into."""
        try:
            return cls._answer(args)
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))

    @classmethod
    def _answer(cls, args: argparse.Namespace) -> Answer:
        """The declaration where the call carried one, the reading otherwise."""
        if args.add is None:
            if args.description is not None:
                return SAYS.refuses("--description says what an area holds and goes with --add")
            return view.answered(cls.shown)
        if args.description is None:
            return SAYS.refuses(f"--add {args.add} needs --description, the sentence saying what that area holds")
        return Declarations(check.HERE).add(args.add, args.description)

    @staticmethod
    def shown(terminal: view.Terminal) -> None:
        """A problem in the specification first, as every terminal reading says it, then the areas."""
        terminal.problems()
        terminal.areas()


# srs-end: FR-DB-020, FR-DB-040
