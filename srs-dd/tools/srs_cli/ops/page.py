# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification as one self-contained page."""

from __future__ import annotations

import argparse

from srs_cli.surface import Answer, delegate, operation


# implements: FR-DB-020, FR-DB-040
# The page of the specification, and only of it: the register's page and the
# layer's document are answers of their own tools, and each is a reading of
# that tool's verb. The path is a word of the call rather than the value of a
# flag, because writing the page is what the operation is for; left out, the
# viewer's own default is where it lands.
@operation
class Page:
    """Write the specification as one self-contained page."""

    name = "page"

    def arguments(self, parser: argparse.ArgumentParser) -> None:
        """Where the page goes, what it carries, what is published beside it, and whether to open it."""
        parser.add_argument("path", nargs="?", metavar="PATH", help="where to write it (default .srs-site/index.html)")
        parser.add_argument("--diff", metavar="REV", help="carry the comparison against this revision on the page")
        parser.add_argument("--open", action="store_true", help="open the page once it is written")
        parser.add_argument(
            "--link", metavar="PAGE,…", help="the published pages beside this one: arch.html, grounds.html"
        )
        parser.add_argument("--repo-url", metavar="URL", help="the prefix the page's links to code are built on")

    def run(self, args: argparse.Namespace) -> Answer:
        """Hand the viewer the page's path and what belongs around it."""
        call = ["--html", *([args.path] if args.path else [])]
        if args.diff:
            call += ["--diff", args.diff]
        if args.open:
            call.append("--open")
        if args.link:
            call += ["--link", args.link]
        if args.repo_url:
            call += ["--repo-url", args.repo_url]
        return delegate("srs_view", call)


# srs-end: FR-DB-020, FR-DB-040
