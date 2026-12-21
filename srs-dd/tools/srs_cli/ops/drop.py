# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Delete a record no commit of the project carries.

    srs-dd/spec drop FR-CORE-020

The record goes whole — its heading, its block and its prose — out of the
file it stood in, and every record around it stays where it was. This is the
one write of a record that cannot be undone, so it is refused for a record
the history already holds: such a record is cancelled instead, which is
`withdrawn`, or `superseded` with its successor named.

Which record an identifier names is the address's answer, so a record of the
architecture layer is taken out by this too, and the history is read over the
store that record came out of rather than over the specification's files.
"""

# file implements: FR-SPEC-240

from __future__ import annotations

import argparse

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Addressed, Published, Span, Voice
from srs_cli.read import check

SAYS = Voice("drop")


class Deleted:
    """One call: the record named, and the file it is taken out of."""

    def __init__(self, identifier: str) -> None:
        """The record this call would delete."""
        self.identifier = identifier
        self.specification = check.Specification()

    def __repr__(self) -> str:
        """The record, which is what the call addressed."""
        return f"Deleted({self.identifier})"

    def answer(self) -> Answer:
        """The record deleted, or the reason it was not."""
        # implements: FR-ARCH-1035
        # The layer beside the specification is addressed too, so that a
        # record of it is taken out by the one verb that takes a record out.
        # A deletion reaching another store on no requirement's word is what
        # the decision about this widening refused; the requirement above is
        # the word it left for one (ADR-0121).
        addressed = Addressed(self.identifier, self.specification, layers=True)
        # srs-end: FR-ARCH-1035
        if not addressed.find():
            return SAYS.refuses(f"no record {self.identifier}")
        # A decision is a file of its own rather than a record standing in a
        # file among others (ADR-0120), so there is nothing to take it out of:
        # cutting its heading and its head would leave its sections behind
        # under no record at all. Deleting the file is another act, and this
        # operation deletes no file.
        if addressed.kind is check.DECISION:
            return SAYS.refuses(
                f"{self.identifier} is a decision, and a decision is a file of its own rather than a "
                "record inside one: this operation takes a record out of a file and deletes no file"
            )
        # implements: FR-ARCH-1035
        # The history is read over the store the record came out of, which the
        # address answers with: a record of the layer is published by a commit
        # of the layer's own files, and its number standing in a requirement's
        # reasons is not that record.
        published = Published(self.specification.project, addressed.store).holds(self.identifier)
        # srs-end: FR-ARCH-1035
        if published is None:
            return SAYS.refuses(
                f"git could not say whether {self.identifier} was ever committed, and a record "
                "the history holds is cancelled rather than deleted — nothing was written"
            )
        if published:
            return SAYS.refuses(
                f"{self.identifier} is in the history of this project, and a published record is "
                "cancelled rather than deleted: set its status to withdrawn, or to superseded with "
                "its successor named, so the number keeps leading to the same place"
            )
        if not Span(addressed.path, self.identifier, addressed.heading).cut():
            return SAYS.refuses(f"{self.identifier} stands under no heading this engine can find")
        # implements: INV-SPEC-190
        # The record, not the file it stood in: the caller addressed the
        # deletion by identifier.
        return Answer(text=f"{self.identifier} deleted")
        # srs-end: INV-SPEC-190


# implements: FR-DB-020, FR-DB-040
# The seventh operation that writes a record of the specification, and the
# only one that takes one away: a record written in the wrong place is
# deleted on purpose, before anybody has seen it (ADR-0009).
@operation
class Drop:
    """Delete a record no commit of the project carries."""

    name = "drop"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The record to delete."""
        parser_.add_argument("identifier", metavar="ID", help="a record, e.g. FR-CORE-020 or Q-010")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Delete it, or say why it was not deleted."""
        try:
            return Deleted(args.identifier).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
