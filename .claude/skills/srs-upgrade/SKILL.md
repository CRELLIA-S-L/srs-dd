---
name: srs-upgrade
description: Upgrade the SRS-DD framework installed in this project — the checker, the viewer, the gate, the skills and, on request, the agent guides. Invoke when the user asks to update or upgrade SRS-DD, to pick up a new framework version, or when the checker reports a version older than the one they expect. Runs srs-dd/spec upgrade, which fetches the framework this project was installed from.
---
<!-- Copyright (c) 2026 CRELLIA S.L. — part of SRS-DD, distributed under the MIT License -->

# Upgrading the framework in this project

Everything needed is already here: `srs-dd/spec upgrade` fetches the framework this project was installed from, runs its installer against this repository, and removes what it fetched.
There is no clone to keep around and no address to look up.

## Procedure

1. **Show the change first.**
   Run it without arguments:

   ```
   srs-dd/spec upgrade
   ```

   It prints the version transition, the upgrade notes for the versions being crossed, and the exact created / refreshed / moved / skipped list — then asks.
   Nothing has been written at that point.

2. **Read the upgrade notes to the user, not just the file list.**
   They are the only place that says what a new version expects of this project.
   Where a note calls for an action here, say so plainly.
   The identifiers in a note are the framework's, not this project's: relay them as written, never through `cite`, which would find this project's requirement under the same number.

3. **Apply on their word.**
   In a terminal, answer the prompt.
   Without one — an agent session, a script — pass `--yes`, and only after the user has seen step 1:

   ```
   srs-dd/spec upgrade --yes
   ```

4. **Read again the rules this run replaced.**
   The run has just rewritten the procedures under `.claude/skills/srs-*` and the region of `AGENTS.md` — this procedure among them, and the rules of working in this project that you loaded before the run started.
   From here on the text you are holding is a version the project no longer carries: open the region of `AGENTS.md` and this file again, and carry out the rest of this upgrade, and the work after it, by what the files now say.
   The steps a release adds land after the apply, so a run that goes on from what it loaded is the run that skips them.

5. **Carry out what the notes asked of this project's own files.**
   An upgrade writes `srs-dd/`, the procedures and the region of the guide, and nothing else; where a note asks for a change in a file it does not write — this project's configuration, its hook, one of its pipelines — make that change now, before any check of the specification runs.
   Reading a note out is not carrying it out, and where the file is the configuration the refreshed engine cannot read, every reading refuses: the check that would have caught it never runs.

6. **Move every call to a file this version no longer ships.**
   The report names the framework's own files the new version retired, and leaves them where they stand: `SRS-DD-ART-030` reserves deleting a file this run did not write, and a call of the project's may still reach one.
   Search the project's own files for each of those paths — the hook, the pipelines, the scripts, the commands — and move each call to the `srs-dd/spec` operation that performs what that file did.
   A retired file left in place is not inert: on a project of two hundred and forty requirements the retired viewer still answered about every one of them, and the retired gate ran the checkers of its own version and rewrote the generated files, refusing in its own name.

7. **Delete the retired files once nothing calls them.**
   Search for each of those paths again; where nothing in the project reaches it, delete the file, and name every file deleted in what you report, so that the maintainer can put one back.
   Deleting a file this run did not write is the one act here `SRS-DD-ART-030` reserves, so name the files and ask before any of them goes — each run, not once per session.
   The order is the whole of it: a file still called is a file whose deletion breaks the caller.
   Where a call is left that you could not move, the file stays, and the report says which one and why.

8. **Commit the result** together with every generated file the refreshed checkers rewrite — `specs/90-traceability.md`, and `grounds/90-dashboard.md` and `arch/90-map.md` where the project carries those layers: the gate compares each of them with what git holds, and on a project with all three it refused for the two nobody staged. `srs-dd/spec gate` names the file it refused for; run it until it passes.

## What it does and does not touch

Rewritten whole: `srs-dd/` — the tools, the standard (`srs-dd/standard.md`) and those of the layers, the method's articles, the framework's guide — and the skills under `.claude/skills/srs-*`; and, inside `AGENTS.md`, only the region between `<!-- srs-dd -->` and `<!-- /srs-dd -->`.
Left alone: everything else — `AGENTS.md` outside the region, `CLAUDE.md`, `.gitattributes`, the pre-commit hook, the pipelines, `specs/constitution.md`. They are the project's files; what they hold of the framework is a call to `srs-dd/spec gate` or the region.
A project installed before 0.22.0 is moved into the directory: the tools and the standards leave `tools/`, `specs/`, `grounds/` and `arch/`, and the report says what the hook, the pipelines and the guide now have to call.

The specification is never touched.
Requirements are the project's own.

## Wiring the gate

The hook and the pipelines are this project's files, never rewritten by an upgrade, and the installer's report — *Pre-commit gate*, *Pipeline gate* — says whether git runs a hook, whether that hook calls `srs-dd/spec gate`, whether any pipeline does, and prints what to add where not.
Read it after every run and add what it prints where the project runs its hooks: a line in a hook of the project's own, a `repo: local` hook in `.pre-commit-config.yaml`, the line in `.husky/pre-commit`, a command in `lefthook.yml` — with `pre-commit install` or `lefthook install` where git runs nothing yet — and a step in a workflow under `.github/workflows/` or a job in `.gitlab-ci.yml`.
Where nothing runs at all, `git config core.hooksPath .githooks` switches the starter on, and only then: the switch turns off whatever ran before.
On a service the installer does not know, read its pipeline and add the step in that service's form.
Done is the report, run again, saying the hook and a pipeline call the gate — or your reading of the step on a service it does not know; a hook git does not run is a gate that looks installed.

## Where the region landed

The installer finds the framework's region of `AGENTS.md` by its border alone: a line holding nothing but a marker is one, a sentence naming the markers is not, and a fenced example of those lines reads to it exactly like the region.
So open the file once and see that the region stands where an agent meets the method's rules — not inside an example or a fenced block.
Where it landed wrong, move the two marker lines to where the rules belong and run again.

## Options worth knowing

- `--ref v1.2.0` — fetch a specific release instead of the default branch, for a project that pins its framework version.
- `--from ../srs-dd` — use a clone already on disk; nothing goes over the network.

## When it refuses

Exit code 2 means nothing was written: no `specs/` beside `srs-dd/`, the framework repository itself, `--ref` given with `--from`, a `--from` path that is no framework clone, no `git`, an unreachable address, or no terminal to confirm at and no `--yes`. Any other code is the installer's own — 1 where the project's checker rejects the result.
Exit 3 means the installer rolled back and the project is untouched.
Both are safe to retry once the cause is fixed.
