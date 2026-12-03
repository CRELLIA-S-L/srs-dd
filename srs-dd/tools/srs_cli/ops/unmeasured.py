# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Take the recorded measurements of a requirement a suite asserts out of the verification document.

    srs-dd/spec unmeasured FR-CORE-020

Every row of that one requirement goes and every other row stays where it
stood. The table is only ever added to for the requirements it is for — a
measurement retaken is a row of its own and never a correction of the old
one, because the older row is what the newer is a change from — so this is
refused for every requirement that does not say it is verified by test: for
one verified by demonstration, inspection or analysis the rows are that
evidence, and one declaring no method at all is a record the checker errors on.

What it is for is the other case: a requirement whose conformance a suite
asserts, whose row establishes nothing and whose figure belongs in the
decision it settled. Those rows were written before anything refused them,
and clearing them by editing the document is the one thing this engine exists
not to ask of anybody.
"""

# file implements: FR-SPEC-330

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Voice
from srs_cli.read import check

SAYS = Voice("unmeasured")


class Cleared:
    """One call: the requirement named, and the rows of it the verification document holds."""

    def __init__(self, identifier: str) -> None:
        """The requirement whose measurements this call would take out."""
        self.identifier = identifier.strip()
        self.specification = check.Specification()
        self.project = self.specification.project
        self.lines: list[str] = []

    def __repr__(self) -> str:
        """The requirement, which is what the call addressed."""
        return f"Cleared({self.identifier})"

    def answer(self) -> Answer:
        """The rows taken out, or the reason nothing was."""
        document = self.project.verification
        wrong = self._refusal()
        if wrong is not None:
            return SAYS.refuses(wrong)
        self.lines = document.read_text(encoding="utf-8").split("\n")
        recorded = check.Recorded(self.lines)
        # The table, not its rows: one holding no row is still the table, and
        # this operation is what leaves one that way, so reading no rows as
        # no table would have it misdescribe the document it emptied.
        if recorded.head() is None:
            return SAYS.refuses(
                f"{document.name} holds no table of recorded measurements, and the words "
                "of its heading are the project's, not this engine's"
            )
        held = recorded.of(self.identifier)
        if not held:
            return SAYS.refuses(
                f"the recorded measurements hold no row for {self.identifier}, so there is nothing to take out"
            )
        taken = set(held)
        self.lines = [line for index, line in enumerate(self.lines) if index not in taken]
        document.write_text("\n".join(self.lines), encoding="utf-8")
        # implements: INV-SPEC-190
        # The requirement the rows were of, not the document they stood in,
        # as every other write of a specification answers.
        said = "one row" if len(held) == 1 else f"{len(held)} rows"
        return Answer(text=f"{self.identifier} unmeasured, {said} taken out")
        # srs-end: INV-SPEC-190

    def _refusal(self) -> str | None:
        """What is wrong with the call, in the order a reader would find it out."""
        document = self.project.verification
        if not document.is_file():
            return f"this project keeps no {document.name} — there is no table to take a row out of"
        if not self.specification.configuration.in_text.fullmatch(self.identifier):
            return (
                f"{self.identifier!r} is no identifier: a measurement is of one requirement, "
                "and one is <TYPE>-<AREA>-<NNN>"
            )
        addressed = Addressed(self.identifier, self.specification)
        if not addressed.find():
            return f"no record {self.identifier}: a measurement is of a requirement this specification holds"
        # The method, off the record the call resolved. A row of a
        # requirement verified by demonstration, inspection or analysis is
        # the evidence that requirement's conformance rests on, and the one
        # before it is what it was a change from; taking either out would
        # take the history of a measurement with it. A row of a requirement a
        # suite asserts rests on nothing, because the suite is what asserts
        # it, so nothing is lost by its going.
        if addressed.record is not None and not addressed.record.asserted:
            # Worded off what the record does not say rather than off the
            # three methods it might say instead: a record carrying no method
            # at all is one the checker errors on, and a refusal that told it
            # which of the three it was would be a sentence nobody could act
            # on. Which calls are refused is the same either way.
            return (
                f"{self.identifier} does not say it is verified by test, and a row of any other requirement "
                "is the evidence its conformance rests on: a measurement retaken is a row of its own rather "
                "than a correction of the old one, and this operation takes out the rows of a requirement a "
                "suite asserts"
            )
        return None


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a flag on the operation that writes a row:
# the write composes a row from what the caller said and this takes a set of
# them out by the requirement alone, so the two share their arguments
# nowhere. It is not a mode of the verb that deletes a record either — that
# one is addressed by the record it deletes, and here the record stays and
# what goes is written about it (ADR-0126).
@operation
class Unmeasured:
    """Take the recorded measurements of a requirement a suite asserts out of the verification document."""

    name = "unmeasured"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The requirement whose rows go."""
        parser_.add_argument("identifier", metavar="ID", help="the requirement measured, e.g. FR-CORE-020")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Take the rows out, or say why none were."""
        try:
            return Cleared(args.identifier).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
