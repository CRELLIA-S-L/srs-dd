# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The architecture document: what the layer holds, written for a person to read.

A projection of `arch/` and of what the specification says about it — the parts
with their responsibilities and obligations, the dependencies they declare as a
drawing, the dependencies the code has and they do not, and what the layer
leaves unsaid. A `Document` is the whole of it, a `Drawing` the picture of one
graph, a `Page` the same document as HTML, and `ArchDoc` the reading a caller
asks for. It writes nothing: where the document lands is the caller's.

Not a gate: the checker says what is wrong with the layer, this says what the
layer holds. A module of the engine rather than a plugin, for the reason the
layer's checker is one (ADR-0090).
"""

# file implements: FR-ARCH-410, CON-ARCH-010
# file implements: NFR-SPEC-010, CON-SPEC-030, INV-SPEC-090

from __future__ import annotations

import re
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING

from srs_cli.read import arch, parse

if TYPE_CHECKING:
    from srs_cli.read.arch import Configuration, Layer, Record, Records

__version__ = arch.__version__

# implements: IF-SPEC-050, INV-SPEC-130
# The published set, copied from the Published pages table of the specification's standard; a
# suite holds this copy to it. OWN is this document's place in the set: a page is not linked to
# itself, and a caller that names it has made a mistake worth hearing about.
PAGES = (
    ("index.html", "the specification"),
    ("arch.html", "the architecture document"),
    ("grounds.html", "the grounds dashboard"),
)
OWN = "arch.html"
# srs-end: IF-SPEC-050, INV-SPEC-130

# implements: FR-ARCH-520
# A stylesheet of its own: sharing the specification page's would make that page a dependency
# of this layer, and what is shareable is mostly the palette.
STYLE = """
:root { --bg: #ffffff; --fg: #1a1d21; --muted: #6b7280; --line: #e2e5e9; --panel: #f7f8fa;
        --accent: #2c5fd0; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #15171a; --fg: #e8eaed; --muted: #9aa0a6; --line: #2b2f34; --panel: #1c1f23;
          --accent: #7aa2f7; }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.6 -apple-system,
       BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
main { max-width: 52rem; margin: 0 auto; padding: 2rem 1rem 4rem; }
nav.pages { font-size: .9rem; margin-bottom: 1.4rem; }
nav.pages a { color: var(--accent); }
nav.pages span { color: var(--muted); padding: 0 .4rem; }
h1 { font-size: 1.9rem; margin: 0 0 .4rem; }
h2 { font-size: 1.3rem; margin: 2.2rem 0 .6rem; padding-bottom: .3rem;
     border-bottom: 1px solid var(--line); }
h3 { font-size: 1.05rem; margin: 1.6rem 0 .4rem; }
p { margin: .5rem 0; }
ul { margin: .4rem 0; padding-left: 1.2rem; }
li { margin: .15rem 0; }
code { font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
       background: var(--panel); border: 1px solid var(--line); border-radius: 3px;
       padding: 0 .25rem; }
em { color: var(--muted); font-style: normal; }
.drawing { background: var(--panel); border: 1px solid var(--line); border-radius: 4px;
           padding: .8rem; overflow-x: auto; }
.drawing svg { display: block; max-width: 100%; height: auto; }
.drawing .node rect { fill: var(--bg); stroke: var(--line); }
.drawing .node-id { fill: var(--fg); font: 600 12px ui-monospace, SFMono-Regular, Menlo,
                    Consolas, monospace; text-anchor: middle; }
.drawing .node-title { fill: var(--muted); font: 11px -apple-system, BlinkMacSystemFont,
                       "Segoe UI", Roboto, sans-serif; text-anchor: middle; }
.drawing .edge { stroke: var(--accent); stroke-width: 1.4; fill: none; }
.drawing marker path { fill: var(--accent); }
.source { font: 12px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
          white-space: pre; color: var(--muted); margin: 0; }
"""

# The skeleton the body is put inside. Two tokens rather than formatting, so
# that the stylesheet's own braces are nobody's placeholders.
PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Architecture</title>
<style>__STYLE__</style>
</head>
<body>
<main>
__BODY__
</main>
</body>
</html>
"""

# The three spans the document's own markdown uses. Underscores only at a word boundary, so a
# path like srs_arch_doc.py outside backticks is not read as emphasis.
RE_SPAN = re.compile(r"\*\*(.+?)\*\*|`(.+?)`|(?<![\w])_(.+?)_(?![\w])")

RE_HEAD = re.compile(r"^(#{1,3}) (.+)$")
RE_BULLET = re.compile(r"^( *)- (.+)$")

# implements: FR-ARCH-530
# The drawing the page carries. The markdown form hands the reader's renderer a diagram as text;
# a browser needs no help beyond SVG, and a script fetched from somewhere is what a self-contained
# page may not have.
NODE_W, NODE_H, GAP_X, GAP_Y, PAD = 176, 40, 20, 54, 12
TITLE_CHARS = 28
# srs-end: FR-ARCH-530

# How deep a bullet's indent nests it: two spaces to a level.
INDENT = 2


def escaped(text: str) -> str:
    """Text with the three characters that would be read as markup turned back into text."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def spans(text: str) -> str:
    """Inline markup as HTML, over the closed grammar this document writes."""
    out, last = [], 0
    for match in RE_SPAN.finditer(text):
        out.append(escaped(text[last : match.start()]))
        bold, code, emphasis = match.groups()
        if bold is not None:
            out.append(f"<strong>{escaped(bold)}</strong>")
        elif code is not None:
            out.append(f"<code>{escaped(code)}</code>")
        else:
            out.append(f"<em>{escaped(emphasis)}</em>")
        last = match.end()
    out.append(escaped(text[last:]))
    return "".join(out)


# implements: INV-SPEC-130
class Links:
    """The pages published beside this one: which a caller named, and what they are refused for."""

    def __init__(self, named: list[str] | None = None) -> None:
        """The pages a caller named, in the published set's own order."""
        self.named = named or []

    def __repr__(self) -> str:
        """What this page will link, which is what a lab asserts on."""
        return f"Links({self.named})"

    @classmethod
    def read(cls, value: str) -> tuple[Links | None, str]:
        """The names a caller gave, or a sentence saying what is wrong with them."""
        named: list[str] = []
        known = dict(PAGES)
        for name in (part.strip() for part in value.split(",")):
            if not name:
                continue
            if name == OWN:
                return None, f"{name} is this page itself; name the pages beside it"
            if name not in known:
                beside = ", ".join(name for name, _label in PAGES if name != OWN)
                return None, f"{name} is not one of the published pages: {beside}"
            if name not in named:
                named.append(name)
        return cls(named), ""

    def nav(self) -> str:
        """The links to the other pages of the set, in the set's own order.

        Exactly what the caller named: nothing where it named nothing, and no
        page that is not in the set.
        """
        held = [(name, label) for name, label in PAGES if name in self.named]
        if not held:
            return ""
        parts = []
        for index, (name, label) in enumerate(held):
            if index:
                parts.append("<span>·</span>")
            parts.append(f'<a href="{escaped(name)}">{escaped(label)}</a>')
        return '<nav class="pages">{}</nav>'.format("".join(parts))


# srs-end: INV-SPEC-130


class Page:
    """The document as one page: its own translator, since the markdown is this layer's own output.

    The grammar is closed — headings, two levels of list, paragraphs and the one
    fenced block, which carries the drawing where there is one and its source
    where there is not. The state is the page while it is being built, which is
    what made this a function with four closures over it.
    """

    def __init__(self, links: Links | None = None, drawings: list[str] | None = None) -> None:
        """A page linking those pages, with those drawings to put in its fenced blocks."""
        self.links = links if links is not None else Links()
        self.pending = list(drawings or [])
        self.body: list[str] = []
        self.paragraph: list[str] = []
        # One entry per open <ul>, saying whether its last <li> is still open: a
        # nested list belongs inside the item above it, not beside it.
        self.levels: list[bool] = []
        self.fence: list[str] | None = None

    def __repr__(self) -> str:
        """How much has been written, which is what a lab asserts on."""
        return f"Page(blocks={len(self.body)})"

    def of(self, document: str) -> str:
        """That document as one self-contained page."""
        for line in document.split("\n"):
            self._line(line)
        self._flush()
        self._close_to(0)
        return PAGE.replace("__STYLE__", STYLE).replace("__BODY__", self.links.nav() + "\n" + "\n".join(self.body))

    def _line(self, line: str) -> None:
        """One line of the document, in whichever block it belongs to."""
        if self.fence is not None:
            self._fenced(line)
            return
        if line.startswith("```"):
            self._flush()
            self._close_to(0)
            self.fence = []
            return
        if not line.strip():
            self._flush()
            self._close_to(0)
            return
        heading = RE_HEAD.match(line)
        if heading:
            self._flush()
            self._close_to(0)
            level = len(heading.group(1))
            self.body.append(f"<h{level:d}>{spans(heading.group(2))}</h{level:d}>")
            return
        bullet = RE_BULLET.match(line)
        if bullet:
            self._flush()
            self._item(bullet.group(1), bullet.group(2))
            return
        self.paragraph.append(line.strip())

    def _fenced(self, line: str) -> None:
        """One line inside a fenced block, and the drawing that block becomes."""
        if not line.startswith("```"):
            self.fence.append(line)
            return
        # implements: FR-ARCH-920
        # One drawing per fenced block, in the order the document presents them: the
        # page had one and every block was replaced by it, so a second drawing would
        # have shown the first twice.
        drawn = self.pending.pop(0) if self.pending else ""
        # srs-end: FR-ARCH-920
        if drawn:
            self.body.append(f'<div class="drawing">{drawn}</div>')
        else:
            source = escaped("\n".join(self.fence))
            self.body.append(f'<div class="drawing"><pre class="source">{source}</pre></div>')
        self.fence = None

    def _flush(self) -> None:
        """The paragraph collected so far, written out as one."""
        if self.paragraph:
            self.body.append(f"<p>{spans(' '.join(self.paragraph))}</p>")
            del self.paragraph[:]

    def _close_to(self, want: int) -> None:
        """Every list deeper than that, closed."""
        while len(self.levels) > want:
            if self.levels[-1]:
                self.body.append("</li>")
            self.body.append("</ul>")
            self.levels.pop()

    def _item(self, indent: str, text: str) -> None:
        """One bullet, at the depth its indent puts it."""
        want = 1 + len(indent) // INDENT
        if want > len(self.levels):
            while len(self.levels) < want:
                self.body.append("<ul>")
                self.levels.append(False)
        else:
            self._close_to(want)
            if self.levels[-1]:
                self.body.append("</li>")
        self.body.append(f"<li>{spans(text)}")
        self.levels[-1] = True


# srs-end: FR-ARCH-520


# implements: FR-ARCH-530, FR-ARCH-920
class Drawing:
    """One graph as a picture: a node per record, an edge per link, the ones that lead at the top.

    Nodes in rows by depth and edges between them, which is the one layout both
    drawings use — the dependencies between the parts, and the composition of
    the forms inside them.
    """

    def __init__(self, titles: dict, edges: dict, depth: dict) -> None:
        """Those nodes with those titles, linked that way, at those depths."""
        self.titles = titles
        self.edges = edges
        self.depth = depth

    def __repr__(self) -> str:
        """How much is being drawn, which is what a lab asserts on."""
        return f"Drawing(nodes={len(self.depth)})"

    @classmethod
    def ranks_of(cls, live: list[str], edges: dict) -> dict:
        """How deep each node sits: one more than the deepest thing it points at.

        A circle — which the checker reports and nothing here forbids — stops the
        walk instead of looping.
        """
        held = set(live)
        depth: dict[str, int] = {}

        def walk(identifier: str, seen: set) -> int:
            if identifier in depth:
                return depth[identifier]
            if identifier in seen:
                return 0
            targets = [target for target in sorted(edges.get(identifier, ())) if target in held]
            value = 1 + max([walk(target, seen | {identifier}) for target in targets] or [-1])
            depth[identifier] = value
            return value

        for identifier in live:
            walk(identifier, set())
        return depth

    @classmethod
    def of_parts(cls, records: Records, configuration: Configuration | None = None) -> str:
        """The declared dependencies as one drawing, or nothing where there is nothing to draw.

        Where the project declared an order, that is the height instead of the
        computed depth: the shape the project says it has, rather than this
        drawing's guess at it.
        """
        live = [record.id for record in sorted(in_force(records), key=lambda r: parse.id_key(r.id))]
        if not live:
            return ""
        titles = {record.id: record.title for record in records.elements}
        declared = records.declared_dependencies()
        # implements: FR-ARCH-670
        # The declared order wins over the computed depth, and a part the order does not place
        # goes below the last group: putting it at a level would say something nobody declared.
        place = configuration.placed() if configuration else {}
        if place:
            loose = max(place.values()) + 1
            depth = {identifier: -place.get(identifier, loose) for identifier in live}
        else:
            depth = cls.ranks_of(live, declared)
        # srs-end: FR-ARCH-670
        return cls(titles, declared, depth).svg(live)

    @classmethod
    def of_forms(cls, shapes: list[Record]) -> str:
        """The composition as one drawing, laid out like the dependencies.

        Empty where no form holds another, which is what the section itself does
        (ADR-0053).
        """
        live = [record for record in sorted(shapes, key=lambda r: parse.id_key(r.id)) if not record.cancelled]
        identifiers = [record.id for record in live]
        titles = {record.id: record.title for record in live}
        held = {record.id: [name for name in record.holds if name in identifiers] for record in live}
        if not any(held.values()):
            return ""
        return cls(titles, held, cls.ranks_of(identifiers, held)).svg(identifiers)

    def svg(self, live: list[str]) -> str:
        """Nodes in rows by depth, edges between them: the one layout both drawings use."""
        rows: dict[int, list[str]] = {}
        for identifier in live:
            rows.setdefault(self.depth[identifier], []).append(identifier)
        order = sorted(rows, reverse=True)
        width = PAD * 2 + max(len(row) * NODE_W + (len(row) - 1) * GAP_X for row in rows.values())
        height = PAD * 2 + len(order) * NODE_H + (len(order) - 1) * GAP_Y
        at = {}
        for row_index, rank in enumerate(order):
            row = rows[rank]
            span = len(row) * NODE_W + (len(row) - 1) * GAP_X
            left = (width - span) / 2
            for column, identifier in enumerate(row):
                at[identifier] = (left + column * (NODE_W + GAP_X), PAD + row_index * (NODE_H + GAP_Y))
        out = [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:d} {height:d}" '
                f'width="{width:d}" height="{height:d}" role="img">'
            ),
            (
                '<defs><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" '
                'markerHeight="7" orient="auto"><path d="M 0 0 L 8 4 L 0 8 z"/></marker></defs>'
            ),
        ]
        out.extend(self._edges(live, at))
        out.extend(self._node(identifier, at[identifier]) for identifier in live)
        out.append("</svg>")
        return "".join(out)

    def _edges(self, live: list[str], at: dict) -> list[str]:
        """Every edge of the graph, as a line down or a bow sideways."""
        drawn = []
        for source in live:
            sx, sy = at[source]
            for target in sorted(self.edges.get(source, ()), key=parse.id_key):
                if target not in at:
                    continue
                tx, ty = at[target]
                if sy == ty:
                    # Side by side: a bow clear of whatever stands between them.
                    bow = sy + NODE_H / 2
                    drawn.append(
                        f'<path class="edge" d="M {int(sx + NODE_W):d} {int(bow):d} '
                        f"Q {int((sx + tx + NODE_W) / 2):d} {int(bow - NODE_H):d} "
                        f'{int(tx):d} {int(bow):d}" marker-end="url(#arrow)"/>'
                    )
                else:
                    drawn.append(
                        f'<line class="edge" x1="{int(sx + NODE_W / 2):d}" y1="{int(sy + NODE_H):d}" '
                        f'x2="{int(tx + NODE_W / 2):d}" y2="{int(ty):d}" marker-end="url(#arrow)"/>'
                    )
        return drawn

    def _node(self, identifier: str, position: tuple) -> str:
        """One node: the box, the identifier and as much of the title as fits."""
        x, y = position
        title = self.titles.get(identifier, "")
        if len(title) > TITLE_CHARS:
            title = title[: TITLE_CHARS - 1].rstrip() + "…"
        return (
            f'<g class="node"><rect x="{int(x):d}" y="{int(y):d}" width="{NODE_W:d}" '
            f'height="{NODE_H:d}" rx="4"/>'
            f'<text x="{int(x + NODE_W / 2):d}" y="{int(y + 17):d}" class="node-id">{escaped(identifier)}</text>'
            f'<text x="{int(x + NODE_W / 2):d}" y="{int(y + 31):d}" class="node-title">{escaped(title)}</text></g>'
        )


# srs-end: FR-ARCH-530, FR-ARCH-920


def in_force(records: Records) -> list[Record]:
    """The elements a reader is being told about: well-formed, and not dissolved."""
    return [record for record in records.elements if not record.cancelled]


# implements: FR-ARCH-410
class Document:
    """The architecture as a person reads it, section by section.

    A method per section, each returning its own lines, because the document is
    read as sections and a reader looking for one of them should find one
    method. One object because every section reads the same few things — the
    layer, the records written in it, the requirement model, the project's
    configuration and the edges supplied for what the checker cannot read — and
    because what the sections compute out of them is computed once.
    """

    def __init__(
        self,
        layer: Layer,
        records: Records,
        model: dict,
        configuration: Configuration,
        edges: list[tuple[str, str, str]] | None = None,
    ) -> None:
        """The document of those records against that model, with those edges to compare."""
        self.layer = layer
        self.records = records
        self.model = model
        self.configuration = configuration
        self.edges = edges or []

    def __repr__(self) -> str:
        """What is being written, which is what a lab asserts on."""
        return f"Document({self.records!r})"

    @cached_property
    def rests(self) -> dict | None:
        """What the register says about the hypotheses under the obligations, where there is one."""
        return arch.read_grounds(self.layer)

    @cached_property
    def live(self) -> list[Record]:
        """The parts a reader is being told about."""
        return in_force(self.records)

    @cached_property
    def titles(self) -> dict:
        """The title of every requirement, for the lists that name one."""
        return {entry["id"]: entry.get("title", "") for entry in self.model["requirements"]}

    @cached_property
    def order(self) -> object:
        """The order the specification itself presents its requirements in."""
        return arch.spec_order(self.model)

    @cached_property
    def holdings(self) -> dict:
        """What each part answers for, the record's claim and the derivation's in one set."""
        return self.records.holdings(self.model, self.configuration)

    @cached_property
    def inside(self) -> dict:
        """Which parts nest inside which, by the paths they carry."""
        return self.records.sits_inside()

    @cached_property
    def responsibility_of(self) -> dict:
        """What every part is for, in a word, for the lines that name another part."""
        return {record.id: record.title for record in self.records.elements}

    def text(self) -> str:
        """The whole document, in the order a reader's questions arise."""
        lines = self._head()
        lines += self._context()
        lines += self._parts()
        lines += self._order()
        lines += self._units()
        lines += self._drawing()
        lines += self._composition()
        lines += self._divergence()
        lines += self._grounds()
        lines += self._silences()
        lines += self._sources()
        return "\n".join(lines)

    def _head(self) -> list[str]:
        """What this is and what it was made from."""
        return [
            "# Architecture",
            "",
            (
                "What this project is made of, projected from `arch/` and from what `specs/` says "
                f"about it by `srs-dd/spec arch-doc` (srs-dd {__version__}). Generated: do not edit — "
                "edit the records and print it again."
            ),
            "",
        ]

    # implements: FR-ARCH-900
    def _context(self) -> list[str]:
        """What the system is, in the project's own words.

        The document used to begin at the first part, which assumes the reader
        knows what the system is for — and the reader who most needs this
        document is the one who does not. Taken from the specification rather
        than written again here, and the files are named so that a reader who
        doubts it can go and look (ADR-0053).
        """
        documents = self.model.get("documents") or []
        found = []
        for name in ("01-introduction.md", "02-overview.md"):
            for path in documents:
                if Path(path).name == name:
                    paragraph = self.first_paragraph(path)
                    if paragraph:
                        found.append((path, paragraph))
                    break
        if not found:
            return []
        lines = ["## What the system is", ""]
        for _path, paragraph in found:
            lines += [paragraph, ""]
        named = " and ".join(f"`{path}`" for path, _paragraph in found)
        lines += [f"In the project's own words, from {named}.", ""]
        return lines

    # srs-end: FR-ARCH-900

    def first_paragraph(self, path: str) -> str:
        """The opening paragraph of a prose file, past its heading. Empty where there is none."""
        try:
            text = (self.layer.root / path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""
        paragraph: list[str] = []
        for raw in text.split("\n"):
            line = raw.strip()
            if line.startswith(("#", "<!--")):
                continue
            if not line:
                if paragraph:
                    break
                continue
            paragraph.append(line)
        return " ".join(paragraph)

    @staticmethod
    def responsibility(record: Record) -> str:
        """The record's own sentence about what the part is for: its body down to the rationale."""
        said = []
        for line in record.body:
            if line.strip().startswith("**Rationale."):
                break
            said.append(line.strip())
        return " ".join(part for part in said if part)

    # implements: FR-ARCH-420
    def decision_title(self, adr: str) -> str:
        """The title of a decision, read from the head of its own record by the model.

        Said as such where the specification holds no such decision — the checker
        has already refused one, and this document is printed over records it has
        passed.
        """
        known = self.model.get("decisions") or {}
        entry = known.get(adr)
        return entry["title"] if entry else "_no decision_"

    def _parts(self) -> list[str]:
        """Every element in force: what it is, what it carries, what it answers for, what moves."""
        lines = ["## What the system is made of", ""]
        # implements: FR-ARCH-460
        if not self.live:
            return [*lines, "_No part is written down yet: the layer is installed and empty._", ""]
        # srs-end: FR-ARCH-460
        moving = [record for record in self.records.moves if record.status not in arch.MOVE_CLOSED]
        for record in self.records.ordered():
            if record.cancelled:
                continue
            lines += self._part(record, moving)
        return lines

    def _part(self, record: Record, moving: list[Record]) -> list[str]:
        """One part: its sentence, its files, what it protects, what it answers for, what it holds."""
        lines = [
            f"### {record.id} — {record.title}",
            "",
            self.responsibility(record) or "_Not determined: the record says nothing._",
            "",
            f"- **Status:** `{record.status or '?'}`",
        ]
        carries = ", ".join(f"`{path}`" for path in record.carries) or "_nothing_"
        lines.append(f"- **Carries:** {carries}")
        lines.append(f"- **Interface:** {record.interface or '_Not determined._'}")
        # implements: FR-ARCH-660
        lines.extend(
            f"- **Inside:** {other} — {self.responsibility_of.get(other, '')}"
            for other in self.inside.get(record.id, ())
        )
        # srs-end: FR-ARCH-660
        # implements: FR-ARCH-510
        # The two or three a part was cut to keep, before the forty it merely carries: this is
        # the answer to what breaks if the boundary moves. Absent where the record names none.
        protects = record.listed("protects")
        if protects:
            lines.append("- **Exists to protect:**")
            lines.extend(
                f"  - {identifier} — {self.titles.get(identifier, '_unknown to the specification_')}"
                for identifier in sorted(protects, key=self.order)
            )
        # srs-end: FR-ARCH-510
        held = sorted(self.holdings[record.id], key=self.order)
        lines.append(f"- **Answers for {len(held):d} requirement(s):**")
        lines.extend(
            f"  - {identifier} — {self.titles.get(identifier, '_unknown to the specification_')}" for identifier in held
        )
        lines += self._forms(record)
        # implements: FR-ARCH-890
        # Why the boundary runs here. A document describing a structure and no reason for it is
        # the diagram this layer was written to replace; the title stands beside the number
        # because the reader of an architecture document has no patience for one more lookup.
        decisions = record.listed("decisions")
        if decisions:
            lines.append("- **Decided by:**")
            lines.extend(f"  - {adr} — {self.decision_title(adr)}" for adr in decisions)
        # srs-end: FR-ARCH-890
        for move in moving:
            if record.id in move.listed("from") + move.listed("to"):
                lines.append(f"- **Moving:** {move.id} — {move.title} (`{move.status or '?'}`)")
        lines.append("")
        return lines

    # implements: FR-ARCH-880
    # What the part is made of below its files, each form with what it answers for, owns and
    # holds: this is where a part carrying eighty-one obligations becomes readable, since the
    # obligations are grouped by the form that answers for each.
    def _forms(self, record: Record) -> list[str]:
        """The forms inside one part, where it holds any."""
        held = [
            form
            for form in sorted(self.records.shapes, key=lambda form: parse.id_key(form.id))
            if record.id in form.inside and not form.cancelled
        ]
        if not held:
            return []
        lines = ["- **Made of inside:**"]
        for form in held:
            answers = ", ".join(sorted(form.requirements, key=self.order)) or "_nothing_"
            lines.append(f"  - **{form.id}** {form.title} (`{form.status or '?'}`) — answers for {answers}")
            if form.owns:
                owns = ", ".join(f"`{name}`" for name in form.owns)
                lines.append(f"    - owns {owns}")
            if form.holds:
                lines.append(f"    - holds {', '.join(form.holds)}")
        return lines

    # srs-end: FR-ARCH-880
    # srs-end: FR-ARCH-420

    # implements: FR-ARCH-760
    def _units(self) -> list[str]:
        """The units the parts ship in, each with what it holds, and where the facts came from.

        The units exist only as names scattered across the records, so the one
        view in which the pieces of the running system are visible has to be
        computed. The provenance stands beside them because a reader judging a
        disagreement needs to know what the model was compared against, and a
        finding cannot say that on its own.
        """
        held = arch.Records(self.live, [], []).units_of()
        if not held:
            return []
        lines = [
            "## The units",
            "",
            (
                "What this system is deployed or run as, by the names the project uses; what each "
                "unit holds is computed from the parts that name it."
            ),
            "",
        ]
        lines.extend(f"- **{name}** — {', '.join(held[name])}" for name in sorted(held))
        lines.append("")
        return lines + self._provenance()

    def _provenance(self) -> list[str]:
        """Where the facts about these units came from, or that there were none to use."""
        facts, stale, lines = None, None, []
        try:
            facts, stale = arch.Units.read(self.layer)
        except arch.SetupError as problem:
            lines += [f"The facts about these units could not be read: {problem}", ""]
        if stale:
            return [*lines, stale[0].upper() + stale[1:] + ".", ""]
        if facts:
            life = (
                f"their producer says they stay true for {facts.life:d} day(s)"
                if facts.life is not None
                else "their producer says nothing about how long they stay true"
            )
            return [*lines, f"Facts taken {facts.taken} from {facts.source}; {life}.", ""]
        return [
            *lines,
            "No facts about these units were supplied, so nothing here was compared with what runs.",
            "",
        ]

    # srs-end: FR-ARCH-760

    # implements: FR-ARCH-660
    def _order(self) -> list[str]:
        """The order of the parts, where the project declared one.

        The groups in their own sequence, what each holds, and the parts the
        order does not place. Absent where no order is declared, as every
        optional section here is. A part outside the order is said out loud: it
        is unconstrained, which is either deliberate or an adoption half done.
        """
        if not self.configuration.layers:
            return []
        titles = {record.id: record.title for record in self.live}
        lines = [
            "## The order of the parts",
            "",
            (
                "Read top down: a part may lean on its own group and on any group below it. "
                "A dependency running upward is what the checker reports."
            ),
            "",
        ]
        for index, group in enumerate(self.configuration.layers):
            held = [identifier for identifier in group if identifier in titles]
            named = ", ".join(f"**{identifier}** {titles[identifier]}" for identifier in held)
            lines.append(f"{index:d}. {named or '_no part in force_'}")
        placed = {identifier for group in self.configuration.layers for identifier in group}
        loose = sorted((identifier for identifier in titles if identifier not in placed), key=parse.id_key)
        lines += [""]
        if loose:
            named = ", ".join(f"**{identifier}** {titles[identifier]}" for identifier in loose)
            lines += [f"Outside the order, and so unconstrained by it: {named}.", ""]
        return lines

    # srs-end: FR-ARCH-660

    # implements: FR-ARCH-430
    def _drawing(self) -> list[str]:
        """The declared dependencies as Mermaid: text a forge, an editor or a wiki renders itself."""
        declared = self.records.declared_dependencies()
        lines = ["## How the parts depend on each other", ""]
        # implements: FR-ARCH-460
        # No block at all rather than one holding its own declaration: a forge renders that as
        # an error, which reads as a broken generator.
        if not self.live:
            return [*lines, "_Nothing to draw: no part is written down yet._", ""]
        # srs-end: FR-ARCH-460
        lines += [
            "What the elements declare, not what the code does — the two are compared below.",
            "",
            "```mermaid",
            "flowchart TD",
        ]
        ordered = sorted(self.live, key=lambda record: parse.id_key(record.id))
        lines.extend(f'    {record.id.replace("-", "_")}["{record.id} {record.title}"]' for record in ordered)
        edges = 0
        for record in ordered:
            for target in sorted(declared.get(record.id, ()), key=parse.id_key):
                lines.append(f"    {record.id.replace('-', '_')} --> {target.replace('-', '_')}")
                edges += 1
        lines += ["```", "", f"{len(self.live):d} part(s), {edges:d} declared dependency(ies).", ""]
        return lines

    # srs-end: FR-ARCH-430

    # implements: FR-ARCH-910
    def _composition(self) -> list[str]:
        """How the forms are composed, as Mermaid: what is made of what, one grain below the parts.

        No section where no form holds another: a drawing of unconnected boxes
        says less than the list above it, and a section with nothing in it is not
        printed at all.
        """
        live = [
            record
            for record in sorted(self.records.shapes, key=lambda record: parse.id_key(record.id))
            if not record.cancelled
        ]
        held = {record.id: list(record.holds) for record in live}
        if not any(held.values()):
            return []
        lines = [
            "## How the forms are composed",
            "",
            "What is made of what, inside the parts.",
            "",
            "```mermaid",
            "flowchart TD",
        ]
        lines.extend(f'    {record.id.replace("-", "_")}["{record.id} {record.title}"]' for record in live)
        edges = 0
        for record in live:
            for target in sorted(held.get(record.id, ()), key=parse.id_key):
                if target not in held:
                    continue
                lines.append(f"    {record.id.replace('-', '_')} --> {target.replace('-', '_')}")
                edges += 1
        lines += ["```", "", f"{len(live):d} form(s), {edges:d} composition(s).", ""]
        return lines

    # srs-end: FR-ARCH-910

    # implements: FR-ARCH-440
    def _divergence(self) -> list[str]:
        """Where the code disagrees with the model, from the checker's own computation."""
        quiet = arch.Configuration(
            {**self.configuration.data, "rules": {**self.configuration.data["rules"], "dependency-undeclared": "warn"}}
        )
        findings = arch.Findings(quiet)
        reading = arch.Reading(self.layer, quiet, self.model, findings, arch.Supplied(self.edges))
        arch.DependencyRules(reading).conformance()
        lines = ["## Where the code disagrees with the model", ""]
        # implements: FR-ARCH-460
        # The absence of a verdict is not a verdict: with no part written down there is nothing
        # to compare the code against, and saying "everything is declared" would read as one.
        if not self.live:
            return [*lines, "_Nothing to compare: no part is written down yet._", ""]
        # srs-end: FR-ARCH-460
        said = findings.warnings + findings.reports
        if said:
            lines.append("A dependency the code has and no element declares:")
            lines.append("")
            lines.extend(f"- {text}" for text in said)
        else:
            lines.append("Nothing: every dependency the checker can read is declared.")
        lines.append("")
        return lines

    # srs-end: FR-ARCH-440

    # implements: FR-ARCH-550
    def _grounds(self) -> list[str]:
        """What the parts stand on: the hypotheses behind each part's obligations and their state.

        Absent, not empty, where the project keeps no register — there is no
        question to answer rather than nothing to say.
        """
        if self.rests is None:
            return []
        lines = [
            "## What the parts stand on",
            "",
            (
                "What the register says about the ground under each part's obligations. A part resting "
                "on something `refuted` or `expired` is reported by the checker as well."
            ),
            "",
        ]
        rows = []
        for record in sorted(self.live, key=lambda record: parse.id_key(record.id)):
            standing = arch.stands_on(record, self.model, self.configuration, self.rests)
            if not standing:
                continue
            held: dict[tuple[str, str], list[str]] = {}
            for identifier, hypothesis, status in standing:
                held.setdefault((hypothesis, status), []).append(identifier)
            named = ", ".join(
                f"{hypothesis} (`{status}`) under {len(held[hypothesis, status]):d} obligation(s)"
                for hypothesis, status in sorted(held, key=lambda pair: parse.id_key(pair[0]))
            )
            rows.append(f"- **{record.id}** {record.title} — {named}")
        if not rows:
            return [*lines, "_No obligation of any part rests on a hypothesis the register holds._", ""]
        return lines + rows + [""]

    # srs-end: FR-ARCH-550

    # implements: FR-ARCH-450
    def _silences(self) -> list[str]:
        """What the layer leaves unsaid, named rather than left to read as absence of a problem."""
        claimed: set = set()
        carried: set = set()
        for record in self.records.elements:
            if record.cancelled:
                continue
            claimed |= self.holdings[record.id]
            if not record.designed:
                for path in record.carries:
                    carried.add(path.rstrip("/"))
        lines = ["## What nobody has said", ""]
        silent = [record.id for record in self.records.ordered() if not record.cancelled and not record.interface]
        lines.append(f"- **Parts that declare no interface:** {', '.join(silent) if silent else '_none_'}")
        unassigned = [
            entry["id"]
            for entry in self.model["requirements"]
            if entry.get("status") in arch.APPROVED and entry["id"] not in claimed
        ]
        lines.append(
            f"- **Approved requirements no part answers for:** {', '.join(unassigned) if unassigned else '_none_'}"
        )
        unowned: list[str] = []
        for requirement in self.model["requirements"]:
            if requirement.get("status") not in arch.REALIZED:
                continue
            for path in requirement.get("code") or []:
                if arch.owner_of(path, carried) is None and path not in unowned:
                    unowned.append(path)
        named = ", ".join(f"`{path}`" for path in unowned) if unowned else "_none_"
        lines.append(f"- **Files of a realized requirement no part carries:** {named}")
        lines.append("")
        return lines

    # srs-end: FR-ARCH-450

    def _sources(self) -> list[str]:
        """Where every section of this document came from."""
        lines = [
            "## Where this comes from",
            "",
            "- The parts, their responsibilities and the moves: the records in `arch/`",
            (
                "- The requirements and their titles: the specification, through "
                "the model `srs-dd/tools/srs_cli/read/view_model.py` publishes"
            ),
            "- The disagreement with the code: the architecture checker's own reading",
            "- What the system is: the project's own introduction and overview",
        ]
        if self.rests is not None:
            lines.append("- What the parts stand on: the bets and hypotheses in `grounds/`")
        lines.append("")
        return lines


# srs-end: FR-ARCH-410


# implements: FR-ARCH-410
class ArchDoc:
    """The layer as a document, as a caller asks for it: the markdown, or the same thing as a page."""

    def __init__(self, layer: Layer | None = None) -> None:
        """The document of that layer, or of the one this package is installed in."""
        self.layer = layer if layer is not None else arch.Layer()

    def __repr__(self) -> str:
        """The layer being written about."""
        return f"ArchDoc({self.layer.arch})"

    def report(self, *, html: bool = False, link: str | None = None) -> tuple[str, str, int]:
        """The layer as a document: what a caller redirects, what belongs beside it, and the code.

        The document is the first of the three on its own, in either form, so
        that redirecting it gives the document and not the document with a note
        in its head.
        """
        links, refusal = self._links(html=html, link=link)
        if refusal is not None:
            return refusal
        if not self.layer.present:
            return arch.Arch(self.layer).absent()
        try:
            configuration, model, edges, _units, _stale, _symbols, _stale_symbols = arch.Arch(self.layer).read()
        except arch.SetupError as problem:
            return "", str(problem), 2
        records = arch.Records.read(self.layer)
        aside = ""
        if records.unread:
            aside = (
                f"{len(records.unread):d} record(s) could not be read and are not in this document; "
                "the checker names them."
            )
        document = Document(self.layer, records, model, configuration, edges).text()
        # implements: FR-ARCH-520
        if html:
            drawings = [Drawing.of_parts(records, configuration), Drawing.of_forms(records.shapes)]
            return Page(links, drawings).of(document).rstrip("\n"), aside, 0
        # srs-end: FR-ARCH-520
        return document, aside, 0

    # implements: INV-SPEC-130
    @staticmethod
    def _links(*, html: bool, link: str | None) -> tuple[Links, tuple[str, str, int] | None]:
        """The pages this page will link, or the refusal the caller gets instead."""
        if link is None:
            return Links(), None
        if not link:
            beside = ", ".join(name for name, _label in PAGES if name != OWN)
            return Links(), ("", f"--link needs the page(s) to link: {beside}", 2)
        named, problem = Links.read(link)
        if problem:
            return Links(), ("", problem, 2)
        if not html:
            return Links(), ("", "--link belongs to --html: the markdown form links nothing", 2)
        return named or Links(), None

    # srs-end: INV-SPEC-130


# srs-end: FR-ARCH-410
