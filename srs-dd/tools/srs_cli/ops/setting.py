# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""Write one setting of the project's configuration.

    srs-dd/spec setting code_roots=src,lib
    srs-dd/spec setting rules.annotation-unended=off
    srs-dd/spec setting repo_url=https://example.invalid/acme/app/-/blob/main

The file is written back as it was read with that one key replaced: a project
keeps its lexicon, its roots and the price of every rule in one file, and a
write of one of them is not a rewrite of the rest.

What a setting may hold is not written here. The candidate configuration is
handed to the same reading every other call of this command constructs, and
the write happens only where that reading accepts it, so a value refused here
is one the next check would have refused in the same words.

The areas are the one key this does not write: they are declared by an
operation of their own, which reads a name against what an identifier may
carry and against what the project already declares.
"""

# file implements: FR-SPEC-270

from __future__ import annotations

import argparse
import json

from srs_cli.base.surface import Answer, operation
from srs_cli.ops.base import Voice
from srs_cli.read import check

SAYS = Voice("setting")
# The key this operation leaves to the operation that owns it, and the call a
# refusal sends the reader to.
OWN = "areas"
DECLARED_BY = "srs-dd/spec areas --add"
# The one key whose value is a mapping of its own: a rule's price is written
# under the rule's name, which the call gives after a dot.
PRICED = "rules"
DOT = "."
# The settings whose value is a count rather than text or a list of words,
# each beside what it counts, so that a refusal says what the number was
# going to be used for.
COUNTED = {"line_width": "columns", check.AT_ONCE: "checks"}
# implements: FR-CI-240
# The counts that take a word beside a number, each beside the word it takes:
# the width of a run of checks stands for the machine where the project says
# so, and the word is the reading's rather than this operation's. This line
# exists because that requirement has a word: it goes with it.
WORDED = {check.AT_ONCE: check.MACHINE}
# srs-end: FR-CI-240


class Key:
    """The setting a call named: the key it is written under, and how its value is read."""

    def __init__(self, text: str) -> None:
        """The key as the call wrote it, which may carry a rule's name after a dot."""
        self.text = text.strip()

    def __repr__(self) -> str:
        """The key, which is what a refusal about it names."""
        return f"Key({self.text})"

    @property
    def named(self) -> str:
        """The setting itself: everything before the dot, where there is one."""
        return self.text.partition(DOT)[0]

    @property
    def priced(self) -> str:
        """The rule whose price is being written, or nothing where the call named no rule."""
        return self.text.partition(DOT)[2]

    # implements: FR-SPEC-280
    # Read before the file is opened, and in the format's own words: the keys
    # are declared once, where every reading of a configuration takes them
    # from, so a name this refuses is a name no reading would have found.
    def refusal(self) -> str | None:
        """What is wrong with the name the call gave, or nothing."""
        if not self.named:
            return "a setting is named before the =, as in code_roots=src,lib"
        if self.named == OWN:
            return f"the areas are declared by {DECLARED_BY}, which reads the name against what an identifier carries"
        if self.named == PRICED and not self.priced:
            return f"what a rule costs is written under the rule's name, as in {PRICED}.annotation-unended=off"
        if self.named != PRICED and self.priced:
            return f"only {PRICED} takes a name after the dot: {self.text!r} names no setting of this format"
        if self.named not in check.FORMAT_KEYS:
            return (
                f"{self.named!r} is no setting of this format — `srs-dd/spec vocabulary` "
                "prints every one it defines, and a key beside them is the project's own"
            )
        return None

    # srs-end: FR-SPEC-280

    @property
    def taken_out(self) -> bool:
        """Whether a value of no words takes this key out rather than writing an empty one.

        Only where the format reads the key's absence as a state of its own:
        a count this project does not state, and a rule nobody priced. For
        every other key an empty value is written as an empty value, and the
        reading refuses it where it may not be empty — taking a key out
        instead would hand back the format's default under the name of what
        the caller asked for, which for a lexicon's words is another
        language's.
        """
        return bool(self.priced) or self.named in COUNTED

    def into(self, held: dict, text: str) -> dict:
        """That configuration with this setting written, or with the key taken out where that is its absence."""
        said = text.strip()
        if self.priced:
            priced = {name: cost for name, cost in held.get(PRICED, {}).items() if name != self.priced}
            return {**held, PRICED: priced if not said else {**priced, self.priced: said}}
        if not said and self.taken_out:
            return {key: value for key, value in held.items() if key != self.named}
        return {**held, self.named: self._value(said)}

    def _value(self, said: str) -> object:
        """The value as the file holds it: a list of words, a count, or the text as given."""
        if self.named in check.DEFAULTS:
            return [item.strip() for item in said.split(",") if item.strip()]
        if self.named in COUNTED:
            return said if said == WORDED.get(self.named) else int(said)
        return said

    def wrong_value(self, text: str) -> str | None:
        """What is wrong with the value's shape before anything converts it, or nothing."""
        said = text.strip()
        # implements: FR-SPEC-130
        # Checked where the text is read apart rather than where it is used: a
        # count is the one setting whose value is not text, and `int()` over
        # what somebody typed is a traceback where a refusal is owed.
        if self.named in COUNTED and said and not said.isdigit() and said != WORDED.get(self.named):
            counted = f"{self.named} is a count of {COUNTED[self.named]}"
            worded = WORDED.get(self.named)
            if worded is None:
                return f"{counted}, and {said!r} is not one"
            return f"{counted}, or {worded!r}, and {said!r} is neither"
        # srs-end: FR-SPEC-130
        return None


class Written:
    """One call: the setting it names, the value it gives, and the configuration both go into."""

    def __init__(self, text: str) -> None:
        """The `<KEY>=<VALUE>` the call carried."""
        self.text = text
        self.project = check.HERE

    def __repr__(self) -> str:
        """The call, which is what a failure in a lab is about."""
        return f"Written({self.text})"

    def answer(self) -> Answer:
        """The setting written, or the reason nothing was."""
        named, found, said = self.text.partition("=")
        if not found:
            return SAYS.refuses(
                f"{self.text!r} is no setting and value: a call is <KEY>=<VALUE>, e.g. test_roots=tests"
            )
        key = Key(named)
        for wrong in (key.refusal(), key.wrong_value(said)):
            if wrong is not None:
                return SAYS.refuses(wrong)
        # The file as it stands, read through the checker's own reading first:
        # a configuration no reading can work with is answered as such rather
        # than edited, and what comes back is the sentence every other reading
        # of it would have raised.
        check.Configuration.load(self.project)
        held = self._held()
        candidate = key.into(held, said)
        try:
            check.Configuration(candidate)
        except check.ConfigurationError as exc:
            return SAYS.refuses(exc.complaint)
        self.project.config.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # implements: INV-SPEC-190
        # The setting the caller named, not the file a project keeps its
        # settings in, which is the tooling's business. A key taken out says
        # so: a call that answered "set" for a key that is no longer there
        # would leave the format's own default standing in silence.
        taken = not said.strip() and key.taken_out
        return Answer(text=f"{key.text} taken out, so the format's default stands" if taken else f"{key.text} set")
        # srs-end: INV-SPEC-190

    def _held(self) -> dict:
        """The configuration as the file holds it, or nothing where the project has written none yet.

        A project the installer never ran in has the file to write rather
        than to edit, which is the one instruction the framework gave about
        this file rather than about an operation. Opened here as the engine
        opens the first file of a type a project keeps none of.
        """
        config = self.project.config
        if not config.exists():
            return {}
        return json.loads(config.read_text(encoding="utf-8"))


# implements: FR-DB-020, FR-DB-040
# A verb of its own rather than a flag on the reading that prints the
# settings: that reading is one of several a terminal projects, and a write
# that hides inside a listing is a write nobody reads the help of.
@operation
class Setting:
    """Write one setting of the project's configuration."""

    name = "setting"

    @classmethod
    def arguments(cls, parser_: argparse.ArgumentParser) -> None:
        """The setting and the value it takes."""
        parser_.add_argument("pair", metavar="KEY=VALUE", help="e.g. code_roots=src,lib or rules.dangling-link=report")

    @classmethod
    def run(cls, args: argparse.Namespace) -> Answer:
        """Write it, or say why it was not written."""
        try:
            return Written(args.pair).answer()
        except check.ConfigurationError as exc:
            return SAYS.refuses(str(exc))


# srs-end: FR-DB-020, FR-DB-040
