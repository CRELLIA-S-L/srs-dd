#!/usr/bin/env bash
# Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License
# The standards name every value their tools define — the requirement types,
# the verification methods, the files the checker does not read, the
# register's kinds, keys, statuses, grades, classes, periods and confidence
# levels, its configuration, and the layer's statuses and required keys —
# and the viewer's own tables of the checker's vocabulary cover it. Each
# list is prose or a table a person keeps; the tuples are in the code, and
# nothing else compares the two.
set -eo pipefail
unset GIT_INDEX_FILE GIT_DIR GIT_WORK_TREE GIT_OBJECT_DIRECTORY
unset GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_PREFIX GIT_COMMON_DIR
cd "$(dirname "$0")/.."

# file implements: INV-SPEC-110
# file verifies: FR-SPEC-070, FR-VIEW-390, FR-VIEW-050, INV-SPEC-110, FR-SKILL-450
# file verifies: IF-ARCH-050, IF-SPEC-050, IF-ARCH-110
python3 - <<'PY'
import re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tools"); sys.path.insert(0, "srs-dd/tools")
from srs_cli.read import arch as srs_arch
from srs_cli.read import arch_doc
from srs_cli.read import check, view_model, view_page
from srs_cli.read import grounds as srs_grounds


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def section(text, heading):
    start = text.find("\n## %s\n" % heading)
    if start < 0:
        return ""
    end = text.find("\n## ", start + 1)
    return text[start:end if end >= 0 else len(text)]


def both_ways(where, named, defined):
    named, defined = set(named), set(defined)
    return (["%s does not name `%s`" % (where, value) for value in sorted(defined - named)]
            + ["%s names `%s`, which the tool does not define" % (where, value)
               for value in sorted(named - defined)])


def mentioned(where, text, values):
    return ["%s never names `%s`" % (where, value) for value in values
            if "`%s`" % value not in text]


def backticked(line):
    return re.findall(r"`([^`]+)`", line)


def table_keys(text):
    return [m.group(1) for m in re.finditer(r"^\| `([^`]+)` \|", text, re.M)]


# --- Negation first: each kind of comparison reports a value left out and,
# --- where it compares both ways, one the tool does not define.
assert both_ways("x", ["a", "c"], ["a", "b"]) == ["x does not name `b`",
                                                  "x names `c`, which the tool does not define"]
assert mentioned("x", "only `a` here", ["a", "b"]) == ["x never names `b`"]
assert table_keys("| `a` | x |\n| b | y |\n| `c` | z |\n") == ["a", "c"]
print("standard-vocabulary: a value a list leaves out, or one the tool does not define, is red")

found = []
spec = read("srs-dd/standard.md")

# The requirement types, on the one line that lists them.
types_line = next((line for line in spec.splitlines() if line.startswith("**Types:**")), "")
found += both_ways("srs-dd/standard.md, the Types line", backticked(types_line), check.TYPES)

# The files and directories the checker reads no requirement from, in the map.
the_map = "\n".join(line for line in section(spec, "Map").splitlines() if line.startswith("|"))
found += mentioned("srs-dd/standard.md's map", the_map,
                   sorted(check.SKIP_FILES) + ["%s/" % name for name in sorted(check.SKIP_DIRS)])

# The verification methods, one row each in the verification document.
verification = read("specs/50-verification.md")
methods = [value for value in table_keys(section(verification, "Verification") or verification)
           if len(value) == 1]
found += both_ways("specs/50-verification.md, the table of methods", methods, check.VERIFICATIONS)

# The register: a heading per kind, and every key, status, grade, class,
# period and confidence level named where a reader looks for it.
grounds = read("srs-dd/grounds.md")
for kind, name in sorted(srs_grounds.KINDS.items()):
    if "### `%s` — %s" % (kind, name) not in grounds:
        found.append("srs-dd/grounds.md has no heading for `%s` — %s" % (kind, name))
found += mentioned("srs-dd/grounds.md", grounds,
                   sorted({key for keys in srs_grounds.REQUIRED.values() for key in keys}))
found += mentioned("srs-dd/grounds.md", grounds,
                   sorted({status for statuses in srs_grounds.STATUSES.values() for status in statuses}))
found += mentioned("srs-dd/grounds.md", grounds,
                   srs_grounds.GRADES + srs_grounds.CLASSES + srs_grounds.PERIODS + srs_grounds.TESTABLE_KINDS)
found += mentioned("srs-dd/grounds.md", grounds, [str(level) for level in srs_grounds.CONFIDENCES])
config = section(grounds, "Configuration")
config = config[:config.find("**Rules.**")] if "**Rules.**" in config else config
found += both_ways("srs-dd/grounds.md, the configuration table", table_keys(config), srs_grounds.DEFAULTS)

# The layer: its statuses on the status row, and a row for each required key —
# per kind of record, since the layer holds three and each table is read inside
# the section that owns it. Read over the whole file, the move's keys would
# arrive as the element's and every one of them would read as invented.
arch = read("srs-dd/arch.md")


def keys_of(text):
    return [key for key in table_keys(text)
            if re.search(r"^\| `%s` \| required" % re.escape(key), text, re.M)]


def status_values(text):
    row = next((line for line in text.splitlines() if line.startswith("| `status` |")), "")
    return backticked(row)[1:]


element = section(arch, "The record")
found += both_ways("srs-dd/arch.md, the status row", status_values(element), srs_arch.STATUSES)
found += both_ways("srs-dd/arch.md, the required keys", keys_of(element), srs_arch.REQUIRED_KEYS)
move = section(arch, "The move record")
found += both_ways("srs-dd/arch.md, the move status row", status_values(move),
                   srs_arch.MOVE_STATUSES)
found += both_ways("srs-dd/arch.md, the move keys", keys_of(move), srs_arch.MOVE_KEYS)
shape = section(arch, "What a part is made of inside")
found += both_ways("srs-dd/arch.md, the shape status row", status_values(shape),
                   srs_arch.STATUSES)
found += both_ways("srs-dd/arch.md, the shape keys", keys_of(shape), srs_arch.SHAPE_REQUIRED)
found += both_ways("srs-dd/arch.md, every shape key", table_keys(shape), srs_arch.SHAPE_KEYS)

# The viewer keeps its own tables of the checker's vocabulary: a method it
# cannot name, a link it cannot label backwards, a status with no colour,
# or a field the comparison between two revisions skips is the viewer
# falling behind the checker. The three tables sit where they are read —
# the page's two on the page, the label both projections use in the model.
found += both_ways("view_page.py METHODS", [key for key, _label in view_page.METHODS],
                   check.VERIFICATIONS)
found += both_ways("view_model.py INCOMING_LABEL", view_model.INCOMING_LABEL,
                   check.LINK_FIELDS + ("superseded_by",))
page_css = read("srs-dd/tools/srs_cli/read/view_page.py")
found += ["view_page.py has no colour for the status `%s`" % status for status in check.STATUSES
          if ".st-%s {" % status not in page_css]
# The fields two revisions are compared on: every field but `created`,
# which is written once and never changes, and the title.
found += both_ways("view_model.py DIFF_FIELDS", view_model.DIFF_FIELDS,
                   (check.KNOWN_FIELDS - {"created"}) | {"title"})

# --- The published pages: the standard defines the set, each renderer carries a
# --- copy of it, and a copy is only safe while something holds it to the table
# --- (INV-SPEC-110). Both columns, since the label is what a reader clicks.
pages_section = section(spec, "Published pages")
table = [row for row in pages_section.splitlines() if row.startswith("| `")]
defined = [(re.search(r"^\| `([^`]+)` \| (.+?) \|", row).group(1),
            re.search(r"^\| `([^`]+)` \| (.+?) \|", row).group(2).strip())
           for row in table]
if not defined:
    found.append("srs-dd/standard.md has no Published pages table, which three renderers copy")
for module, where in ((view_page, "srs-dd/tools/srs_cli/read/view_page.py"),
                      (arch_doc, "srs-dd/tools/srs_cli/read/arch_doc.py"),
                      (srs_grounds, "srs-dd/tools/srs_cli/read/grounds.py")):
    carried = list(module.PAGES)
    if carried != defined:
        found.append("%s carries %s and the standard's table defines %s"
                     % (where, carried, defined))
    own = module.OWN
    if own not in [name for name, _label in defined]:
        found.append("%s calls itself %s, which the standard's table does not name"
                     % (where, own))

# --- What of the framework's lives outside srs-dd/, said in the standard
# --- (FR-SKILL-450): the procedures by their prefix, and the region of the
# --- guide by its markers, beside the directory itself.
for phrase in ("`srs-dd/`", "`.claude/skills/srs-*`", "<!-- srs-dd -->", "edited only under another name"):
    if phrase not in spec:
        found.append("srs-dd/standard.md does not say %s, which FR-SKILL-450 asks of it" % phrase)

# --- The specification's configuration: the keys the tools read, both ways.
# The keys this format defines are the checker's own table of them, which the
# reading of the settings walks as well, so the standard's table is compared
# with one place and not with a list kept by hand. Which tool reads each of
# the keys the checker holds no fallback for is asked of that tool below.
READ_ELSEWHERE = {"rules": "srs-dd/tools/srs_cli/read/check.py", "repo_url": "srs-dd/tools/srs_cli/read/view_model.py",
                  "framework_url": "srs-dd/tools/srs_cli/ops/upgrade.py", "line_width": "tools/srs_init.py",
                  "project_name": "tools/srs_init.py"}
for key, tool in sorted(READ_ELSEWHERE.items()):
    if '"%s"' % key not in read(tool):
        found.append("%s does not read `%s`, which this suite says it does" % (tool, key))
spec_config = section(spec, "Configuration")
spec_config = spec_config[:spec_config.find("**Rules.**")] if "**Rules.**" in spec_config else spec_config
found += both_ways("srs-dd/standard.md, the configuration table", table_keys(spec_config),
                   set(check.FORMAT_KEYS))

# --- A flag an element's `interface` names is a copy of what the tool it
# --- carries defines (INV-SPEC-110): the field is prose a person reads, and a
# --- flag that left the tool would otherwise stay in it for ever.
import glob
import os
elements = "arch/00-elements.md"
declared_ids = set()
for spec_file in sorted(glob.glob("specs/**/*.md", recursive=True)):
    declared_ids |= set(re.findall(r"(?m)^### ((?:FR|NFR|IF|INV|CON)-[A-Z0-9_]+-\d{3,}) — ",
                                   read(spec_file)))
if os.path.exists(elements):
    text = read(elements)
    for block in re.split(r"(?m)^### ", text)[1:]:
        eid = block.split(" ", 1)[0]
        face = re.search(r"^interface: (.*)$", block, re.M)
        carries = re.search(r"^carries: \[(.*?)\]", block, re.M | re.S)
        if not face or not carries:
            continue
        held = []
        for path in (p.strip().rstrip("/") for p in carries.group(1).split(",") if p.strip()):
            if os.path.isfile(path):
                held.append(path)
            elif os.path.isdir(path):
                held += [p for p in glob.glob(os.path.join(path, "**", "*"), recursive=True)
                         if os.path.isfile(p)]
        carried_text = ""
        for path in held:
            try:
                carried_text += read(path)
            except (OSError, UnicodeDecodeError):
                pass
        for flag in sorted(set(re.findall(r"--[a-z][a-z-]+", face.group(1)))):
            if flag not in carried_text:
                found.append("arch/00-elements.md: %s names %s in its interface and carries "
                             "no file that defines it" % (eid, flag))
        # A requirement an interface points at is a copy of the specification's own list.
        for rid in sorted(set(re.findall(r"\b(?:FR|NFR|IF|INV|CON)-[A-Z0-9_]+-\d{3,}\b",
                                         face.group(1)))):
            if rid not in declared_ids:
                found.append("arch/00-elements.md: %s names %s in its interface and the "
                             "specification does not carry it" % (eid, rid))

# --- What a rule can cost, in each standard beside its checker.
for path, module in (("srs-dd/standard.md", check), ("srs-dd/grounds.md", srs_grounds), ("srs-dd/arch.md", srs_arch)):
    found += mentioned(path, read(path), module.SEVERITIES)

# --- The glossary's rows that list a tool's set.
glossary = read("specs/00-glossary.md")
record_row = next((line for line in glossary.splitlines() if line.startswith("| Record |")), "")
found += ["specs/00-glossary.md, the Record row, does not name the kind %s" % name
          for name in srs_grounds.KINDS.values() if name not in record_row]
lexicon_row = next((line for line in glossary.splitlines() if line.startswith("| Lexicon |")), "")
# The row says them in words: `modal_verbs` is "modal verbs" there.
found += ["specs/00-glossary.md, the Lexicon row, does not name the %s" % key.replace("_", " ")
          for key in ("modal_verbs", "negation_words", "rationale_markers")
          if key.replace("_", " ") not in lexicon_row]

# --- INV-SPEC-110: a copy of a tool's list, in another file, held to it.
import os
generated = [os.path.relpath(p, os.getcwd())
             for p in (check.TRACE, srs_grounds.Register().dashboard, srs_arch.Layer().map)]
guide_generated = next((line for line in read("AGENTS.md").splitlines() if line.startswith("- **Generated files**")), "")
found += ["AGENTS.md, Generated files, does not name %s" % path for path in generated if path not in guide_generated]
map_rows = the_map
found += ["view_model.py expects %s as prose and the standard's map has no row for it" % name
          for name in view_model.PROSE_EXPECTED if "`%s`" % name not in map_rows]
found += ["view_model.py excludes %s from prose, and the checker reads requirements from it" % name
          for name in view_model.PROSE_EXCLUDED if name not in check.SKIP_FILES]
for tool in ("tools/srs_init.py", "srs-dd/tools/srs_cli/ops/upgrade.py"):
    # The two files declare the same flag and wrap it differently, so the
    # pattern spans the break between the name and the choices.
    choices = re.search(r'"--period",\s*choices=\(([^)]*)\)', read(tool))
    offered = re.findall(r'"([a-z]+)"', choices.group(1)) if choices else []
    found += both_ways("%s --period" % tool, offered, srs_grounds.PERIODS)
import srs_cite_eval
kinds = {kind: "grounds" for kind in srs_grounds.KINDS}
kinds["E"] = "arch"
if srs_cite_eval.LAYERS != kinds:
    found.append("srs_cite_eval.py LAYERS does not map each record kind to the operation that cites it: %s"
                 % srs_cite_eval.LAYERS)
import srs_release
release_line = next((line for line in read(".claude/skills/srs-release/SKILL.md").splitlines() if "The command edits" in line), "")
for path in srs_release.TOUCHED:
    name = os.path.relpath(path, os.getcwd()) if os.path.isabs(path) else path
    if name == "specs/90-traceability.md":
        continue
    if "`%s`" % name not in release_line:
        found.append("the srs-release procedure does not say the command edits %s" % name)
if "the matrix" not in release_line:
    found.append("the srs-release procedure does not say the command edits the matrix")
import srs_proc_eval
found += mentioned("srs_proc_eval.py's docstring", srs_proc_eval.__doc__.replace("check: ", "check: `").replace(" NAME", "` NAME").replace(" REGEX", "` REGEX"), srs_proc_eval.CHECK_KINDS)

for line in found:
    print("  " + line)
if found:
    print("standard-vocabulary: %d problem(s)" % len(found))
    sys.exit(1)
print("standard-vocabulary: the standards and the viewer name every value the tools define")
PY
