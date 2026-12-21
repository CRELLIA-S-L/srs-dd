# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""What more than one operation needs, kept where the operations are.

A plugin holding a command's own code reaches for the same few things: the
repository it was run in, the tools of this project, the words it refuses a
call in, the narrowings a reading takes. Each was written out per plugin, and
the copies had begun to drift — one of them refused in the name of a tool
that had been deleted.

Six things rather than a dozen calls, because each of them has state and
the operations on it are questions about that state: a `Repository` is a path
and what git says about it, a `Voice` is the name an operation refuses in, a
`Filter` is one narrowing that can put itself on a parser and read itself
back off a call, a `Said` is the text a call wrote on the standard input read
as a title and the body under it, a `Page` is a document records are
appended to, and an `Addressed` is the record an
identifier names — which file holds it and which kind it is, asked of the
specification rather than guessed, by every operation that writes one;
beside it a `Span` is the lines that record stands in and a `Published` is
whether the history carries it, which is what the two operations that take a
record away have to know. Beside the six an `article` is the one word of
English two refusals need in front of the name of a kind.

The package sits inside the operations directory on purpose: a plugin imports
from here downward, and what this package itself needs — the tooling of the
project, in `srs_cli.base.tools` — it reaches sideways, once, rather than in
every plugin that wants it.

What a plugin reaches sideways for is two things, and both are the engine's
published libraries rather than its workings: the surface, which is the one
way into the command a module has, and the record shape, which the checkers
read a block through and which therefore cannot live in here.

Nothing here is an operation and nothing here is discovered: the loader reads
`*.py` of the directory above, which a directory is not.
"""

from __future__ import annotations

from srs_cli.base.tools import SHIPPED
from srs_cli.ops.base.address import Addressed, Published, Span
from srs_cli.ops.base.filters import FILTERS, Filter
from srs_cli.ops.base.page import Page
from srs_cli.ops.base.repository import Repository
from srs_cli.ops.base.said import Said, Stream
from srs_cli.ops.base.voice import Voice, article

__all__ = [
    "FILTERS",
    "SHIPPED",
    "Addressed",
    "Filter",
    "Page",
    "Published",
    "Repository",
    "Said",
    "Span",
    "Stream",
    "Voice",
    "article",
]
