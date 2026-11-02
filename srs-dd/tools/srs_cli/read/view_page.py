# SRS-DD-VERSION — the framework release this file came from
# implements: FR-INIT-280
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# srs-end: FR-INIT-280
"""The specification as one page: the cards, the dashboard, the graph and the HTML around them.

Everything the self-contained site is made of, rendered from the model and
returned as text — a `Site` for the whole page and a `Graph` for the drawing
of a selection as an SVG. Writes nothing and reads no specification of its
own: both are the command's.

A module of the engine rather than a plugin, for the reason the model is
one: what renders the specification is written against the reading, and a
plugin is not something another module imports (ADR-0090).
"""

# file implements: FR-VIEW-080, NFR-SPEC-010, CON-SPEC-030

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

from srs_cli.read import check, parse
from srs_cli.read.view_model import INCOMING_LABEL, Baselines, Decisions, by_id, formatted

LINK_FIELDS = check.LINK_FIELDS
STATUSES = check.STATUSES
ROOT = check.ROOT


# Beyond this the layered graph stops being readable; what is dropped is
# always stated on the page rather than silently cut.
GRAPH_NODE_LIMIT = 150

# An identifier carries its area in the middle, so one that has an area has more than two
# segments; a marker that pairs leaves the text in at least three pieces; and a comparison
# between baselines needs two of them.
SEGMENTS_BEFORE_AREA = 2
PAIRED_PIECES = 3
COMPARABLE_BASELINES = 2

# implements: IF-SPEC-050, INV-SPEC-130
# The published set, copied from the Published pages table of the standard; a suite holds this
# copy to it. OWN is this page's place in the set: a page is not linked to itself.
PAGES = (
    ("index.html", "the specification"),
    ("arch.html", "the architecture document"),
    ("grounds.html", "the grounds dashboard"),
)
OWN = "index.html"


def nav(named: tuple | list) -> str:
    """The links to the other pages of the set, in the set's own order.

    Exactly what the caller named: nothing where it named nothing, and no
    page that is not in the set.
    """
    held = [(name, label) for name, label in PAGES if name in named]
    if not held:
        return ""
    parts = []
    for index, (name, label) in enumerate(held):
        if index:
            parts.append('<span class="sep">\u00b7</span>')
        parts.append(f'<a href="{esc(name)}">{esc(label)}</a>')
    return '<nav class="pages">{}</nav>'.format("".join(parts))


def read_links(value: str) -> tuple[list[str] | None, str]:
    """The names a caller gave, or a sentence saying what is wrong with them."""
    named, known = [], dict(PAGES)
    for name in (part.strip() for part in value.split(",")):
        if not name:
            continue
        if name == OWN:
            return None, (f"{name} is this page itself; name the pages beside it")
        if name not in known:
            return None, (
                "{} is not one of the published pages: {}".format(name, ", ".join(n for n, _l in PAGES if n != OWN))
            )
        if name not in named:
            named.append(name)
    return named, ""


# srs-end: IF-SPEC-050, INV-SPEC-130


# --------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------

# implements: FR-VIEW-390
CSS = """
:root {
  --bg: #ffffff; --fg: #1a1d21; --muted: #6b7280; --line: #e2e5e9;
  --panel: #f7f8fa; --accent: #2c5fd0; --mark: #fff3b0;
  --draft: #b45309; --deferred: #6d28d9; --partial: #0e7490;
  --implemented: #15803d; --superseded: #6b7280; --withdrawn: #9f1239;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #14171a; --fg: #e6e8ea; --muted: #9aa3ad; --line: #2a2f36;
    --panel: #1b1f24; --accent: #7aa2f7; --mark: #4a3f14;
    --draft: #f59e0b; --deferred: #a78bfa; --partial: #22d3ee;
    --implemented: #4ade80; --superseded: #9aa3ad; --withdrawn: #fb7185;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--fg);
  font: 15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
        Helvetica, Arial, sans-serif;
}
code, pre { font-family: ui-monospace, SFMono-Regular, Menlo,
  Consolas, monospace; font-size: 0.9em; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
header {
  border-bottom: 1px solid var(--line); padding: 14px 20px;
  display: flex; flex-wrap: wrap; gap: 14px; align-items: baseline;
}
header h1 { font-size: 17px; margin: 0; }
nav.pages { font-size: 13px; margin: .2rem 0 .1rem; }
nav.pages a { color: var(--accent); }
nav.pages .sep { color: var(--muted); padding: 0 .35rem; }
header .counts { color: var(--muted); font-size: 13px; }
nav { margin-left: auto; display: flex; gap: 6px; }
nav button {
  font: inherit; font-size: 13px; padding: 4px 12px; cursor: pointer;
  background: var(--panel); color: var(--fg);
  border: 1px solid var(--line); border-radius: 6px;
}
nav button[aria-selected="true"] { background: var(--accent); color: #fff;
  border-color: var(--accent); }
.layout { display: flex; align-items: flex-start; }
aside {
  width: 250px; flex: none; padding: 16px; border-right: 1px solid var(--line);
  position: sticky; top: 0; max-height: 100vh; overflow-y: auto;
}
main { flex: 1; padding: 16px 20px; min-width: 0; }
#search {
  width: 100%; font: inherit; padding: 6px 8px; border-radius: 6px;
  border: 1px solid var(--line); background: var(--bg); color: var(--fg);
}
aside h2 {
  font-size: 11px; text-transform: uppercase; letter-spacing: .07em;
  color: var(--muted); margin: 18px 0 6px;
}
.chip {
  display: inline-block; font-size: 12px; padding: 2px 8px; margin: 2px 2px 2px 0;
  border: 1px solid var(--line); border-radius: 999px; cursor: pointer;
  background: var(--panel); color: var(--fg); user-select: none;
}
.chip[aria-pressed="true"] { background: var(--accent); color: #fff;
  border-color: var(--accent); }
.chip .n { color: var(--muted); }
.chip[aria-pressed="true"] .n { color: #dbe4f7; }
aside ul { list-style: none; margin: 0; padding: 0; }
aside li { font-size: 13px; margin: 3px 0; word-break: break-all; }
article {
  border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px;
  margin-bottom: 12px; background: var(--panel);
}
article.superseded { opacity: .6; }
article h3 { margin: 0 0 6px; font-size: 15px; }
article h3 .id { font-family: ui-monospace, monospace; }
.badge {
  font-size: 11px; padding: 1px 7px; border-radius: 999px; margin-left: 6px;
  border: 1px solid currentColor; white-space: nowrap;
}
.st-draft { color: var(--draft); }
.st-deferred { color: var(--deferred); }
.st-partial { color: var(--partial); }
.st-implemented { color: var(--implemented); }
.st-superseded { color: var(--superseded); }
.st-withdrawn { color: var(--withdrawn); }
.badge.new { background: var(--implemented); color: #fff; border-color: transparent; }
.badge.changed { background: var(--draft); color: #fff; border-color: transparent; }
.notation { color: var(--muted); font-size: 12px; margin: 0 0 14px; max-width: 70ch; }
.notation b { color: var(--fg); font-weight: 600; }
.where { color: var(--muted); font-size: 12px; }
.statement { margin: 8px 0; }
.statement .modal { background: var(--mark); padding: 0 3px; border-radius: 3px; }
.rationale { color: var(--muted); font-size: 14px; margin: 8px 0; }
.links { display: grid; grid-template-columns: auto auto 1fr; gap: 2px 10px;
  font-size: 13px; margin-top: 8px; }
.links .rel { color: var(--muted); }
.banner {
  border: 1px solid var(--draft); color: var(--draft); border-radius: 8px;
  padding: 10px 14px; margin-bottom: 14px; font-size: 14px;
}
table { border-collapse: collapse; font-size: 14px; }
th, td { text-align: left; padding: 4px 14px 4px 0; }
th { color: var(--muted); font-weight: 600; font-size: 12px;
  text-transform: uppercase; letter-spacing: .05em; }
section h2 { font-size: 15px; margin: 22px 0 8px; }
.scroll { overflow-x: auto; max-width: 100%; }
.graph text { font-family: ui-monospace, monospace; font-size: 11px;
  fill: var(--fg); }
/* The status is the node's colour. `currentColor` picks it up from
   the st-* class the node already carries; a stroke named here would
   win against it, which is how the class sat on every node for two
   releases without colouring anything. */
.graph .node rect { fill: currentColor; fill-opacity: .13;
  stroke: currentColor; }
.graph .node.dim { opacity: .2; }
/* The backdrop is decoration and must not take the click: catching it
   folded a whole area away when the reader clicked between two boxes. */
.graph .lane-band { fill: var(--fg); fill-opacity: .045;
  pointer-events: none; }
.graph .lane-name { fill: var(--muted); font-size: 12px;
  pointer-events: none; }
.graph .lane-head { fill: var(--fg); fill-opacity: .08; cursor: pointer; }
.graph .lane-head:hover { fill-opacity: .16; }
.graph .lane.collapsed .lane-band { fill-opacity: .13; }
.graph .node.folded, .graph .edge.folded { display: none; }
/* The rail is beside the drawing, not on top of it: floated over the
   canvas both legends covered the first column and the reader panned the
   graph out from under them to read it. Stacked rather than in a row,
   because a legend is a list. */
.stage { display: flex; gap: 10px; align-items: stretch; }
#graph-svg { display: block; flex: 1 1 auto; min-width: 0; height: 70vh; min-height: 320px; cursor: grab; touch-action: none; user-select: none; -webkit-user-select: none; }
#graph-rail { flex: 0 0 170px; display: flex; flex-direction: column;
  gap: 10px; font-size: 12px; max-height: 70vh; overflow-y: auto; }
#graph-rail > div { background: var(--panel); border: 1px solid var(--line);
  border-radius: 4px; padding: 6px 8px; }
#graph-controls { display: flex; flex-direction: column;
  align-items: stretch; gap: 6px; }
#graph-controls label { display: flex; flex-direction: column; gap: 2px;
  color: var(--muted); }
#graph-controls select { font: inherit; font-size: 12px; width: 100%; }
#graph-legend { display: flex; flex-direction: column; gap: 3px; }
#graph-legend .legend-title { margin: 0 0 1px; color: var(--muted);
  text-transform: uppercase; letter-spacing: .05em; font-size: 10px; }
#graph-legend .key { display: flex; align-items: center; gap: 6px;
  white-space: nowrap; }
/* The swatch takes the status colour from the key's own class, the same
   way a node's box does — one palette, named in one place. */
#graph-legend .key .dot { width: 10px; height: 10px; border-radius: 2px;
  flex: none; background: currentColor; opacity: .85; }
#graph-legend .swatch { flex: none; }
.graph .node.out, .graph .edge.out { display: none; }
#graph-reset { font: inherit; font-size: 12px; padding: 3px 8px; cursor: pointer; background: var(--panel); color: var(--fg); border: 1px solid var(--line); border-radius: 4px; }
@media (max-width: 720px) {
  .stage { flex-direction: column; }
  #graph-rail { flex: none; max-height: none; flex-direction: row;
    flex-wrap: wrap; }
}
#graph-svg:active { cursor: grabbing; }
#graph-svg.focused .node, #graph-svg.focused .edge { opacity: .25; }
#graph-svg.focused .node.sel, #graph-svg.focused .node.lit,
#graph-svg.focused .edge.lit { opacity: 1; }
.graph .node.sel rect { stroke-width: 2.5; }
.graph .edge.lit { stroke: var(--fg); stroke-width: 2; }
.graph .edge { stroke: var(--muted); fill: none; }
.graph .edge.refines { stroke-dasharray: 6 3; }
.graph .edge.depends_on { stroke-dasharray: 2 3; }
.graph .edge.conflicts_with { stroke-dasharray: 8 3 2 3; }
footer { border-top: 1px solid var(--line); margin-top: 24px; padding: 12px 20px;
  color: var(--muted); font-size: 12px; }
[hidden] { display: none !important; }
@media print {
  aside, nav, .banner { display: none; }
  body { font-size: 11pt; }
  article { break-inside: avoid; border-color: #ccc; background: none; }
  #view-dash, #view-graph { display: block !important; }
}
.key.kind { cursor: pointer; user-select: none; border-radius: 4px; }
.key.kind[aria-pressed="false"] { opacity: .35; }
"""
# srs-end: FR-VIEW-390

# A class on the drawing rather than a style per edge, since the script rebuilds edges
# when an area folds; generated from LINK_FIELDS so no kind arrives unhideable.
EDGE_HIDE_CSS = "".join(f"#graph-svg.hide-{field} .edge.{field} {{ display: none; }}\n" for field in LINK_FIELDS)

JS = """
(function () {
  var cards = Array.prototype.slice.call(
    document.querySelectorAll('article[data-id]'));
  var gsvg = document.getElementById('graph-svg');
  if (gsvg) {
    var stage = document.getElementById('graph-stage');
    var NW = +gsvg.dataset.nw, NH = +gsvg.dataset.nh;
    var view = { x: 0, y: 0, k: 1 };
    var edges = Array.prototype.slice.call(gsvg.querySelectorAll('path.edge'));
    var nodes = {};
    Array.prototype.forEach.call(gsvg.querySelectorAll('g.node'), function (g) {
      nodes[g.dataset.id] = g;
    });

    // applyView, not apply: the filters declare an `apply` of their own
    // at the top level of this script, and a function declared inside a
    // block is also assigned to the enclosing function's binding of the
    // same name (Annex B). Two functions named `apply` meant every filter
    // click moved the graph instead of filtering, silently, for as long
    // as both existed.
    function applyView() {
      stage.setAttribute('transform', 'translate(' + view.x + ',' + view.y
        + ') scale(' + view.k + ')');
    }

    // Screen pixels per viewBox unit. The canvas fills its panel, so this
    // is whatever the browser chose when fitting the viewBox — without it
    // a drag of ten pixels would move a node by ten user units, which is
    // only the same thing by accident.
    function unit() {
      var m = gsvg.getScreenCTM();
      return m && m.a ? m.a : 1;
    }

    // A point needs the whole inverse, not just the scale: the drawing is
    // centred in the panel, so there is a margin between the element's
    // corner and the viewBox origin — and it is most of the panel when a
    // wide graph sits in a tall one.
    function toDrawing(clientX, clientY) {
      var m = gsvg.getScreenCTM();
      if (!m) { return { x: 0, y: 0 }; }
      var i = m.inverse();
      return { x: clientX * i.a + clientY * i.c + i.e,
               y: clientX * i.b + clientY * i.d + i.f };
    }

    // The same three rules as edge_path() in the generator: within a lane
    // the two boxes share an x, so the edge leaves the right-hand side and
    // bows out past what sits between them; across lanes it leaves the
    // side facing the other lane. Both copies have to agree — collapsing
    // an area recomputes an edge, and one that changed shape while the
    // reader was watching would read as a different link.
    var BOW_MAX = 34;
    function edgePath(a, b) {
      var ax = +a.dataset.x, ay = +a.dataset.y;
      var bx = +b.dataset.x, by = +b.dataset.y;
      var am = ay + NH / 2, bm = by + NH / 2;
      if (a.dataset.area === b.dataset.area) {
        var side = ax + NW;
        var out = side + Math.min(BOW_MAX,
          14 + Math.floor(Math.abs(ay - by) / 5));
        return 'M ' + side + ' ' + am + ' Q ' + out + ' ' + ((am + bm) / 2)
          + ' ' + side + ' ' + bm;
      }
      if (bx > ax) {
        return 'M ' + (ax + NW) + ' ' + am + ' L ' + bx + ' ' + bm;
      }
      return 'M ' + ax + ' ' + am + ' L ' + (bx + NW) + ' ' + bm;
    }

    function redraw(id) {
      edges.forEach(function (path) {
        if (path.dataset.from !== id && path.dataset.to !== id) { return; }
        var a = nodes[path.dataset.from], b = nodes[path.dataset.to];
        if (!a || !b) { return; }
        path.setAttribute('d', edgePath(a, b));
      });
    }

    gsvg.addEventListener('wheel', function (e) {
      e.preventDefault();
      var at = toDrawing(e.clientX, e.clientY);
      var k = Math.min(4, Math.max(0.2, view.k * (e.deltaY < 0 ? 1.1 : 1 / 1.1)));
      view.x = at.x - (at.x - view.x) * (k / view.k);
      view.y = at.y - (at.y - view.y) * (k / view.k);
      view.k = k;
      applyView();
    }, { passive: false });

    // Pointer events, not mouse ones: the same code then works for a
    // finger and a pen, and the CSS turns native scrolling off in
    // exchange — which would leave a touch device with no way to move
    // the graph at all if only mice were handled.
    //
    // A drag is a movement past a threshold, not any movement at all:
    // pressing a mouse button nudges the pointer a pixel or two, and
    // counting that as a drag swallows the click it belongs to.
    //
    // The capture is taken when that threshold is crossed and not before,
    // and this is the whole reason a click ever reaches a node or a lane
    // header. While an element holds the pointer capture the browser
    // dispatches the click to *that* element rather than to the descendant
    // under the cursor — so capturing on pointerdown sent every click to
    // the canvas, and the handlers on the nodes and the headers, being
    // below it, were never reached. Nothing reported it: the click still
    // fired, at the wrong element, and no suite here exercises a gesture
    // (see specs/91-open-issues.md). The capture is only needed to keep a
    // drag alive once the pointer leaves the canvas, which cannot happen
    // before the pointer has moved.
    var DRAG_SLOP = 4;
    var held = null, last = null, from = null, moved = false;
    gsvg.addEventListener('pointerdown', function (e) {
      held = 'stage';
      last = { x: e.clientX, y: e.clientY };
      from = { x: e.clientX, y: e.clientY };
      moved = false;
      // No preventDefault here: cancelling pointerdown suppresses the
      // compatibility mouse events, and with them the click that opens a
      // requirement. Scrolling is held off by touch-action in the CSS,
      // and selection by user-select.
    });
    gsvg.addEventListener('pointermove', function (e) {
      if (!held) { return; }
      var dx = e.clientX - last.x, dy = e.clientY - last.y;
      if (!moved && Math.abs(e.clientX - from.x)
          + Math.abs(e.clientY - from.y) > DRAG_SLOP) {
        moved = true;
        if (gsvg.setPointerCapture) { gsvg.setPointerCapture(e.pointerId); }
      }
      last = { x: e.clientX, y: e.clientY };
      var px = unit();
      view.x += dx / px; view.y += dy / px; applyView();
    });
    function release(e) {
      held = null;
      if (e && e.pointerId !== undefined
          && gsvg.hasPointerCapture(e.pointerId)) {
        gsvg.releasePointerCapture(e.pointerId);
      }
    }
    gsvg.addEventListener('pointerup', release);
    gsvg.addEventListener('pointercancel', release);

    // Collapsing an area is what pulling a node aside used to be: with a
    // lane for an area, what stands in front of the thing being read is a
    // whole column, and moving one box out of nineteen achieves
    // nothing. The members fold onto the lane's header and their edges
    // are recomputed from where they now sit, so an area keeps
    // showing what it is attached to while its contents are out of the
    // way. An edge with both ends inside a folded lane has nothing left
    // to say and goes with them.
    function foldEdges() {
      edges.forEach(function (path) {
        var a = nodes[path.dataset.from], b = nodes[path.dataset.to];
        path.classList.toggle('folded', !!(a && b
          && a.classList.contains('folded')
          && b.classList.contains('folded')));
      });
    }
    // The band shrinks with the column: a lane that hid its members but
    // kept its full height would leave an empty stripe where the reader
    // asked for the space back, and "a single block" is what the
    // requirement says.
    var LANE_FOLD_H = 44;
    var laneList = Array.prototype.slice.call(gsvg.querySelectorAll('g.lane'));
    function setLane(lane, folded) {
      lane.classList.toggle('collapsed', folded);
      var band = lane.querySelector('.lane-band');
      if (band) {
        band.setAttribute('height', folded ? LANE_FOLD_H : lane.dataset.h);
      }
      var name = lane.dataset.area;
      Object.keys(nodes).forEach(function (id) {
        var g = nodes[id];
        if (g.dataset.area !== name) { return; }
        g.classList.toggle('folded', folded);
        g.dataset.x = folded ? lane.dataset.x : g.dataset.x0;
        g.dataset.y = folded ? lane.dataset.y : g.dataset.y0;
        redraw(id);
      });
    }
    laneList.forEach(function (lane) {
      lane.addEventListener('click', function () {
        // Same guard the nodes carry: a pan that happens to end over a
        // header must not fold the column the reader was dragging past.
        if (moved) { moved = false; return; }
        setLane(lane, !lane.classList.contains('collapsed'));
        foldEdges();
      });
    });

    // Narrowing to a root and a radius. A drawing of everything is the
    // one view a specification of any size cannot use; the tools that
    // solve this converge on the same answer, a root and a distance
    // from it.
    var rootSel = document.getElementById('graph-root');
    var depthSel = document.getElementById('graph-depth');
    var neighbours = {};
    edges.forEach(function (p) {
      var a = p.dataset.from, b = p.dataset.to;
      (neighbours[a] = neighbours[a] || []).push(b);
      (neighbours[b] = neighbours[b] || []).push(a);
    });

    function narrow() {
      var root = rootSel ? rootSel.value : '';
      if (!root) {
        Object.keys(nodes).forEach(function (id) {
          nodes[id].classList.remove('out');
        });
        edges.forEach(function (p) { p.classList.remove('out'); });
        return;
      }
      var limit = depthSel ? +depthSel.value : 2;
      var seen = {}, frontier = [root], step = 0;
      seen[root] = true;
      while (step < limit) {
        var next = [];
        frontier.forEach(function (id) {
          (neighbours[id] || []).forEach(function (other) {
            if (!seen[other]) { seen[other] = true; next.push(other); }
          });
        });
        frontier = next;
        step += 1;
      }
      Object.keys(nodes).forEach(function (id) {
        nodes[id].classList.toggle('out', !seen[id]);
      });
      edges.forEach(function (p) {
        p.classList.toggle('out',
          !(seen[p.dataset.from] && seen[p.dataset.to]));
      });
    }
    if (rootSel) { rootSel.addEventListener('change', narrow); }
    if (depthSel) { depthSel.addEventListener('change', narrow); }

    var reset = document.getElementById('graph-reset');
    if (reset) {
      reset.addEventListener('click', function () {
        view = { x: 0, y: 0, k: 1 };
        applyView();
        // Where it started includes the columns that were folded away: a
        // reader who has hidden four areas and cannot find the button that
        // brings them back is worse off than before they folded anything.
        laneList.forEach(function (lane) { setLane(lane, false); });
        // And the kinds of link left out, for the same reason and with the
        // same trap: a dimmed swatch is easy to miss.
        Array.prototype.forEach.call(
          document.querySelectorAll('.key.kind'), function (key) {
            key.setAttribute('aria-pressed', 'true');
            gsvg.classList.remove('hide-' + key.dataset.kind);
          });
        foldEdges();
      });
    }

    // Hovering a node lights what it links to and what links to it; the
    // rest dims, which is the whole reason to point at one rather than
    // squint. The click is left to open the requirement itself.
    function light(node) {
      gsvg.classList.toggle('focused', !!node);
      Object.keys(nodes).forEach(function (id) {
        nodes[id].classList.remove('sel', 'lit');
      });
      edges.forEach(function (p) { p.classList.remove('lit'); });
      if (!node) { return; }
      var id = node.dataset.id;
      node.classList.add('sel');
      edges.forEach(function (p) {
        if (p.dataset.from !== id && p.dataset.to !== id) { return; }
        p.classList.add('lit');
        var other = p.dataset.from === id ? p.dataset.to : p.dataset.from;
        if (nodes[other]) { nodes[other].classList.add('lit'); }
      });
    }

    Object.keys(nodes).forEach(function (id) {
      var g = nodes[id];
      // Not while a drag is under way: the pointer sweeps over half the
      // graph on its way, and the highlight would strobe.
      g.addEventListener('pointerenter', function () {
        if (!held) { light(g); }
      });
      g.addEventListener('pointerleave', function () {
        if (!held) { light(null); }
      });
      g.addEventListener('click', function () {
        if (moved) { moved = false; return; }
        location.hash = id;
        jump();        // hashchange stays silent when the hash repeats
      });
    });
  }

  var baseNode = document.getElementById('baselines-data');
  var baselines = baseNode ? JSON.parse(baseNode.textContent || '[]') : [];
  var LIST_FIELDS = ['code', 'tests', 'derives_from', 'depends_on', 'refines',
                     'conflicts_with', 'exempt'];
  var FLAT_FIELDS = ['title', 'status', 'verification', 'statement',
                     'superseded_by'];

  function snapshotAt(index) {
    var state = {};
    for (var i = 0; i <= index; i++) {
      var step = baselines[i];
      if (step.full) { Object.keys(step.full).forEach(function (id) {
        state[id] = step.full[id]; }); continue; }
      (step.drop || []).forEach(function (id) { delete state[id]; });
      Object.keys(step.put || {}).forEach(function (id) {
        state[id] = step.put[id]; });
    }
    return state;
  }

  function compareBaselines(from, to) {
    var a = snapshotAt(from), b = snapshotAt(to);
    var added = [], removed = [], changed = [];
    Object.keys(b).sort().forEach(function (id) {
      if (!(id in a)) { added.push([id, b[id].title]); return; }
      var fields = [];
      FLAT_FIELDS.forEach(function (f) {
        if (a[id][f] !== b[id][f]) fields.push(f);
      });
      LIST_FIELDS.forEach(function (f) {
        // JSON rather than a joined separator. The separator used to
        // be a unicode escape for NUL, written for JavaScript and
        // eaten by the Python string that carries this script, so the
        // page shipped with real NUL bytes in it — enough for grep,
        // diff and every editor to call it binary.
        if (JSON.stringify(a[id][f]) !== JSON.stringify(b[id][f])) {
          fields.push(f);
        }
      });
      if (fields.length) changed.push([id, b[id].title, fields]);
    });
    Object.keys(a).sort().forEach(function (id) {
      if (!(id in b)) removed.push([id, a[id].title]);
    });
    return { added: added, removed: removed, changed: changed };
  }

  function renderBaselines() {
    var fromSel = document.getElementById('base-from');
    var toSel = document.getElementById('base-to');
    var out = document.getElementById('base-result');
    if (!fromSel || !toSel || !out) { return; }
    var from = parseInt(fromSel.value, 10), to = parseInt(toSel.value, 10);
    var d = compareBaselines(from, to);
    var html = '<p>' + baselines[from].version + ' → ' + baselines[to].version
      + ': ' + d.added.length + ' added, ' + d.removed.length + ' removed, '
      + d.changed.length + ' changed.</p>';
    function block(title, rows, render) {
      if (!rows.length) { return ''; }
      return '<h3>' + title + '</h3><ul>'
        + rows.map(render).join('') + '</ul>';
    }
    html += block('Added', d.added, function (r) {
      return '<li><a href="#' + r[0] + '"><code>' + r[0] + '</code></a> '
        + r[1] + '</li>';
    });
    html += block('Removed', d.removed, function (r) {
      return '<li><code>' + r[0] + '</code> ' + r[1] + '</li>';
    });
    html += block('Changed', d.changed, function (r) {
      return '<li><a href="#' + r[0] + '"><code>' + r[0] + '</code></a> '
        + r[1] + ' — ' + r[2].join(', ') + '</li>';
    });
    out.innerHTML = html;
  }

  if (baselines.length > 1) {
    var fromSel = document.getElementById('base-from');
    var toSel = document.getElementById('base-to');
    fromSel.value = String(baselines.length - 2);
    toSel.value = String(baselines.length - 1);
    fromSel.addEventListener('change', renderBaselines);
    toSel.addEventListener('change', renderBaselines);
    renderBaselines();
  }

  var search = document.getElementById('search');
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var shown = document.getElementById('shown');
  var active = {};

  function passes(card) {
    for (var key in active) {
      if (!active[key].size) continue;
      if (!active[key].has(card.dataset[key])) return false;
    }
    var q = search.value.trim().toLowerCase();
    return !q || card.dataset.search.indexOf(q) !== -1;
  }

  function apply() {
    var visible = 0, live = {};
    cards.forEach(function (card) {
      var ok = passes(card);
      card.hidden = !ok;
      if (ok) { visible++; live[card.dataset.id] = true; }
    });
    if (shown) shown.textContent = visible;
    document.querySelectorAll('.graph .node').forEach(function (node) {
      node.classList.toggle('dim', !live[node.dataset.id]);
    });
  }

  chips.forEach(function (chip) {
    var key = chip.dataset.key;
    active[key] = active[key] || new Set();
    chip.addEventListener('click', function () {
      var on = chip.getAttribute('aria-pressed') === 'true';
      chip.setAttribute('aria-pressed', on ? 'false' : 'true');
      if (on) active[key].delete(chip.dataset.value);
      else active[key].add(chip.dataset.value);
      apply();
    });
    chip.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        chip.click();
      }
    });
  });

  // Leaving a kind of link out of the drawing. The class goes on the
  // svg, not on the edges: folding an area rebuilds them.
  Array.prototype.forEach.call(
    document.querySelectorAll('.key.kind'), function (key) {
      var kind = key.dataset.kind;
      key.addEventListener('click', function () {
        var drawn = key.getAttribute('aria-pressed') === 'true';
        key.setAttribute('aria-pressed', drawn ? 'false' : 'true');
        if (gsvg) gsvg.classList.toggle('hide-' + kind, drawn);
      });
      key.addEventListener('keydown', function (event) {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          key.click();
        }
      });
    });

  search.addEventListener('input', apply);

  var tabs = Array.prototype.slice.call(document.querySelectorAll('nav button'));
  function showView(name) {
    tabs.forEach(function (tab) {
      var on = tab.dataset.view === name;
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
      document.getElementById(tab.dataset.view).hidden = !on;
    });
  }
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () { showView(tab.dataset.view); });
  });

  // Following links in both directions is the point of this page, and a
  // link is followed from wherever the reader happens to be. The card it
  // names lives in one view and may be hidden by a filter; both are this
  // function's business, whichever view the reader came from.
  function jump() {
    var id = location.hash.replace(/^#/, '');
    if (!id) return;
    var card = cards.filter(function (c) { return c.dataset.id === id; })[0];
    if (!card) return;
    showView('view-reqs');
    if (card.hidden) {
      search.value = '';
      chips.forEach(function (chip) {
        chip.setAttribute('aria-pressed', 'false');
        active[chip.dataset.key].delete(chip.dataset.value);
      });
      apply();
    }
    if (card.scrollIntoView) card.scrollIntoView();
  }
  window.addEventListener('hashchange', jump);

  apply();
  jump();
})();
"""


def esc(text: str | None) -> str:
    """That text as it goes into the page: escaped, quotes and all, and "" where there is none."""
    return html.escape(text or "", quote=True)


def render_inline(text: str, modal_pattern: re.Pattern | None) -> str:
    """A deliberately partial Markdown renderer.

    Escaping, the modal verb, **strong**, *em*, `code` and paragraphs —
    anything else shows up literally.

    The modal verb goes first: its pattern matches the asterisks, so after **strong** became
    <strong> it would never match again.
    """
    text = esc(text)
    if modal_pattern is not None:
        text = modal_pattern.sub(lambda m: '<strong class="modal">{}</strong>'.format(m.group(0).strip("*")), text)
    text = "".join(part if index % 2 == 0 else f"<code>{part}</code>" for index, part in enumerate(text.split("`")))
    text = _pair(text, "**", "strong")
    text = _pair(text, "*", "em")
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    return "".join("<p>{}</p>".format(p.replace("\n", " ")) for p in paragraphs)


def _pair(text: str, marker: str, tag: str) -> str:
    """Every pair of that marker as that tag; an unclosed one is left as the text it is."""
    pieces = text.split(marker)
    if len(pieces) < PAIRED_PIECES:
        return text
    result = []
    for index, piece in enumerate(pieces):
        if index % 2 == 1 and index != len(pieces) - 1:
            result.append(f"<{tag}>{piece}</{tag}>")
        else:
            result.append(piece)
    return "".join(result)


# implements: FR-VIEW-310
class Links:
    """Paths become links twice over: relative, so the page works from file://, and repository ones where one is set.

    A page written outside the repository gets absolute file:// URLs
    instead.
    """

    def __init__(self, model: dict, out_dir: Path | str) -> None:
        """Links from a page written in that directory, for that reading of the specification."""
        self.repo_url = model["repo_url"]
        # One resolved pair for both: mixing resolved and unresolved sides is how a symlinked
        # root produces links out of the repository.
        self.prefix = self._prefix(ROOT.resolve(), Path(out_dir).resolve())

    def __repr__(self) -> str:
        """What every link to a file of the repository begins with."""
        return f"Links({self.prefix})"

    @staticmethod
    def _prefix(root: Path, here: Path) -> str:
        """What a link to a file of the repository begins with, from a page written there."""
        try:
            back = here.relative_to(root)
        except ValueError:
            return "file://" + quote(str(root))
        return "/".join([".."] * len(back.parts)) if back.parts else "."

    def local(self, path: str) -> str:
        """That file as a link relative to the page, which works from `file://`."""
        return f"{self.prefix}/{quote(path)}"

    def href(self, path: str, line: int | None = None) -> str:
        """That file as the link the page carries: its place in the repository where one is set."""
        if self.repo_url:
            anchor = f"#L{line}" if line else ""
            return f"{self.repo_url}/{quote(path)}{anchor}"
        return self.local(path)


# srs-end: FR-VIEW-310


# implements: FR-VIEW-230
# The verification letters in the standard's own words and order: a letter is not a
# word, and this page reaches a reader who has neither file to look it up in.
# implements: FR-VIEW-390
METHODS = (("T", "test"), ("D", "demonstration"), ("I", "inspection"), ("A", "analysis"))
# srs-end: FR-VIEW-390
# srs-end: FR-VIEW-230
METHOD_WORD = dict(METHODS)


# implements: FR-VIEW-230
def notation_legend() -> str:
    """What every mark on a requirement card stands for."""
    letters = "".join(f"<b>{key}</b> {word}, " for key, word in METHODS)
    return (
        '<p class="notation">Each requirement below carries its status, '
        f"and how conformance is checked as a single letter — {letters}"
        "<b>?</b> where none is declared. Every other badge spells "
        "itself: a status says its own name, and a change badge says "
        "what changed.</p>"
    )


# srs-end: FR-VIEW-230


# implements: FR-VIEW-410
def file_key(path: str) -> str:
    """The name a requirements file goes by in the filter: its path under specs/.

    Since two areas' `000-999.md` would otherwise merge into one choice.
    """
    prefix = "specs/"
    return path.removeprefix(prefix)


# srs-end: FR-VIEW-410


# --------------------------------------------------------------------
# Graph
# --------------------------------------------------------------------

NODE_W, NODE_H, GAP_X, GAP_Y = 118, 28, 18, 22
# Room above the first row for the lane's name, which is also the control that folds the
# column — a click target, and 26 measured too small in a panel — and the stride that holds
# the widest bow (ADR-0012).
HEADER_H, BOW_MAX = 34, 34
# What a collapsed lane shrinks to, and where folded edges land: at the bottom of that
# block, clear of the name. The page's script carries the height too.
LANE_FOLD_H = 44
LANE_FOLD_Y = LANE_FOLD_H - NODE_H
LANE_STRIDE = NODE_W + GAP_X + BOW_MAX
# The band is drawn wider than its column, so the first one needs room to
# its left or the canvas clips its edge.
LANE_PAD = 8


def svg_escape(text: str) -> str:
    """That text as it goes into the drawing, which is XML and not HTML.

    An unescaped & in a title breaks the whole document, and the HTML text
    escaper is not the same thing.
    """
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _area_of(node: str) -> str:
    """The middle segment of `<TYPE>-<AREA>-<NNN>`.

    The graph is drawn from a model and must not lose a node to a surprise,
    so an identifier of any other shape has no area rather than no place.
    """
    parts = node.split("-")
    return parts[1] if len(parts) > SEGMENTS_BEFORE_AREA else ""


def _row_key(node: str) -> tuple[int, str]:
    """Within a lane: by number, then by identifier.

    The whole string would sort by type first and interleave the numbering.
    """
    parts = node.split("-")
    try:
        return (int(parts[-1]), node)
    except ValueError:
        return (0, node)


def _bow(y_from: float, y_to: float) -> int:
    """How far an intra-lane edge swings out to clear the boxes between its ends.

    The page's script carries this expression too: an edge changing shape
    when an area folds would read as a different link.
    """
    return min(BOW_MAX, 14 + int(abs(y_from - y_to) / 5))


def edge_path(ax: int, ay: int, bx: int, by: int, *, same_lane: bool) -> str:
    """The `d` of one edge, from the child's box to the parent's.

    Within a lane it bows out to clear what lies between, across lanes it
    runs straight; both rules live in the page's script as well.
    """
    a_mid, b_mid = ay + NODE_H / 2, by + NODE_H / 2
    if same_lane:
        side = ax + NODE_W
        out = side + _bow(ay, by)
        return f"M {side} {int(a_mid)} Q {out} {int((a_mid + b_mid) / 2)} {side} {int(b_mid)}"
    if bx > ax:
        return f"M {ax + NODE_W} {int(a_mid)} L {bx} {int(b_mid)}"
    return f"M {ax} {int(a_mid)} L {bx + NODE_W} {int(b_mid)}"


# implements: FR-VIEW-110, FR-VIEW-150, FR-VIEW-160, FR-VIEW-180
# implements: NFR-VIEW-010
class Graph:
    """Every link drawn: a lane per area, a row per requirement.

    Position is arithmetic, so the drawing comes out identical on every run
    (ADR-0012), and whatever falls past the node limit is named on the page
    rather than quietly left out.
    """

    def __init__(self, model: dict) -> None:
        """The layout of that reading: what is drawn, where it sits, and what did not fit."""
        self.model = model
        self.known = by_id(model)
        edges = [
            (entry["id"], target, field)
            for entry in model["requirements"]
            for field in LINK_FIELDS
            for target in entry[field]
            if target in self.known
        ]
        # implements: INV-SPEC-090
        nodes = sorted({rid for edge in edges for rid in edge[:2]}, key=parse.id_key)
        # srs-end: INV-SPEC-090
        # The identifiers, not their count: in sorted order the cut falls at one place in the
        # alphabet, so whole families go at once.
        self.dropped: list[str] = []
        if len(nodes) > GRAPH_NODE_LIMIT:
            self.dropped = nodes[GRAPH_NODE_LIMIT:]
            nodes = nodes[:GRAPH_NODE_LIMIT]
            keep = set(nodes)
            edges = [edge for edge in edges if edge[0] in keep and edge[1] in keep]
        self.nodes, self.edges = nodes, edges
        self.area = {node: _area_of(node) for node in nodes}
        self.lanes = self._lanes()
        self.members = {lane: sorted([n for n in nodes if self.area[n] == lane], key=_row_key) for lane in self.lanes}
        self.position = self._positions()

    def __repr__(self) -> str:
        """How much of the specification the drawing holds."""
        return f"Graph({len(self.nodes)} nodes, {len(self.edges)} edges)"

    def _lanes(self) -> list[str]:
        """The columns: the configured order first, then what it does not name.

        So that no node falls out of the drawing by being in an unexpected area.
        """
        present = set(self.area.values())
        return [a for a in self.model["areas"] if a in present] + sorted(present - set(self.model["areas"]))

    def _positions(self) -> dict[str, tuple[int, int]]:
        """Where each node sits: its area's column, its number's row."""
        position = {}
        for index, lane in enumerate(self.lanes):
            x = LANE_PAD + index * LANE_STRIDE
            for row, node in enumerate(self.members[lane]):
                position[node] = (x, HEADER_H + row * (NODE_H + GAP_Y))
        return position

    def _size(self) -> tuple[int, int]:
        """The canvas, from the nodes it has to hold."""
        return (
            max(x for x, _y in self.position.values()) + NODE_W + BOW_MAX + 2,
            max(y for _x, y in self.position.values()) + NODE_H + 2,
        )

    def _bands(self, height: int) -> str:
        """The columns, drawn first so that a band sits behind everything in it."""
        parts = []
        for index, lane in enumerate(self.lanes):
            x = LANE_PAD + index * LANE_STRIDE
            # Two rectangles: the band is the backdrop and takes no clicks, the head is the control
            # — catching clicks on the band folded an area from the gap between two boxes.
            parts.append(
                '<g class="lane" data-area="{}" data-x="{}" data-y="{}" '
                'data-h="{}">'
                '<rect class="lane-band" x="{}" y="0" width="{}" '
                'height="{}" rx="7"/>'
                '<rect class="lane-head" x="{}" y="0" width="{}" '
                'height="{}" rx="7"><title>{}</title></rect>'
                '<text class="lane-name" x="{}" y="{}" '
                'text-anchor="middle">{} · {}</text></g>'.format(
                    svg_escape(lane),
                    x,
                    LANE_FOLD_Y,
                    height,
                    x - 7,
                    NODE_W + 14,
                    height,
                    x - 7,
                    NODE_W + 14,
                    HEADER_H,
                    svg_escape(f"{lane} — click to fold this column away"),
                    int(x + NODE_W / 2),
                    int(HEADER_H / 2 + 4),
                    svg_escape(lane),
                    len(self.members[lane]),
                )
            )
        return "".join(parts)

    def _links(self) -> str:
        """The edges, each from the child's box to the parent's."""
        parts = []
        for child, parent, field in self.edges:
            if child not in self.position or parent not in self.position:
                continue
            cx, cy = self.position[child]
            px, py = self.position[parent]
            # The kind is always on the edge; nothing marks one as running backwards, since with a
            # lane per area and a row per number no direction is forward.
            parts.append(
                f'<path class="edge {field}" data-from="{svg_escape(child)}" data-to="{svg_escape(parent)}" d="{edge_path(cx, cy, px, py, same_lane=self.area[child] == self.area[parent])}" marker-end="url(#a)"/>'
            )
        return "".join(parts)

    def _boxes(self) -> str:
        """The nodes, each carrying the status of its requirement and where it belongs."""
        parts = []
        for node in self.nodes:
            x, y = self.position[node]
            entry = self.known.get(node, {})
            # x0/y0 is where the node belongs: collapsing an area moves it onto
            # the lane's header and it has to find its way back.
            parts.append(
                '<g class="node st-{}" data-id="{}" data-area="{}" '
                'data-x="{}" data-y="{}" data-x0="{}" data-y0="{}">'
                "<title>{}</title>"
                '<rect x="{}" y="{}" width="{}" height="{}" rx="5"/>'
                '<text x="{}" y="{}" text-anchor="middle">{}</text></g>'.format(
                    svg_escape(entry.get("status", "")),
                    svg_escape(node),
                    svg_escape(self.area[node]),
                    x,
                    y,
                    x,
                    y,
                    svg_escape("{} — {} ({})".format(node, entry.get("title", ""), entry.get("status", ""))),
                    x,
                    y,
                    NODE_W,
                    NODE_H,
                    int(x + NODE_W / 2),
                    int(y + NODE_H / 2 + 4),
                    svg_escape(node),
                )
            )
        return "".join(parts)

    def _rail(self) -> str:
        """What the reader steers the drawing by, and what every mark on it means."""
        options = "".join(f'<option value="{svg_escape(node)}">{svg_escape(node)}</option>' for node in self.nodes)
        # Each swatch carries the very class the drawing uses, so dash and colour cannot drift;
        # colour is not the only channel, every key being named. Pressed means drawn: every
        # kind starts on and a click subtracts it.
        link_keys = "".join(
            '<span class="key kind" role="button" tabindex="0" '
            f'aria-pressed="true" data-kind="{esc(field)}">'
            '<svg class="graph swatch" width="26" height="9" '
            f'aria-hidden="true"><line class="edge {esc(field)}" x1="1" y1="4.5" x2="25" '
            f'y2="4.5"/></svg>{esc(field)}</span>'
            for field in LINK_FIELDS
        )
        status_keys = "".join(
            f'<span class="key st-{esc(status)}"><span class="dot"></span>{esc(status)}</span>' for status in STATUSES
        )
        return (
            '</g></svg><div id="graph-rail"><div id="graph-controls">'
            '<label>around <select id="graph-root">'
            f'<option value="">everything</option>{options}</select></label>'
            '<label>within <select id="graph-depth">'
            '<option value="1">1 link</option>'
            '<option value="2" selected>2 links</option>'
            '<option value="3">3 links</option></select></label>'
            '<button id="graph-reset" type="button">reset view</button>'
            '</div><div id="graph-legend">'
            f'<p class="legend-title">link</p>{link_keys}'
            f'<p class="legend-title">status</p>{status_keys}'
            "</div></div></div>"
        )

    def stage(self) -> str:
        """The drawing with its rail, as the page embeds it, or "" where nothing is linked."""
        if not self.nodes:
            return ""
        width, height = self._size()
        parts = [
            (
                f'<div class="stage"><svg id="graph-svg" class="graph" '
                f'viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet" '
                f'data-nw="{NODE_W}" data-nh="{NODE_H}" '
                f'xmlns="http://www.w3.org/2000/svg">'
            )
        ]
        parts.append('<g id="graph-stage">')
        parts.append(
            '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" '
            'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            '<path d="M0 0 L8 4 L0 8 z" fill="currentColor"/>'
            "</marker></defs>"
        )
        # Lanes first so the band sits behind everything; the header is the
        # control that folds the column away.
        parts.append(self._bands(height))
        parts.append(self._links())
        parts.append(self._boxes())
        parts.append(self._rail())
        return "".join(parts)

    # implements: FR-VIEW-340
    def image(self) -> str:
        """The drawing as one self-contained SVG, or "" where the selection has no edges.

        The stage the page embeds, lifted out of it and given the styles to
        stand alone.
        """
        stage = self.stage()
        if not stage:
            return ""
        start = stage.index("<svg ")
        end = stage.index("</svg>", start) + len("</svg>")
        drawing = stage[start:end]
        # A backdrop the page gives the drawing through CSS and an image has
        # to carry itself; inserted first so that everything draws over it.
        head_end = drawing.index(">") + 1
        stylesheet, background = graph_stylesheet()
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            + drawing[:head_end]
            + "<style>"
            + stylesheet
            + "</style>"
            + f'<rect width="100%" height="100%" fill="{background}"/>'
            + drawing[head_end:]
            + "\n"
        )

    # srs-end: FR-VIEW-340


# srs-end: FR-VIEW-110, FR-VIEW-150, FR-VIEW-160, FR-VIEW-180, NFR-VIEW-010


# --------------------------------------------------------------------
# Page
# --------------------------------------------------------------------

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>__CSS__</style>
</head>
<body>
<header>
  <h1>__TITLE__</h1>
  <div class="counts"><span id="shown">__COUNT__</span> of __COUNT__ \
requirements · __VERSIONS__</div>
  __PAGES__
  <nav>
    <button data-view="view-reqs" aria-selected="true">Requirements</button>
    <button data-view="view-dash" aria-selected="false">Dashboard</button>
    <button data-view="view-graph" aria-selected="false">Graph</button>
    <button data-view="view-base" aria-selected="false">Baselines</button>
  </nav>
</header>
<div class="layout">
<aside>
  <input id="search" type="search" placeholder="search" autocomplete="off">
  __FILTERS__
  <h2>Documents</h2>
  <ul>__DOCUMENTS__</ul>
</aside>
<main>
  __BANNER__
  <section id="view-reqs">__NOTATION____DIFF____CARDS__</section>
  <section id="view-dash" hidden>__DASHBOARD__</section>
  <section id="view-graph" hidden>__GRAPH__</section>
  <section id="view-base" hidden>__BASELINES__</section>
</main>
</div>
<footer>__FOOTER__</footer>
<script id="baselines-data" type="application/json">__BASEDATA__</script>
<script>__JS__</script>
</body>
</html>
"""


RE_CSS_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")


# implements: FR-VIEW-340
def graph_stylesheet() -> tuple[str, str]:
    """The rules the drawing needs, from the page's own stylesheet.

    Rather than a second copy of them.

    Light and only light, on an opaque background: an SVG shown as an image is not told
    what theme surrounds it.
    """
    # Comments out first: a rule written after one would otherwise carry
    # the comment inside its selector and match nothing.
    rules = RE_CSS_RULE.findall(re.sub(r"/\*.*?\*/", "", CSS, flags=re.DOTALL))
    root = next(body for selector, body in rules if selector.strip() == ":root")
    values = dict(re.findall(r"(--[\w-]+):\s*([^;]+);", root))

    # Literal colours: a renderer that does not resolve a custom property draws a node
    # black on black.
    def resolve(body: str) -> str:
        return re.sub(r"var\((--[\w-]+)\)", lambda m: values.get(m.group(1), m.group(0)), body)

    kept = []
    for selector, body in rules:
        name = selector.strip()
        if name.startswith((".graph", ".st-")):
            kept.append(f"{name} {{{resolve(body.strip())}}}")
    return "\n".join(kept), values["--bg"]


# srs-end: FR-VIEW-340


# implements: FR-VIEW-340
def neighbourhood(model: dict, chosen: list) -> list:
    """The selection and every requirement one link away, in either direction.

    One step, because two steps from anything is most of the specification.
    """
    known = by_id(model)
    core = {entry["id"] for entry in chosen}
    wanted = set(core)
    for entry in model["requirements"]:
        targets = {t for field in LINK_FIELDS for t in entry[field]}
        if entry["id"] in core:
            wanted.update(t for t in targets if t in known)
        elif targets & core:
            wanted.add(entry["id"])
    return [entry for entry in model["requirements"] if entry["id"] in wanted]


# srs-end: FR-VIEW-340


# implements: FR-VIEW-060, FR-VIEW-090
class Site:
    """The whole self-contained page, folded out of one reading of the specification.

    Everything the sections are written against is settled when the page is
    made: where a link points, what moved since a revision, which baselines
    there are to compare and which pages stand beside this one.
    """

    def __init__(
        self,
        model: dict,
        out_dir: Path | str,
        diff: dict | None = None,
        baselines: list | None = None,
        named: tuple | list = (),
    ) -> None:
        """A page of that reading, written in that directory.

        How a link is made is the page's own business, so the caller hands
        over a directory rather than the links; `named` are the published
        pages beside this one, which the caller is the only one to know.
        """
        self.model = model
        self.links = Links(model, out_dir)
        self.diff = diff
        self.snapshots = baselines or []
        self.named = named
        self.known = by_id(model)
        # From the log, not the snapshots: which baselines exist is a question the log answers
        # in a checkout too shallow to hold them.
        self.logged = Baselines().logged()
        self.badges = self._badges()

    def __repr__(self) -> str:
        """How much of the specification the page holds."""
        return f"Site({len(self.model['requirements'])} requirements)"

    def _badges(self) -> dict[str, str]:
        """Which requirements a comparison marks, and as what: nothing where none was asked for."""
        marked = {}
        if self.diff:
            for entry in self.diff["added"]:
                marked[entry["id"]] = "new"
            for item in self.diff["changed"]:
                marked[item["entry"]["id"]] = "changed"
        return marked

    # implements: FR-VIEW-130, INV-SPEC-050
    def _relations(self, entry: dict) -> list[tuple[str, str, str]]:
        """Every requirement this one is tied to: the links it carries, and the links to it."""
        rows = [(field, target, "→") for field in LINK_FIELDS for target in entry[field]]
        if entry["superseded_by"]:
            rows.append(("superseded_by", entry["superseded_by"], "→"))
        return rows + [
            (INCOMING_LABEL.get(field, field), source, "←")
            for field, source in self.model["incoming"].get(entry["id"], [])
        ]

    def _ties(self, entry: dict) -> str:
        """Everything the card hangs off the requirement, each as a link a reader can follow."""
        link_html = []
        for label, other, arrow in self._relations(entry):
            target = self.known.get(other)
            status = target["status"] if target else "unknown"
            link_html.append(
                f'<span class="rel">{esc(label)}</span><span>{arrow}</span>'
                f'<span><a href="#{esc(other)}">{esc(other)}</a> <span class="rel">({esc(status)})</span></span>'
            )
        link_html += [
            f'<span class="rel">{field}</span><span></span>'
            f'<span><a href="{esc(self.links.href(path))}"><code>{esc(path)}</code></a></span>'
            for field in ("code", "tests")
            for path in entry[field]
        ]
        # implements: FR-VIEW-425
        # The decisions that name this requirement, from the model's index rather than resolved
        # here, each a link to the record: on a page a number is not something a reader can follow.
        link_html += [
            '<span class="rel">decision</span><span></span>'
            '<span><a href="{}">{} — {}</a> <span class="rel">({})</span></span>'.format(
                esc(self.links.href(decision["path"])),
                esc(decision["id"]),
                esc(decision["title"]),
                esc(decision["status"]),
            )
            for decision in Decisions().naming(entry["id"], self.model.get("decisions") or {})
        ]
        # srs-end: FR-VIEW-425
        # implements: FR-CHK-160
        # An exemption is a claim about this requirement, so it is shown beside
        # it: an excuse nobody can see is an excuse nobody revisits (ADR-0008).
        link_html += [
            f'<span class="rel">exempt</span><span></span><span><code>{esc(name)}</code></span>'
            for name in entry.get("exempt", [])
        ]
        # srs-end: FR-CHK-160
        return "".join(link_html)

    def _card(self, entry: dict) -> str:
        """One requirement as the page carries it.

        What it says, where it is written, and everything it is tied to.
        """
        classes = ["superseded"] if entry["status"] == "superseded" else []
        badge = ""
        state = self.badges.get(entry["id"])
        if state:
            badge = f'<span class="badge {state}">{state}</span>'

        parts = [
            '<article id="{}" data-id="{}" data-status="{}" data-type="{}" '
            'data-area="{}" data-file="{}" data-search="{}"{}>'.format(
                esc(entry["id"]),
                esc(entry["id"]),
                esc(entry["status"]),
                esc(entry["type"]),
                esc(entry["area"]),
                esc(file_key(entry["path"])),  # implements: FR-VIEW-410
                esc(" ".join([entry["id"], entry["title"], entry["statement"], entry["rationale"]]).lower()),
                ' class="{}"'.format(" ".join(classes)) if classes else "",
            )
        ]
        parts.append(
            '<h3><span class="id">{}</span> — {}'
            '<span class="badge st-{}">{}</span>'
            '<span class="badge" title="{}">{}</span>{}</h3>'.format(
                esc(entry["id"]),
                esc(entry["title"]),
                esc(entry["status"] or "unknown"),
                esc(entry["status"] or "unknown"),
                esc(METHOD_WORD.get(entry["verification"], "no method declared")),
                esc(entry["verification"] or "?"),
                badge,
            )
        )
        parts.append(
            '<div class="where"><a href="{}">{}:{}</a></div>'.format(
                esc(self.links.href(entry["path"], entry["line"])), esc(entry["path"]), entry["line"]
            )
        )
        parts.append(
            '<div class="statement">{}</div>'.format(
                render_inline(entry["statement"], check.Configuration.declared().modal)
            )
        )
        if entry["rationale"]:
            parts.append('<div class="rationale">{}</div>'.format(render_inline(entry["rationale"], None)))
        if ties := self._ties(entry):
            parts.append(f'<div class="links">{ties}</div>')
        parts.append("</article>")
        return "".join(parts)

    # srs-end: FR-VIEW-130, INV-SPEC-050

    @staticmethod
    def _chips(key: str, values: list, counts: dict) -> str:
        """One filter's choices, each with how many requirements it holds."""
        return "".join(
            '<span class="chip" role="button" tabindex="0" '
            f'aria-pressed="false" data-key="{key}" data-value="{esc(value)}">{esc(value)} '
            f'<span class="n">{counts[value]}</span></span>'
            for value in values
            if counts.get(value)
        )

    def _filters(self) -> str:
        """Every filter the page offers, counted over the requirements it holds."""
        counts = {"status": {}, "type": {}, "area": {}, "file": {}}
        for entry in self.model["requirements"]:
            counts["status"][entry["status"]] = counts["status"].get(entry["status"], 0) + 1
            counts["type"][entry["type"]] = counts["type"].get(entry["type"], 0) + 1
            counts["area"][entry["area"]] = counts["area"].get(entry["area"], 0) + 1
            name = file_key(entry["path"])  # implements: FR-VIEW-410
            counts["file"][name] = counts["file"].get(name, 0) + 1

        filters = []
        for key, values in (
            ("status", list(STATUSES)),
            ("type", list(self.model["types"])),
            ("area", list(self.model["areas"])),
            ("file", sorted(counts["file"])),
        ):
            extra = [v for v in sorted(counts[key]) if v not in values]
            chips = self._chips(key, values + extra, counts[key])
            if chips:
                filters.append(f"<h2>{key}</h2>{chips}")
        return "".join(filters)

    # implements: FR-VIEW-190, FR-VIEW-200
    def _dashboard(self) -> str:
        """What the specification looks like taken as a whole.

        The statuses counted, and every gap the coverage reading names.
        """
        model = self.model
        counts = {}
        for entry in model["requirements"]:
            counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        rows = "".join(
            f'<tr><td><span class="badge st-{esc(status)}">{esc(status)}</span></td>'
            f"<td>{counts.get(status, 0)}</td></tr>"
            for status in STATUSES
        )

        def listing(entries: list, note: str) -> str:
            """One of the coverage gaps, or the sentence that says there is none."""
            if not entries:
                return "<p>None.</p>"
            items = "".join(
                '<li><a href="#{}">{}</a> {}</li>'.format(esc(e["id"]), esc(e["id"]), esc(e["title"])) for e in entries
            )
            return f"<p>{esc(note)}</p><ul>{items}</ul>"

        untested = [e for e in model["requirements"] if e["status"] in ("implemented", "partial") and not e["tests"]]
        ahead = [e for e in model["requirements"] if e["status"] == "draft" and e["code"]]
        resting, seen_resting = [], set()
        for entry in model["requirements"]:
            if entry["status"] not in ("implemented", "partial"):
                continue
            for field in ("derives_from", "depends_on", "refines"):
                for target in entry[field]:
                    other = self.known.get(target)
                    if other and other["status"] == "draft" and entry["id"] not in seen_resting:
                        seen_resting.add(entry["id"])
                        resting.append(entry)
        orphans = "".join(
            f'<li><a href="{esc(self.links.href(path))}"><code>{esc(path)}</code></a></li>'
            for path in model["orphan_code"]
        )

        return (
            "<h2>Status</h2><table><tr><th>Status</th><th>Requirements</th>"
            "</tr>{}</table>"
            "<h2>Realized without listed tests</h2>{}"
            "<h2>Draft with code — implementation ahead of approval</h2>{}"
            "<h2>Realized but resting on a draft</h2>{}"
            "<h2>Still pointing at a cancelled requirement</h2>{}"
            "<h2>Code files no requirement references ({} of {})</h2>"
            "<ul>{}</ul>"
        ).format(
            rows,
            listing(untested, "Verified by other means, or not yet set up."),
            listing(ahead, "Code exists before approval (SRS-DD-ART-020)."),
            listing(resting, "Approve the parent or revisit the child."),
            self._outlived(),
            len(model["orphan_code"]),
            model["code_total"],
            orphans or "<li>None.</li>",
        )

    # srs-end: FR-VIEW-190, FR-VIEW-200

    # implements: FR-VIEW-210
    def _outlived(self) -> str:
        """What a cancelled requirement left behind.

        Identifiers go out as `href="#<id>"`, so following one reaches its
        card like every other view. `left` rather than `outlived`, which
        names what computes it.
        """
        left = self.model["outlived"]
        parts = [
            '<li><a href="#{}">{}</a> {} — <code>{}</code> <a href="#{}">{}</a></li>'.format(
                esc(item["id"]),
                esc(item["id"]),
                esc(item["title"]),
                esc(item["field"]),
                esc(item["target"]),
                esc(item["target"]),
            )
            for item in left["links"]
        ]
        parts += [
            f'<li><a href="{esc(self.links.href(path))}"><code>{esc(path)}</code></a> — left by a '
            "cancelled requirement, claimed by nothing live</li>"
            for path in left["files"]
        ]
        parts += [
            '<li><a href="{}"><code>{}</code></a> — annotated <a href="#{}">{}</a></li>'.format(
                esc(self.links.href(item["path"])), esc(item["path"]), esc(item["target"]), esc(item["target"])
            )
            for item in left["annotations"]
        ]
        if not parts:
            return "<p>None.</p>"
        return "<p>Cancelling is the one edit whose consequences outlive it.</p><ul>{}</ul>".format("".join(parts))

    # srs-end: FR-VIEW-210

    def _changes(self) -> str:
        """What moved since the revision the caller named, where it named one."""
        diff = self.diff

        def block(title: str, entries: list, sign: str) -> str:
            """One side of the comparison, or the sentence that says nothing is on it."""
            if not entries:
                return f"<h2>{title} (0)</h2><p>None.</p>"
            items = "".join(
                '<li>{} <a href="#{}">{}</a> {}</li>'.format(sign, esc(e["id"]), esc(e["id"]), esc(e["title"]))
                for e in entries
            )
            return f"<h2>{title} ({len(entries)})</h2><ul>{items}</ul>"

        changed = []
        for item in diff["changed"]:
            rows = "".join(
                f"<li><code>{esc(field)}</code>: {esc(formatted(before))} → {esc(formatted(after))}</li>"
                for field, before, after in item["fields"]
            )
            statement = ""
            if item["statement"]:
                statement = '<pre class="scroll">{}</pre>'.format(esc("\n".join(item["statement"])))
            changed.append(
                '<li><a href="#{}">{}</a> {}<ul>{}</ul>{}</li>'.format(
                    esc(item["entry"]["id"]), esc(item["entry"]["id"]), esc(item["entry"]["title"]), rows, statement
                )
            )
        return (
            "<h2>Changes since {}</h2><p>The working tree against the revision.</p>{}{}<h2>Changed ({})</h2>{}"
        ).format(
            esc(diff["rev"]),
            block("Added", diff["added"], "+"),
            block("Removed", diff["removed"], "\u2212"),  # the sign, not a hyphen
            len(diff["changed"]),
            ("<ul>{}</ul>".format("".join(changed))) if changed else "<p>None.</p>",
        )

    # implements: FR-VIEW-100
    def _baselines(self) -> str:
        """The picker and the legend.

        The comparison itself happens in the page, from the snapshots
        embedded beside it.
        """
        snapshots, logged = self.snapshots, self.logged
        if not snapshots:
            if logged:
                # The log reads anywhere; the states it names live in commits a shallow checkout lacks,
                # and silence here would claim the specification has never been frozen.
                return (
                    f"<p><strong>{len(logged)} baselines are recorded</strong> in "
                    "<code>92-baselines.md</code>, and none of them could be "
                    "read here: comparing them needs the repository's "
                    "history, and this page was rendered without it. Check "
                    "out the full history — <code>fetch-depth: 0</code> on "
                    "GitHub Actions, <code>GIT_DEPTH: 0</code> on GitLab "
                    "CI.</p>"
                )
            return (
                "<p>No baselines yet. A baseline is a row in "
                "<code>92-baselines.md</code> and the commit that adds it; "
                "see the Baselines section of the standard.</p>"
            )
        missing = len(logged) - len(snapshots)
        short = (
            f'<p class="hint">{missing} of the {len(logged)} baselines in the log could not '
            "be read from this checkout's history.</p>"
            if missing > 0
            else ""
        )
        options = "".join(
            f'<option value="{index}">{esc(snap["version"])}</option>' for index, snap in enumerate(snapshots)
        )
        if len(snapshots) < COMPARABLE_BASELINES:
            return "<p>One baseline so far (<strong>{}</strong>) — nothing to compare it against yet.</p>{}".format(
                esc(snapshots[-1]["version"]), short
            )
        return (
            short + '<div class="pickers">'
            f'<label>from <select id="base-from">{options}</select></label> '
            f'<label>to <select id="base-to">{options}</select></label>'
            "</div>"
            '<div id="base-result"></div>'
            '<p class="hint">Statements are compared by fingerprint: a '
            "reworded statement shows as a change, its text is not carried "
            "into the page.</p>"
        )

    # srs-end: FR-VIEW-100

    def _banner(self) -> str:
        """What the checker found, where it found anything.

        A page of a broken specification says so at the top rather than
        rendering as if nothing were wrong.
        """
        if not self.model["problems"]:
            return ""
        items = "".join(f"<li>{esc(text)}</li>" for text in self.model["problems"][:10])
        return (
            f'<div class="banner"><strong>{len(self.model["problems"])} problem(s) in the '
            "specification.</strong> Run <code>srs-dd/spec check</code> "
            f"for the full report.<ul>{items}</ul></div>"
        )

    def _graph(self) -> str:
        """The drawing with the words a reader needs to make sense of it, and what was left out."""
        graph = Graph(self.model)
        stage = graph.stage()
        if not stage:
            return "<p>No links between requirements yet.</p>"
        note = ""
        if graph.dropped:
            families = {}
            for node in graph.dropped:
                # Everything before the number: the family the reader
                # would go looking for, not the bare type.
                families.setdefault(node.rsplit("-", 1)[0], []).append(node)
            counted = ", ".join(f"{name} {len(families[name])}" for name in sorted(families))
            note = (
                f"<p>{len(graph.dropped)} node(s) beyond the first {GRAPH_NODE_LIMIT} "
                f"are not drawn — {esc(counted)} — "
                "the layout stops being readable past that.</p>"
            )
        return (
            "<p>A column is an area and a row is a requirement\u2019s "
            "number, so a line crossing columns is a link that "
            "leaves its area. A column folds away when its name "
            "is clicked, and the reset button brings them all "
            "back. Filters dim the nodes; the layout itself is "
            "fixed. The rail names the kinds of link and the "
            "statuses.</p>"
            f"{note}{stage}"
        )

    # implements: FR-VIEW-260
    def _documents(self) -> str:
        """The prose beside the requirements, offered as links: the page renders none of it."""
        return "".join(
            '<li><a href="{}">{}</a></li>'.format(esc(self.links.href(path)), esc(path[len("specs/") :]))
            for path in self.model["documents"]
        )

    # srs-end: FR-VIEW-260

    def text(self) -> str:
        """The whole page as text, every section of it filled in."""
        model, logged = self.model, self.logged
        entries = model["requirements"]
        # One pass over the template: a requirement whose text contains __GRAPH__ — this tool's
        # own specification — must not have it substituted after the cards are in place.
        filled = {
            "__TITLE__": esc(project_title()),
            "__CSS__": CSS + EDGE_HIDE_CSS,
            "__JS__": JS,
            "__COUNT__": str(len(entries)),
            "__NOTATION__": notation_legend(),
            "__FILTERS__": self._filters(),
            "__DOCUMENTS__": self._documents(),
            "__PAGES__": nav(self.named),
            "__BANNER__": self._banner(),
            "__DIFF__": self._changes() if self.diff else "",
            "__CARDS__": "".join(self._card(entry) for entry in entries),
            "__DASHBOARD__": self._dashboard(),
            "__GRAPH__": self._graph(),
            "__BASELINES__": self._baselines(),
            "__BASEDATA__": json.dumps(self.snapshots, sort_keys=True, separators=(",", ":")).replace("</", "<\\/"),
            "__VERSIONS__": esc((f"baseline {logged[-1]}") if logged else "no baseline")
            + esc(" · srs_check {}".format(model["checker_version"])),
            # No wall-clock stamp on purpose: two runs of the generator
            # must produce byte-identical output.
            "__FOOTER__": "Generated by srs-dd/spec from srs_check {}. "
            "Requirements are rendered; the glossary, the "
            "constitution and the ADRs are linked, not "
            "rendered.".format(esc(model["checker_version"])),
        }
        pattern = re.compile("|".join(re.escape(token) for token in filled))
        return pattern.sub(lambda match: filled[match.group(0)], PAGE)


# srs-end: FR-VIEW-060, FR-VIEW-090


def project_title() -> str:
    """The project's name, borrowed from the agent guide's heading.

    Since the introduction would only ever say "Introduction", and the
    directory name is the last fallback.
    """
    for name in ("AGENTS.md", "CLAUDE.md"):
        title = _heading_of(ROOT / name)
        if title:
            return f"{title} — specification"
    return f"{ROOT.name} — specification"


def _heading_of(path: Path) -> str:
    """The first heading of that file, cut at the dash, or nothing where it has none to read."""
    try:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.startswith("# "):
                    continue
                title = line[2:].strip()
                for dash in (" — ", " – ", " - "):  # noqa: RUF001 — either dash a heading is written with
                    title = title.split(dash)[0]
                return title if title and not title.startswith("<") else ""
    except OSError:
        return ""
    return ""
