# Functional requirements — view

The viewer, the reading operations of `srs-dd/spec` over `srs-dd/tools/srs_cli/read/view.py`: the read-only projections of what the checker validates — terminal queries and one self-contained page.

### FR-VIEW-010 — Requirements with their links resolved

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

When given one or more requirement identifiers, the viewer **shall** print each of them with its metadata, its statement, and its links resolved in both directions, incoming links included.

**Rationale.** Incoming links are the blast radius of a change and are computed, so they exist nowhere in the source files.

**The statement said "a requirement identifier" until 2026-11-03**: one identifier was never decided — no record argues for it — and the operation refused several in those words, so a caller after three requirements paid three requests, each of which re-reads the whole context before it.
Measured over 24 runs of the scenarios: 108 full reads standing in 56 consecutive chains, which is 52 requests for nothing.
The three readings behind the selectors each stay written for one requirement — the places, the regions behind them and the tree are their own requirements and say nothing about several — so a call naming several under one of them is refused in a sentence that names the selector.

### FR-VIEW-020 — Which requirements describe a file

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

When given a path, the viewer **shall** list the requirements that name it in their `code` or `tests` fields or that the file's own annotations point at, accepting a directory as well as a file.

**Rationale.** This is the first question of every task that touches existing code, and grepping the spec by hand misses annotations.

### FR-VIEW-030 — The derivation tree

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

When given a requirement identifier, the viewer **shall** print what derives from it, and print the opposite direction — what it derives from — where the upward flag is given.

**Rationale.** Changing a requirement without seeing what hangs below it is how a small edit silently invalidates a subtree.

### FR-VIEW-040 — Coverage gaps

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

The viewer **shall** report, on request, realized requirements with no listed tests, drafts that already carry code, realized requirements resting on a draft, and source files no requirement that has not been cancelled references against the total number of source files.

**Rationale.** These four lists are what an audit starts from; the checker reports them as warnings at most — and under a lenient configuration not at all — so something has to surface them on demand.

The fourth is a proportion where the others are lists, because a count of unreferenced files means nothing on its own: eleven is most of a young project and a rounding error in an old one.
The other three are already proportions of a sort — the specification is their denominator, and it is on the same screen.

A cancelled requirement does not count as referencing its files, for the reason FR-CHK-210 gives and so that the two tools agree: this one said plainly that a file named by a `withdrawn` requirement was covered while the checker, in the same tree and the same run, called it unclaimed.
A reader has no way to tell which of the two is speaking about their code.

### FR-VIEW-050 — Difference against a baseline

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [INV-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh, tests/standard-vocabulary.sh]
created: 2026-08-07
```

When given a git revision or the version of a logged baseline, the viewer **shall** print how the specification changed since it: requirements added, removed, and the fields that differ, a statement counting as different by its words rather than by where its lines end.

**Rationale.** A baseline is only useful if the difference from it can be read; a raw `git diff` of the specification is dominated by reflow.

Which is why the words are compared rather than the characters, and that half was learned the hard way: the release that reflowed every paragraph in this repository produced a baseline row naming 176 requirements as changed when one of them had changed, and the row is what every later reader compares against.
A line break inside a paragraph renders as a space, so a statement that reads identically is identical for this purpose whatever `git diff` says.
A version is accepted because a baseline need not have a tag to name it by (INV-SPEC-040), and asking a reader to find the commit themselves would put the tag back in the middle of the process.

### FR-VIEW-060 — A page that opens from the filesystem

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

The viewer **shall** render the specification into a single self-contained HTML file — search, filters, a status dashboard, a graph of the links between requirements grouped by area, and links in both directions — that requests nothing over the network.

**Rationale.** A reviewer who does not grep still has to read the specification, and a page that needs a CDN is a page that stops working offline, behind a corporate proxy, and in five years.

### FR-VIEW-070 — Deterministic output

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

Two renderings of an unchanged specification **shall** produce byte-identical pages.

**Rationale.** A timestamp in the output would make every CI run a diff, and the page could never be committed or compared.

### FR-VIEW-080 — Reading never writes

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [CON-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-08-07
```

The viewer **shall not** modify anything under `specs/` or leave bytecode in the project it was run in.

**Rationale.** The traceability matrix stays the checker's artifact, with one generator; a viewer that also wrote would create a second source of truth.

### FR-VIEW-090 — The page says what it is showing

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060, INV-SPEC-040]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-08
```

The rendered page **shall** state the specification's current baseline, the framework version that generated it, and — where the history those baselines name was not available to the render — that they could not be read.

**Rationale.** The page lives at a stable address and outlives a dozen releases.
A reader arriving from a bookmark cannot tell a fresh page from a six-month-old one, and the two questions — how current is the specification, what rendered it — have different answers when a project stops upgrading.

### FR-VIEW-100 — Any two baselines can be compared on the page

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-050]
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-08
```

The rendered page **shall** let a reader pick any two of the specification's baselines and see which requirements were added, removed, or had a field or their statement changed between them.

**Rationale.** The baseline log records what was frozen, not what changed while freezing it; that answer exists only in `--diff`, which needs a clone.
Comparing an arbitrary pair means the page carries the specification at every baseline, so it carries it the way a repository does: the oldest baseline in full and each later one as its change, folded up on demand.
Statements travel as fingerprints — a rewording still shows as a change, without the text of the whole specification riding along once per baseline.

### FR-VIEW-110 — The graph can be explored

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-08
```

The graph on the page **shall** fill the panel it is drawn in and let a reader move and scale it, collapse an area into a single block, return the view to where it started, and see what a node links to and what links to it.

**Rationale.** A specification of any size draws a graph larger than the viewport, and a picture that can only be scrolled is a picture nobody studies.
What is filled is the panel rather than the drawing: sized from the drawing, a small specification gets a postage stamp to work in — and a reader who has zoomed into one corner needs the way back, which is what returning the view is for.

Collapsing an area is what pulling a node aside used to be.
The gesture was never about the node: it was about clearing what stood in front of the thing being read, and in a drawing grouped by area (ADR-0012) the thing in the way is a whole column.
Moving one box out of a column of nineteen achieves nothing, and it also has nowhere to go — a position now means membership of an area and a place in its ordering, so a dragged node is a node lying about where it belongs.

Done in the page's own script rather than with a graph library: the layout is arithmetic — a lane per area, a row per requirement — so a library would be paid for in every reader's download and every installed project, in exchange for panning.

### FR-VIEW-120 — The baseline row is written by the tooling

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-050]
depends_on: [FR-VIEW-080]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/ops/baseline.py]
tests: [tests/baseline-smoke.sh]
created: 2026-08-08
```

When asked for a baseline row, the viewer **shall** print it ready to paste:
version, date, tag, and what changed since the previous baseline — reading the working tree, or the tagged revision itself where that tag already exists.

**Rationale.** Four rows were written by hand into this project's own log, each time by reading a matrix and reducing a diff — mechanical work that invites a wrong count nobody would ever notice.
Printed rather than written into the file: the viewer never touches `specs/` (FR-VIEW-080), and a row a person pastes is a row a person has read.
A row asked for after its tag exists describes that tag rather than whatever the working tree has drifted to since, so writing it late costs nothing in accuracy.

### FR-VIEW-130 — A requirement is reachable from every view

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-10
```

When a requirement is picked from any view of the page — a link in the dashboard or in a baseline comparison, a node in the graph — the page **shall** show that requirement, switching to the view that renders it and clearing whatever filter would hide it.

**Rationale.** Following links in both directions is what this page is for, and three of its four views could not do it: the dashboard and the baseline comparison render links whose target lives in a hidden section, so following one moved the reader nowhere and gave no sign of why.
The graph reached it by its own handler rather than by this rule, which is how it stayed broken unnoticed when a later change stopped its clicks from firing at all.

### FR-VIEW-140 — The rendered page can be opened where it is made

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-08-10
```

Where opening is asked for, the viewer **shall** open the page it has just rendered in the reader's browser.

**Rationale.** Rendering and opening are one act for a reader and two commands with a path between them, and the path differs by platform — which puts the knowledge in a procedure an agent reads, and leaves whoever works without one to look it up.
The standard library opens a browser in a line, so the tool can carry it once instead of every reader carrying it forever.

### FR-VIEW-150 — The graph can be narrowed to one requirement's surroundings

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-10
```

When a requirement is chosen as the root, the graph **shall** draw only that requirement and what lies within a chosen number of links of it.

**Rationale.** A drawing of everything is the one view a specification of any size cannot use, and the tools that solve this converge on the same answer: a root and a radius, whether it is `root_id` with `root_depth` in sphinx-needs or impact analysis from a selected item in the commercial tools.
StrictDoc still lists the whole-project view as wanted rather than done.
The page already lights a node's immediate links on hover, which is this idea stopped one step short — the neighbourhood is computed and then thrown away instead of becoming the drawing.

### FR-VIEW-160 — Every kind of link is drawn, and the reader chooses which

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-10
```

The graph **shall** draw each kind of link between requirements in a form that tells it from the others, and let the reader leave out the kinds not wanted.

**Rationale.** Two of the four link fields were drawn and two were not, which in this specification meant showing twenty-one edges and hiding forty-four:
the reader was studying the minority relation without being told.
Drawing everything and subtracting is what `needflow` does with its `link_types` option, and it is the safer default — a link that exists and is not drawn is invisible, while one that is drawn and unwanted is one click away.
Layers stay derived from `derives_from` alone: it is the relation that means "higher level", and a layer computed from the union would silently change the vertical axis from abstraction to order of work.

The drawing reduces along two axes and they are not the same one.
This is by kind: leave out `depends_on` and every edge of that relation goes, wherever it is.
Narrowing to a root and a radius is FR-VIEW-150, and it cuts by distance instead.
The distinction is worth stating because it was once lost: a root-and-radius control was taken to satisfy both, and this requirement stood at `implemented` with half of it unwritten.

### FR-VIEW-180 — A node shows the status of its requirement

```yaml
status: implemented
verification: I
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-11
```

The graph **shall** draw a requirement's node in a form that tells its status from the other statuses.

**Rationale.** The dashboard counts the statuses and the chips filter by them; the graph was the one view that stayed silent, so a reader looking at the drawing could not tell an approved requirement from a built one without opening its card.
The page has carried the answer all along — every node is emitted with its status in a class — and painted over it, because the rule colouring a box neutral wins against the attribute that would have used the class.
A requirement rather than a repair: nothing ever said the drawing should show this, so nothing was broken.

A form rather than a colour, and the difference is deliberate.
Colour is what implements it here and reuses the palette the badges already use, but a page read in grey, or by somebody who separates two of those hues poorly, still has to work — which is why the status is also in the node's tooltip and why the legend names every status.

### FR-VIEW-190 — The dashboard counts every status

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-12
```

The dashboard **shall** state, for every status the standard defines, how many requirements carry it, including a status no requirement carries.

**Rationale.** A count per status is the first number a reader wants and the last one anybody wrote down: how much of this specification is built, how much is still paper.
The page has produced it from the start, the specification never asked for it, and FR-VIEW-180 already argues from it as settled fact — it faults the graph for staying silent where the dashboard counts the statuses and the chips filter by them.
A requirement reasoning from behaviour that nothing states is a requirement resting on nothing.

Every status rather than every status in use, and the zeros are the point.
A status missing from the table and a status carried by nobody look the same and answer different questions: the first says the page is showing less than it knows, the second says the project has nothing waiting to be built.

### FR-VIEW-200 — The coverage gaps are on the page, not only in the terminal

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: [FR-VIEW-040]
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-12
```

The rendered page **shall** report the coverage gaps FR-VIEW-040 names.

**Rationale.** FR-VIEW-040 asks the viewer for the four gaps and stops there, and the terminal alone satisfied it: its test ran `--coverage`, read what came back on standard output, and went no further.
Until this was written the page could have dropped its dashboard entirely and every requirement would still have held, save for the word "dashboard" in a list inside FR-VIEW-060. Yet the reader the page was made for is the reviewer who does not grep, and that reader will never reach for a flag.

A refinement rather than a requirement of its own: the four gaps are enumerated once, in the parent, and this narrows them to the branch that renders.
The cost is worth naming — reword the parent and this one is reworded silently, because the checker resolves the link but never compares what it lists.

### FR-VIEW-220 — The list can be narrowed to what is being looked for

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py]
tests: [tests/view-smoke.sh]
created: 2026-08-17
```

When listing requirements, the viewer **shall** narrow the list to those matching every filter given, over the metadata a requirement carries and over the text it is written in.

**Rationale.** The whole list is the wrong answer to almost every question asked of a specification of any size: what is still `draft`, what belongs to one area, what mentions a word somebody remembers.
The viewer has done this since it was written and nothing said so, which is how it came to be the only behaviour here that could have been deleted without a requirement noticing.

Every filter rather than any, because narrowing is what the reader is after — `--status draft --area CHK` asks for the intersection, and a union would return more than either flag alone.
Over metadata and over text together, because the two questions arrive in the same breath: a status is what a reader filters by, a half-remembered phrase is what they search for, and a tool that answered only the first would send them back to grep.

Which flags spell it is not stated, here or anywhere: a requirement says what the system does, and the spelling of an invocation is the interface's business, which for a terminal query is its `--help`.

### FR-VIEW-210 — What outlived a cancelled requirement is on the page

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060, INV-SPEC-050]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-17
```

The rendered page **shall** list what still points at a cancelled requirement.

**Rationale.** Cancelling a requirement is the one edit whose consequences outlive it, and they are scattered across three places nobody looks at together: a live requirement still deriving from it (FR-CHK-190), a file its `code` field named and that nothing live claims now (FR-CHK-210), an annotation in the tree still naming it (FR-CHK-080).
Three rules, three messages, one per line of a terminal run — and a withdrawal is precisely the moment somebody needs the whole picture, because ADR-0013 has them resolving the dependants one level at a time and each decision needs to see what is left.

The checker reports these to whoever ran it.
The page is read by the reviewer who never will, and that reader is the one being asked to approve a cancellation.
FR-VIEW-200 made this argument for the coverage gaps and it holds here more strongly: a gap in coverage is a standing condition, while this list is the aftermath of a specific act and is at its most useful in the days right after it.

What counts as pointing is left to the reader of this statement rather than enumerated in it, and the three kinds above are what it comes to today.
Enumerating them would put the same list in two places — the rules already own it — and would grow this statement by one obligation every time a rule is added, which is how FR-VIEW-060 came to name six things and be verified for three.

The page computes this itself rather than reading what the checker found.
A page whose content depends on whether somebody ran another command is a page that lies quietly when they did not; and the scan it needs is one the viewer already performs for a single file, so what this asks for is that the rule live in one place and serve both — not that a second copy be written.

### FR-VIEW-230 — The page explains its own notation

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-08-20
```

The rendered page **shall** say what each notation it draws stands for.

**Rationale.** The verification method is drawn as a single letter and nothing on the page says what it is a letter of.
`T`, `D`, `I` and `A` are defined in `specs/50-verification.md` and in the field table of `srs-dd/standard.md` — two documents the reader this page exists for does not have, because the page is what gets sent to somebody who will never clone the repository.

Half the page already does this.
The graph carries a legend naming every link kind and every status (FR-VIEW-160, FR-VIEW-180), and the reader meets it after the list of requirements, where the same statuses appear as badges with no legend at all.
What was reasoned about the drawing holds for the badges: a page read in grey, or by somebody who separates two of those hues poorly, still has to work.

Each notation rather than a list of them.
Naming the badges, the chips and the colours in the statement would make it compound — half of them explained and the requirement stands satisfied on paper — and would grow it by one obligation every time the page gains a mark.
That is the mistake FR-VIEW-060 made and FR-VIEW-210 was written to avoid.

The form is left to whoever builds it.
A legend, a tooltip on the mark itself, or both are ways of saying the same thing, and which of them a mark deserves depends on where it sits; the obligation is that the reader can find out, not that a particular widget exists.

What a suite can hold here is the marks that exist when it is written, which is the position IF-SPEC-020 is in for rule names.
That is enough to catch the way this breaks in practice — a mark added to the page and explained nowhere.

### FR-VIEW-240 — A citation is printed, not typed

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-010]
depends_on: [FR-SKILL-200]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-01
```

When asked to cite requirements, the viewer **shall** print each one ready to paste: its identifier, its title and its status.

**Rationale.** A citation assembled by hand is a citation invented by hand.
This project shipped `FR-CORE-020 — Autosave on loss of focus (specs/10-fr-core.md:42)` in the guide of every target it installed — a title belonging to nothing and a file that never existed — inside the example of the very rule that asks for citations, and it stood there until somebody read it against the specification.
Nothing about that was careless in an unusual way; it is what retyping from memory produces, and it is why the annotation warnings print the line to copy rather than describe it, and why the baseline row is printed rather than composed (FR-VIEW-120).

Titles were never the expensive half — `--list` prints all of them in one call.
What was missing is a form nobody has to assemble: the identifier, the title and the status in the order they are read, so that what reaches the reader is what the specification says at the moment of asking.

**The file it is written in went on 2026-11-08.** The citation exists so that a person is told precisely which record is meant, and a path is no part of that: inside `specs/` the identifier is the record's name, and a reader who wants the file has one call. What the path cost is on the other side — every citation an agent printed handed it a way into the file, and reading the file instead of asking the next question is the habit this framework's readings exist to remove.

Several at once, because the plans this exists for cite ten requirements rather than one, and a citation that costs a call each is a citation that gets abbreviated back to the number.

An unknown identifier is refused the way the single-requirement view refuses it, and a cancelled requirement is printed with the status it has: a plan naming a `superseded` requirement is exactly what the status half is there to catch.

### FR-VIEW-250 — What the specification is divided into

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-09
```

Wherever the viewer answers with how many requirements the specification holds, it **shall** also state, for every area the project declares, how many carry it — including an area no requirement carries.

**Rationale.** A reader who arrives with a number gets an answer about it; a reader who arrives without one is handed the whole listing, and the whole listing stops fitting early.
Measured 2026-09-09: it prints as 15 KB here and as 56 KB in the first project that installed this framework, which holds 571 requirements and a traceability matrix of 187 KB.
The areas are the one partition that is always there — the middle segment of every identifier, declared by the project itself — where the architecture layer is optional and a project may have none.
Answers, and not the baseline row the viewer also prints: that row is a record read next to its neighbours, and an area count in it would say the same thing a hundred times down the log.

Unprompted rather than only on request, and that is the whole of it.
A reader who knows to ask for the areas did not need them; the one this is for does not know the partition exists, and a flag they never type is a flag that does not help them.
The count of requirements already prints ahead of a search, of what describes a file and of the coverage gaps — three of the answers given to a reader who has no number to look up — and never ahead of a lookup by number, which is the case that has one.
So the areas cost no line of their own, and they appear in front of the reader they are for.

Including an area no requirement carries, for the reason `FR-VIEW-190` gives about the statuses: a declared area standing empty and an area nobody declared look the same from outside and answer different questions.
The first says the project drew a partition it has not filled; the second says the partition is not there.

### FR-VIEW-260 — The page offers what carries no requirements

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-09-09
```

The rendered page **shall** link every document in `specs/` that carries no requirements, except what the project has archived.

**Rationale.** The page has offered six of them since it was written — the standard, the glossary, the constitution, the matrix, the open issues and the baseline log — and the list was never described, so nothing noticed when it fell behind.
Three files the standard's own map names were missing from it: the introduction, the overview and the verification notes.
A document, not a file: `specs/srs-config.json` is in the directory and carries no requirement, and a link to a configuration is not an invitation to read.

All three are absent from the checker's skipped set as well, which is how they came to be invisible from both ends at once: the parser reads them as requirement files and finds nothing, and the page does not offer them.
The list in the viewer was a copy of the checker's made by hand, and a copy is what drifts.

Every such file rather than three names, because the names are a convention the standard says so of, and a project may hold its introduction in one file or four.
Except the archived, because `specs/archive/` is not normative by that same map, and a link is an invitation to read.

Linked rather than rendered.
There is no block renderer here — the one function that turns specification text into HTML handles a single statement — and building one for the thirty-odd files this offers would be a second markdown implementation in a project that has none.

### FR-VIEW-270 — A search reaches the prose as well

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-010, INV-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-09
```

When searching by text, the viewer **shall** search the documents in `specs/` that state no requirements — excluding the standard, the matrix, the open issues, the baseline log and the archive — as well as the requirements themselves, naming the file and the line of each hit.

**Rationale.** A search that reads only requirement text finds the word the reader guessed, and the reader who most needs the search is the one who does not yet know the project's word for the thing.
That is the failure this whole entrance was built for, and it is the half a procedure cannot fix: an instruction to read the glossary is read once at the start of a session, while the search is what an agent reaches for forty minutes later.

Line and file rather than a rendered paragraph, because `INV-SPEC-070` makes a line the unit of meaning in markdown written by hand — which is what lets a glossary table and a page of prose come back in the same shape.

**The page offers a wider set than this, and the difference is the point.** A link costs the reader nothing when it is the wrong document — they see the name and do not click.
A search hands back a line, and a line out of its document is what misleads.

**Four of the five exclusions have a reason of their own.**
The standard is the framework's own document, the same in every project that took it from here, and a search for a project's word would return its prose about how to write requirements.
The matrix is generated: measured over this repository, it adds nothing to an ordinary word — every line it contributes is already answered by the requirement above it — and what it alone carries is file paths, which have their own mode.
The baseline log is a list of versions.
The archive is not normative by the standard's own map.

**The open issues are excluded for a fifth reason, and it is the one worth writing down.** That register holds sentences it has since retracted — entries carry their own corrections, marked as such — and a search returns a line, not the paragraph that overturns it.
A reader handed a retracted sentence with no sign that it was retracted is worse off than one handed nothing.
Read whole it is sound; read by the line it is not, and a search reads by the line.

### FR-VIEW-280 — A search says what it left out

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-270]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh, tests/archive-smoke.sh]
created: 2026-09-09
```

Where a search leaves something out — the prose because a filter asked about requirements, a document because the project does not have it, the documents of `specs/` it never reads, or hits beyond the number it prints — the viewer **shall** say which.

**Rationale.** The page already works this way and says why: what is dropped is stated rather than silently cut, which is how a reader learns that the graph drew a hundred and fifty nodes and how many it left undrawn.
A terminal answer had the same problem and no such rule.

The four cases fail the same way and would fail invisibly.
A filter suppressing the prose is right — `--status draft` is a question about requirements — but a reader who is never told will conclude the prose is not searched at all and stop asking.
A document the project does not have is the ordinary case in a project that adopted the framework rather than starting from it, and silence there reads as "searched, nothing found".
A truncated list read as complete is the worst of the four, because the reader acts on it.
The documents a search never reads are the case this requirement was silent about until 2026-12-03, and the silence had a cost that was measured: over this repository's own history of 10 489 distinct commands, 612 of them opened a file of `specs/` with `grep`, `awk`, `sed` or `cat`, and the answer that sends a reader there is the one that says `nothing matches` without saying that four files were out of reach.
The case is said on a hit as well, because an answer whose shape changes with whether anything matched teaches nothing on the call that found something.

Which, rather than that: naming the missing thing is what lets the reader ask again differently, and a bare "some results were omitted" costs a line and answers nothing.
A document the project does not keep is said to be absent and not also said to be never read, which would be two sentences about one silence.

### FR-VIEW-290 — A path searched for is answered by the mode for paths

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-020]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-09
```

Where the text searched for names a path the project carries, the viewer **shall** also name the mode that answers about a path.

**Rationale.** A path is not in what the search reads: it lives in the `code` and `tests` fields, and a hit happens only where the text being searched mentions the path in passing — searching for `srs-dd/tools/srs_cli/read/arch.py` finds the one rationale that happens to mention it, while the mode beside it returns ninety-six requirements.
Silence is the wrong answer twice over — it is indistinguishable from "the project does not mention this file", and it arrives at the reader least able to tell the difference, since a reader who knew the mode would have used it.

Also, never instead: a needle can be a path and a word at once — `tools` is a directory here and a word in a dozen rationales — and a hint that replaced the results would answer a question nobody asked while dropping the one they did.

### FR-VIEW-300 — Which requirements are related to a line of a file

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-020, FR-CHK-080]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-16
```

When given a path and a line within it, the viewer **shall** name the requirements of the narrowest region holding that line, or else those the file carries as a whole, and how many the whole file answers for.

**Rationale.** Two questions hide behind one path, and the answer to one is the wrong size for the other.
"What breaks if I touch this file" wants every requirement the file answers for, and that list is long by nature — thirty here at the median, sixty-four for one file of a project that adopted the framework — because a file carries many things.
"What does this line realize" wants the requirements marked at that line, and that set is one or two almost everywhere an annotation stands, because a line carries one thing.
The mode for a path answers the first and no mode answers the second, so a reader at a line reads the long list and picks by eye.

Added beside `FR-VIEW-020` rather than folded into it.
That requirement answers from three sources — the `code` fields, the `tests` fields and the annotations — and the first two have no lines to be asked about; this one answers from the annotations alone, and only where a region holds the line — the region `FR-VIEW-380` prints, so that the line and the source never disagree.
The narrowest, because a nested block belongs to the one around it and a line inside both is what the inner one marks; failing any, a `file` annotation holds every line.
Until 2026-09-25 the answer was the nearest annotation above, which handed a line in an unannotated function the requirements of the one before it, and answered for only the last line of a block of two.
Narrowing the mode for a path to what a line marks would take the long answer away from the reader who came for it.

Both halves in one sentence for the reason `FR-VIEW-280` gives: a reader who asked about a line and was handed one requirement cannot tell it from one of thirty, and the count is what tells them.
A line no region holds marks nothing, and the count is then the whole of the answer.
The count is printed with the command that lists what it counts, because a number a reader cannot expand is a number they will go and derive by hand; that is the same mode named, not a second one, which is why it earns no requirement of its own where `FR-VIEW-290` did.

A directory before the colon is refused with a sentence rather than read as a path: a directory has no lines, and the mode for a path would answer about the directory and say nothing about the number the reader typed.

### FR-VIEW-310 — The page links to the repository when told where it is

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-09-16
```

Where a repository URL is given — on the command line or in the project's configuration — the rendered page **shall** link each file it names to that repository, and each requirement to its line in it.

**Rationale.** A page read from the filesystem links relatively and works for whoever has the tree; a page published for people who will never clone it has nowhere relative to point.
The URL is a prefix ending at a revision, copied out of a browser rather than assembled from a host's URL shape, and a pipeline passes the revision it built from — a link into a moving branch lies as soon as the branch moves, which is the argument `FR-CI-040` makes for what it hands the viewer.
The command line wins over the configuration because the configuration names the branch a person reads by hand and the pipeline knows the commit.

Written down six weeks after the flag: the behaviour was promised by a requirement about the pipeline the day after the flag arrived, built in the viewer, and described by nothing in this area — which the audit found because the annotation nearest the code named a requirement about baselines.
Files and requirements in one sentence because one function makes both links and a page with half of them pointing at a clone the reader does not have is a broken page, not half of a working one.

### FR-VIEW-320 — A listed requirement carries what a reader chooses by

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-200]
depends_on: [FR-VIEW-220]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-17
```

When listing requirements, the viewer **shall** print for each one its identifier, its status and its title.

**Rationale.** The list is what a procedure reads before it names a requirement to a person — the answer to which requirements describe a file, to what an area holds, to a search — and it is read to choose between records, which is done on the status and the title.

**The file it is written in went on 2026-11-08**, with the citation's: a reading of the specification is a reading of a database, and a path in it is an invitation to open the file instead of asking the next question. The one act that genuinely needed the path — opening the file of the next thousand — is the writing operation's since `FR-SPEC-110`, and nothing else that reads a record needs to know where it lies. What the list prints is what choosing is done on; the identifier is the name of the record inside `specs/` and reaches it.

### FR-VIEW-330 — A decision is cited like a requirement

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-240, FR-SKILL-200, IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-17
```

When asked to cite a decision by its identifier, the viewer **shall** print it ready to paste: its identifier, its title and its status.

**Rationale.** `FR-SKILL-200` binds a procedure to cite a decision as it cites a requirement, and until now nothing printed the form: an agent naming `ADR-0009` to a person invented one, or gave the number and left the lookup to the reader.
A decision has the parts a citation needs — its heading carries the identifier and the title, its first lines carry a status — and it lives in `specs/adr/`, which the viewer already reads for a text search (`FR-VIEW-270`), so the viewer is where the citation belongs; the layers cite their own records with their own commands for the reason `FR-SKILL-200` gives.

The identifier is what the heading says, not the file name: a decision is renamed when its file is, and cited by the number that never changes.
An unknown identifier is refused the way an unknown requirement is, in the same run, so that a plan citing ten things and misspelling one learns which.

### FR-VIEW-340 — The graph of a selection is written as an image of its own

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-110]
depends_on: [FR-VIEW-220, FR-VIEW-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-18
```

When asked for the graph as an image, the viewer **shall** write the graph of the requirements the filters select — widened, where asked, to the ones they link to and that link to them — as one self-contained SVG file that carries its own styles, drawn as the page would draw the same selection.

**Rationale.** The graph on the page is built by the viewer, not by the browser — the lanes and rows are arithmetic and the `<svg>` is in the HTML before any script runs — so an image of it is the same drawing written to a file rather than a second drawing.
What the page cannot do is be embedded: a forge's landing page strips frames and scripts, and the one thing it shows from elsewhere is an image, so the image is how the graph reaches a reader who has not opened the page.
Its own styles, because on the page the colours come from the page's stylesheet, and an SVG shown as an image has no page around it; a file without them is a graph in black on nothing.

The filters are the ones the list already has (`FR-VIEW-220`): an area, a status, a type, a search, a path.
The whole graph is a picture of two hundred nodes nobody reads; a selection is a picture of one thing, and the reader who wants the rest has the page.
An edge to a requirement outside the selection is not drawn, as an edge to a requirement the specification does not carry is not: the file shows the selection and says nothing about the rest.
Widening by one step is what shows a selection's place in the specification — an area drawn alone is one lane, a column of boxes with bows beside it, and the same area with what it links to is nine lanes and the reaching between them; one step and not two, because two steps from anything is most of the specification, and the whole graph is the picture nobody reads.
A selection with no edges among its requirements has no graph, and the viewer says so and writes nothing rather than an empty picture.

Deterministic for the reason the page is (`FR-VIEW-070`): a pipeline writes it beside the page on every build, and a picture that changed when nothing did is a diff nobody can review.

### FR-VIEW-350 — A listing can carry the statement of each requirement

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-220]
depends_on: [FR-VIEW-220]
refines: [FR-VIEW-320]
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-19
```

When asked for the statements, the viewer **shall** print the statement of each listed requirement beside what that listing prints of it already, and not its rationale.

**Rationale.** The list is what a procedure reads to choose what to open.
A title says what a requirement is about; the statement says what it obliges, and the two differ exactly where the choice is hard.
Choosing by title sends the reader to the file — an area file of this specification is forty to seventy thousand characters — or to a guess, and a fresh agent takes the file.
The statement is one sentence; the rationale is the expensive half and is read once the requirement is chosen, in the view `FR-VIEW-010` gives.
On request rather than always: the line of `FR-VIEW-320` is what every listing prints and what every reader of it has learned to scan, and a list three times longer is the wrong answer to most questions the list is asked (`FR-VIEW-220`).
How the request is spelled is the interface's business, as `FR-VIEW-220` says of its own filters.

### FR-VIEW-360 — The vocabulary of the block is printed by the tool that enforces it

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-020]
depends_on: [IF-SPEC-010, FR-CHK-090]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-19
```

When asked for the vocabulary of the format, the viewer **shall** print what the checker accepts in a requirement's block — the types, the statuses, the verification methods, the fields and which of them are required, and the areas and modal verbs the project declares.

**Rationale.** A procedure that needs a status or a field name today says "read `srs-dd/standard.md`" — three thousand three hundred words, charged to every session that follows the procedure, for a vocabulary of some forty words that the checker already holds as its constants and the configuration as its lists.
Printing them is not a second statement of the standard, which `FR-SKILL-020` forbids: the standard says what the words mean and when to use them, the checker is what refuses a block written outside them, and this prints the checker's own list — the words, and nothing of what the standard says about them.
A test holds the printed statuses to the Lifecycle section of `srs-dd/standard.md`, so that the two places the words are spelled cannot drift apart unnoticed.
The lexicon comes from the project, not the framework (`FR-CHK-090`), which is why the areas and the verbs are printed beside the constants: the procedure that writes a statement needs both in one place, and the place used to be the whole standard.

### FR-VIEW-370 — Where a requirement is realized, by line

```yaml
status: implemented
verification: T
derives_from: [FR-SKILL-220]
depends_on: [FR-VIEW-010, FR-CHK-080]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-09-20
```

When asked where a requirement is realized, the viewer **shall** print every annotation that names it — the file, the line and whether it implements or verifies — and, for each file the requirement's `code` and `tests` fields name that carries no such annotation, the file with that said.

**Rationale.** The specification points at code on two levels and printed only one.
A `code` field names a file; an `implements:` annotation stands on a line inside it, above the function that does the work, and the checker reads it as the file's own half of the two-way check (`FR-CHK-080`).
From a line to its requirements the viewer already answers (`FR-VIEW-300`); from a requirement to its lines nothing did, so an agent handed `srs-dd/tools/srs_view.py` — three thousand lines — found the function by grepping, three turns before it read sixty lines.
Measured on 2026-09-20 over three runs of the everyday procedure: of the tool calls a run made, ten were that kind of search and seven were the procedure's own.
The files named and not annotated are printed too, with the fact stated, because the answer is otherwise wrong by omission: a file the field claims and no line speaks for is exactly what `FR-SKILL-220` sends the reader to open whole, and the reader should know that this is what they are doing.
What is printed is the annotation as it stands, one per line: a requirement realized in three places with one annotation at the top shows one place, which is the annotation being incomplete, and is for the audit to notice rather than for the viewer to guess around.
A rule against a duplicated annotation was weighed on 2026-08-17 and again on 2026-09-08 and not written: every duplicate counted — seven, then 118 — marked two places one requirement is honestly realized, so the rule would have fired that many times with nothing wrong; and the one reading that needs no understanding of the code, one requirement named twice inside one uninterrupted run of comment lines, occurred zero times on both counts.
What this prints is the case laid out for a reader instead.

### FR-VIEW-380 — The source under an annotation is printed

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-370]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-09-20
```

When asked for the source behind a requirement, the viewer **shall** print, beneath each annotation that names it, the region it marks — for a block on lines of its own the lines down to its `srs-end:`, blocks inside it included, or without one down to the next block or a bounded number of lines; for an annotation after code the line it stands on; and for a `file` annotation the file, bounded.

**The duplicate `depends_on: [FR-VIEW-370]` went on 2026-10-06**, by the audit before the 0.22.0 baseline: `derives_from` says the whole of the relation, and the same end under two fields drew the link twice wherever anything reads the radius.

**Rationale.** Knowing the line saves the search; printing the region saves the read that follows it, and the two together turn three turns per requirement into one call.
The region is what the author marked, the same in every language (`CON-SPEC-040`): the lines from a block down to the `srs-end:` that names one of its requirements, a nested block included because what is nested belongs to what encloses it.
Until 2026-09-25 a Python file's region was the function the standard library's parser found under the annotation and every other file got a window; the parser is gone, and a file in any language is read the way only the others were (ADR-0035).
Without an `srs-end:` the region runs to the next block, which is where somebody said another requirement starts, or to a bound, so that a file with one annotation at the top does not print itself entire; `FR-VIEW-400` says what the reader is told then.
An annotation after code marks its own line, and a `file` annotation the file, printed to the same bound.
Printed as the file has it, line numbers beside, so that what the reader edits afterwards is found again without a second lookup.
Never by default: the locations are the small answer and the source the large one, and the everyday procedure asks for the second only once the first has said which requirements the change will touch.

### FR-VIEW-400 — A region with no end marker is said to be possibly incomplete

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-380]
depends_on: [FR-VIEW-300]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-09-25
```

Where a region the viewer prints or answers from has no `srs-end:`, the viewer **shall** say so where it names that region, never among the file's lines, naming where the region stopped instead — the next block, the bound or the end of the file.

**Rationale.** A region without an end marker is the viewer's fallback, and it is right when what the block marks ends where the next block starts and wrong when a block inside it, or code nobody annotated, stands before its end.
The reader cannot tell which from the lines alone, so the viewer says what it did.
In the line that names the region, because every line of the file carries its number and a line without one is the viewer's: the notice then cannot be read as part of the file, and it is read before the lines rather than after them.
Measured on 2026-09-25 before it was written (ADR-0035): no model copied the notice into the code it quoted, wherever it stood, but a notice after the lines was read by one model as "what follows is not this requirement", and a notice in the header was not.
It does not rescue a region the fallback cut short — the smaller models named the fallback's lines however the notice was worded — which is why `FR-CHK-280` reports the missing marker to its author, where it can be fixed.

### FR-VIEW-390 — The viewer's tables of the checker's vocabulary cover it

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-010]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/standard-vocabulary.sh]
created: 2026-09-25
```

The viewer **shall** have a name for every verification method, a backward label for every link field, and a colour for every status the checker accepts.

**Rationale.** The viewer reads the checker's parser but keeps its own tables for what it shows — the methods by name, the incoming links by label, the statuses by colour — and a value the checker gains and the viewer lacks is a card with a blank, a link with no label, or a status drawn in the page's default.
The tables matched on 2026-09-25 and nothing compared them with the checker's tuples; the suite now does.

### FR-VIEW-410 — The page's filter by file tells every file apart

```yaml
status: implemented
verification: T
derives_from: []
depends_on: []
refines: [FR-VIEW-060]
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-09-29
```

The page's filter by file **shall** offer every file that holds requirements as a choice of its own, named by its path under `specs/`.

**Rationale.** The filter named a file by its name alone, and the names repeat: an area past its thousandth requirement is a directory of `000-999.md`, `1000-1999.md` and on, so two such areas gave one button, `000-999.md`, that selected both, and neither file could be chosen alone.
A piece of a file cut by subject repeats the same way, `storage.md` in two areas' directories.
The path under `specs/` is unique where the name is not, and the card already shows it after `specs/`, so the button and the card name the file alike; for a file directly under `specs/` it is the name, and nothing a reader knew changes.

### FR-VIEW-420 — The card names the decisions that name the requirement

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-010, FR-VIEW-330, IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_model.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-10-23
```

When the viewer prints one requirement, it **shall** print every decision whose related-requirements field names it, in the form a decision is cited in, ordered by identifier.

**Rationale.** The link is stored in the decision alone (`INV-SPEC-020`), so what bears on a requirement can only be computed, and nothing computed it: 260 of this repository's 475 requirements are named by a decision, and 52 blocks mention one in their prose, which no tool reads and no checker holds.
The reader this is for is the one about to change the code behind a requirement, and the card is what the everyday procedure sends them to.

The card, and not the page or the published model. The page is a document for a person and the model is an interface a gate binds to (`IF-VIEW-010`), each with requirements of its own; widening either here would have put the same computation in three places before anybody asked for it in two.
Both were asked for the next day — `FR-VIEW-425` for the page, `IF-VIEW-020` for the model — and both read the index this card reads, which is what kept the computation in one place.

The citation form rather than the bare number, because the line is relayed as `AGENTS.md` asks a record to be named and the title is what tells the reader whether to open the record at all.
Ordered by identifier, as every tool orders them (`INV-SPEC-090`).

### FR-VIEW-425 — The page's card names them too, as links

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-060, IF-VIEW-020]
refines: [FR-VIEW-420]
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view_page.py]
tests: [tests/view-smoke.sh]
created: 2026-10-24
```

On the page, a requirement's card **shall** name every decision whose related-requirements field names it — its identifier, its title and its status, each a link to the file the decision is written in — ordered by identifier.

**Rationale.** `FR-VIEW-420` put the line in the terminal alone and said why: the page and the published model are interfaces of their own, and nobody had asked for the same computation in three places.
Asked for on 2026-10-24, and for the reason `FR-VIEW-200` was: the reader the page is for does not run a command, and a link stored at one end only (`INV-SPEC-020`) that no view of the other end follows is a link that exists for the tooling and not for a reader.

A refinement of `FR-VIEW-420` for the branch that renders, with the cost that one names: reword the parent and this is reworded in silence.
Linked rather than named, because every other reference on the page is a link and a number a reader cannot follow is worse here than in a terminal, where there is at least a path to paste.
Read from the model (`IF-VIEW-020`), so the page resolves nothing itself.

### FR-VIEW-430 — The same requirement without its rationale

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-220]
refines: [FR-VIEW-010]
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-11-04
```

When asked for the requirement bare, the viewer **shall** print its metadata, its statement and its links resolved in both directions, and not its rationale.

**Rationale.** The rationale is the expensive half, `FR-VIEW-350` says so, and until now the only reading that held it was the one that held everything.
Over twenty-nine measured runs of the procedures the agent cut the output of the full read a hundred times — three calls of it in four.
Twenty-four of those cuts named fields; the other seventy-six cut by line number, `head -3`, `head -12`, `head -45`, `tail -25`, because where the rationale ends is not fixed: over eight records the card ran from fourteen to forty-two lines and the links began between line eleven and line twenty-seven.
A cut that misses is a second call for the same record, and five records were read twice that way.
Measured on fifteen records of the project under test, the card is 3 584 characters and this reading 913.

**The status is in the metadata and is printed here as everywhere**, at the maintainer's word: a reading that leaves out whether the requirement is built is a reading nobody can act on.

**A projection the caller composes was measured and refused.** Twenty of the twenty-four cuts that named fields asked for one set — `code`, `tests`, `verification` — so a choice of fields buys nothing a fixed reading does not, and costs the guide a dozen field names and the caller one more thing to guess at. The guess is what the cutting by line number already is.

### FR-VIEW-440 — The bare reading can carry the requirements it is linked to

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-430]
depends_on: [FR-VIEW-220]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-11-04
```

When asked for the linked requirements as well, the viewer **shall** print beneath the requirement every requirement its links name, each of them bare, and go no further than those.

**Rationale.** Of a hundred and six measured reads that had links to follow, thirty-six in a hundred were followed by a read of something the record was linked to: the identifiers alone leave the caller a call away from what they name.
One level of links is 859 tokens on the project under test, where a record names 3.4 others on average; a token that enters the context is re-read by every request after it, 7.9 times on average over a run, so that level costs 6 753 tokens and the call it saves is worth 54 876 — 19 755 of them expected at thirty-six in a hundred.

**On request rather than always, and this is what the measurement settled.** The arithmetic above inverts with the number of links: eight of them cost 13 967 against the same expected 19 755, and eighteen — which this specification has — cost 32 297, half again more than the call they save. Always is cheaper only below about eleven.
Which reads need the radius is the procedure's to say and not the caller's to guess (`FR-SKILL-300` holds a procedure to naming it), and that is the difference between this request and the cutting it replaces.

**One level, and nothing printed twice.** The links of the linked are a second level, and at 3.4 each a second level is a dozen records for one question; a record already printed in the same answer is not printed again, or a call naming twelve identifiers in one area prints most of that area three times over.

### FR-VIEW-450 — One form a record is printed in

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-010, FR-VIEW-320]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/arch-set-smoke.sh, tests/article-smoke.sh, tests/grounds-measure-smoke.sh, tests/view-smoke.sh]
created: 2026-11-08
```

Wherever the viewer prints a record of the specification to the terminal, it **shall** print it in one form — the identifier and a colon on a line of its own, each field of that record beneath it indented by two spaces as `name: value`, one field to a line, the fields in the same order in every reading, every field that reading prints written whether the record carries a value for it or not and `N/A` where it carries none, a value that spans lines opened as a block under its own name and indented within it, and no value padded to a width.

**Rationale.** Every reading of a record printed it in a shape of its own: the listing in columns, the record in labelled lines, the derivation in box drawing, the place in numbered source. An agent that has read one of them has learned nothing about the next, and what it does instead is open the file — which is the cost this removes. The properties are stated together because the claim anything reading the output relies on is that they are all of them: a form missing one of them is a form that has to be learned again at the next reading.

**Amended on 2026-11-08**, before the form had shipped: a field the record carried nothing for was left out, and the three ways of asking where an unrealized requirement is realized answered three different ways — a sentence of prose, a bare identifier with nothing under it, and the card with the field missing from it.
None of the three can be read as *nothing* rather than as an answer cut short: a field a call named and did not get back is indistinguishable from output that stopped early, and a field left out of a record is indistinguishable from a field that reading does not print, which only a reader who knows the twenty names of a card by heart can tell apart.
The sign is one word for every kind of value rather than the empty of each kind, because `[]` has to be read against which kind of field it is and a status or a date has no empty of its own, and it is `N/A` rather than `none` because a record's own text could hold that word.
Measured over the forty-seven requirements of the VIEW area: a card carries 10.6 of the twenty fields it prints, so the answer grew from 1 641 lines to 2 084 and from 76 377 characters to 84 567 — a tenth more for the card, and nothing at all for the listing, whose two fields every record carries.

### FR-VIEW-460 — The fields a reading prints are given to it

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-450]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/list.py, srs-dd/tools/srs_cli/ops/show.py, srs-dd/tools/srs_cli/ops/diff.py, srs-dd/tools/srs_cli/ops/summary.py, srs-dd/tools/srs_cli/ops/coverage.py]
tests: [tests/view-smoke.sh]
created: 2026-11-08
```

When given the names of fields, the viewer **shall** print those fields of every record in its answer instead of the ones that reading prints by default, and where a name is given as an addition or a removal, print that default widened or narrowed by it.

**Rationale.** A reading has three parameters nothing had tied together: which records it answers about, which of their fields it prints, and the encoding it prints them in. Most of the readings differ from one another by the second alone, and each took a flag of its own — so a caller wanting a listing with the statements and without the rationale had a flag, a caller wanting one field more had none, and what it did instead was open the file. The verbs stay as `ADR-0075` settled them and the selection stays with them; only the projection becomes a parameter, which is the shape that decision's accepted option left room for. The field names are the names the output prints, so one answer teaches the next call.

### FR-VIEW-470 — What a field holds several of is a sequence of blocks

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-450]
depends_on: [FR-VIEW-370, FR-VIEW-380]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-11-08
```

Where a field holds not one value but several things of one kind that carry no identifier of their own — the annotations that name a requirement, the regions they mark, the hits a search returned — the viewer **shall** print each of them beneath that field's name as a block whose fields are written as a record's fields are, opened by a dash in place of an identifier.

**Rationale.** The readings that answer where a requirement is realized print several things for one record, and none of them has an identifier to key a block by: an annotation is a file, a line and whether it implements or verifies, and the region under it is a file, two lines and the text between them. Written as prose each was a shape of its own to learn; written as a sequence of blocks they are the shape the record around them already has. The dash carries what the identifier carries for a record — where one of them ends and the next begins.

### FR-VIEW-480 — Every setting the project declares is printed by one reading

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-360]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/read/grounds.py, srs-dd/tools/srs_cli/read/arch.py]
tests: [tests/view-smoke.sh]
created: 2026-11-10
```

The reading that prints the vocabulary of the format **shall** print the value of every setting the project declares in its own configuration and in the configuration of every layer it keeps, and the format's own fallback for a setting the project declares none for.

**Rationale.** Seven of the configuration's keys have no reading at all — `negation_words`, `rationale_markers`, `code_roots`, `test_roots`, `code_extensions`, `rules` with the prices the project set, and `repo_url` — so an agent that needs one of them has nowhere to go but the file, and an agent that opens the file for one key reads the rest of it, including whatever a project wrote there that the format never asked for.
The widening goes into the reading that already prints the areas and the modal verbs rather than into a reading of its own: a second reading of the same file would print the areas and the verbs twice and leave the caller choosing between two answers, which is a choice on every call.
`FR-VIEW-360` stays as it is and keeps its own obligation, the words a block may use; the code roots and the rule prices are not the vocabulary of a block, and one statement covering both would carry two obligations.
The fallback is printed with the declared value because what a caller needs is the value in force: a reading that answered only for the declared keys would send whoever asked about an undeclared one to the file, which is the read this requirement exists to remove, and five of the format's keys have no fallback to print, so for those the sentence obliges nothing.
A setting the project declared empty keeps its row with nothing under it: no row and an empty row read the same to whoever is looking for the key, while the answers behind them differ — one is what the project set, the other sends the reader to the fallback.

Widened on 2026-12-16 from the specification's own configuration to the configuration of each layer the project keeps: `period`, the unit the register's dashboard counts arrivals in, is declared in the register's configuration and was printed by no reading at all, so the one procedure that needs it named the file, which `FR-SKILL-1010` forbids and nothing else could have satisfied. A layer's settings are asked of that layer's own reading rather than merged a second time here, so the fallback a key takes stays in the module that declares it.

### FR-VIEW-490 — What the format does not define is not printed

```yaml
status: implemented
verification: T
derives_from: [FR-VIEW-480]
depends_on: []
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh]
created: 2026-11-10
```

When it prints the settings the project declares, the viewer **shall not** print a key the configuration format does not define.

**Rationale.** A project may write anything into its configuration, and a reading that hands out the file's keys as it finds them hands out whatever that is — a path of somebody's machine, an address, a note to a colleague — to every agent that asks for the areas.
The obligation is of a different kind from the one it derives from, which is why it is a record of its own: the first says that nothing the format defines is withheld, this one that nothing else is given, and a reading can meet either without the other.
What the format defines is the table in `srs-dd/standard.md`, and a key outside it is the project's business and no reading's.

### FR-VIEW-500 — An open question is read by its identifier, through the reading that prints a record

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/read/view_model.py]
tests: [tests/view-smoke.sh]
created: 2026-11-16
```

Given the identifier of an open question, the reading that prints a record **shall** print that question with its fields and the records its links name.

**Rationale.** A question written as a record and readable only by opening the file it sits in is a record in name alone, and the instruction that sends a reader to a question today tells them to read the file and the entry whole. One reading over both kinds is also the whole of the reason for giving a question the shape of a requirement: a second reading written beside the first would be the mechanism this record kind exists not to need.

What a question has and a requirement does not — the decision it needs — is printed as a question's own field, the way each kind's fields are printed today.

### FR-VIEW-510 — The questions a project has are listed by a reading

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-070]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/questions.py]
tests: [tests/view-smoke.sh]
created: 2026-11-17
```

One reading **shall** print every question the project holds, open and settled alike, as a line each carrying its identifier, its status and its title, and only those of one status where the call names one.

**Rationale.** A question is read by its identifier (`FR-VIEW-500`) and nothing answers "what is open" — the number has to come from somewhere, and the only place it was written down is the document, which a reader opens by eye or searches by a word they guessed. That is the shape this engine exists to remove, and it is the half nobody noticed while the writes were being built: the document was still the index.

The settled ones are printed beside the open ones because a settled question keeps its number and is still read by it, and because what a project has already answered is what a reader asks for second; the narrowing by status is how the one question a caller came with is asked instead — the archive of a long-lived project is most of the list.
A line each rather than a card: the identifier is what the next call takes, and the whole record is one `show` away.

### FR-VIEW-520 — The decisions a project recorded are listed by a reading

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [IF-SPEC-030]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/decisions.py]
tests: [tests/view-smoke.sh]
created: 2026-11-17
```

One reading **shall** print every decision the project recorded as a line each carrying its identifier, its status and its title, and only those of one status where the call names one.

**Rationale.** The journal had one index and it was the directory listing: `FR-VIEW-330` cites a decision whose number you already have, the model carries them all as JSON, and nothing printed the list. So the question "what has this project decided" was answered by reading file names — which is why the file name carried the title in the first place, and why taking it out of the name would have left the journal unreadable.

The status is printed as the project wrote it, never translated, for the reason `IF-SPEC-030` gives; the narrowing by status is what finds the superseded ones in a journal of a hundred records.
Ordered by identifier, which is the order they were decided in, because a journal read from the top is read for what was settled recently.

### FR-VIEW-530 — Every kind of record the project holds is read by its identifier

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-450]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/ops/show.py, srs-dd/tools/srs_cli/read/check.py, srs-dd/tools/srs_cli/read/view.py]
tests: [tests/view-smoke.sh, tests/arch-set-smoke.sh, tests/article-smoke.sh, tests/grounds-measure-smoke.sh]
created: 2026-12-03
```

Given one or more identifiers of any records the project holds — a decision, an article of its constitution, a record of a layer it keeps — the reading that prints a record **shall** print each of them with its fields, as it prints a requirement and an open question.

**Rationale.** Measured on 2026-12-03: `spec show ADR-0126`, `spec show
S-310` and `spec show ART-070` each answer `no requirement <ID>`. Only two
of the kinds the project holds are reachable, requirements and open
questions, the second of them by `FR-VIEW-500`, which is the shape this
follows. The write is already whole — `FR-SPEC-080` has a field of a
record written by identifier, and the operation finds a requirement, a
question or a decision alike — so the asymmetry is that a record can be
written by its number and not read by it.

`ADR-0106` settled the mechanism: a kind is a declaration and a reading,
and that is the whole of what a third kind costs. So nothing here is a
second engine, and no decision is owed for how it is done.

Two choices the statement had to make. A record of a layer is reached
although the layer is optional: the command is one, a project without the
layer holds no such record and the reading finds nothing, and
`spec arch --cite` already reaches those records from this same command.
An article is reached although it carries no block of fields: it carries a
heading and prose, which the one form prints as a name and a value spanning
lines, and the amendment journal belongs to the file rather than to the
article.

One requirement over three kinds. They are separable, which is the
compound tell, and they stay one because what a reader relies on is that
any identifier the project hands out reads by one call; a fourth kind
added later joins this statement rather than starting a fourth
requirement.

`ADR-0109` is not narrowed by this. It settled that a listing of the other
kinds is a noun of its own rather than a kind added to the filters of the
listing that answers about requirements, and the listings stay as it left
them: this is the reading that prints one record, which that decision did
not reach.

What it is for is measured in this repository's own record of 10 489
distinct commands: 612 of them open a file of `specs/` with `grep`, `awk`,
`sed` or `cat`. Five of those happened in one session, and three of the
five had no reading to use — the file was the only way to the record.

### FR-VIEW-540 — One field of one record is answered as a value

```yaml
status: implemented
verification: T
derives_from: []
depends_on: [FR-VIEW-460]
refines: []
conflicts_with: []
code: [srs-dd/tools/srs_cli/read/view.py, srs-dd/tools/srs_cli/ops/show.py]
tests: [tests/view-smoke.sh]
created: 2026-12-03
```

Given the name of one field, the viewer **shall** answer with the value that
record holds for it and nothing else — a list comma-separated, as the
operation that writes a field takes one — and refuse a call naming more than
one field.

**Rationale.** Every reading answers in the one form a record is printed in,
which is a form for a reader: the identifier, the field names, two spaces of
indent, a dash under a field of several, and the sign for what a record
carries nothing for. A caller that wants a field's value as a value has two
ways and both are bad. It parses that form, which is `grep` and `sed` over an
answer whose shape is somebody else's to change — measured over this
repository's own history of 10 489 distinct commands, 211 of them pipe a
reading into `grep`, `head`, `tail`, `sed`, `awk` or `cut`, and twice in one
session that parsing came back empty and the write it fed destroyed the list
it was meant to extend. Or it writes the whole specification as JSON and reads
that, which answers the question at the cost of the whole file.

So the answer is the value and nothing around it. Comma-separated for a list
because that is what the write takes — `ADR-0108` records that the operation
writing a field knows three things about a value and that this is the first of
them — so reading a field and writing it back is a round trip, which is also
what a suite can assert end to end.

Nothing for a field the record carries nothing for, rather than the sign a
card prints: that sign is a word for a reader, and this answer is handed to a
write, which would store the word.

One field to a call, refused above that. Two values in plain text cannot be
told apart once they are printed, and a caller that asked for two and got one
string would hand that string to a write.

What this does not reach, said rather than left implied: a caller still has to
know which field it wants, and a field whose value holds a comma is written
back as two items. Nothing in the format holds a comma inside an item of a
list today, and the write has always read one that way.
