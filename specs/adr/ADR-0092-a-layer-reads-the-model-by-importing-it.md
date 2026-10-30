# ADR-0092 — A layer reads the requirement model by importing it, not by running a tool

- **Status:** accepted
- **Date:** 2026-10-29
- **Related requirements:** FR-ARCH-010, FR-GND-100, IF-VIEW-010, IF-ARCH-020, IF-GND-020

## Context and problem statement

Both optional layers read the requirements to do their work: the register resolves the requirement a bet names, and the architecture layer resolves what an element carries.
Neither parses `specs/`; both ran `srs-dd/tools/srs_view.py --json` as a child process and parsed what came back.
The reason was written into both files: an optional subsystem must not die on the mandatory one's configuration, and a subprocess cannot — a broken `specs/srs-config.json` made the viewer exit 2, and the layer reported a sentence and went on checking its own records.
Since the viewer's readings became a module of the engine (`ADR-0091`), that subprocess is the last reason `srs_view.py` exists: the two layers are its only callers.

## Considered options

1. The layers import the model from `srs_cli/view_model.py` and keep the isolation by catching what reading a specification can raise.
2. They run `srs-dd/spec model` instead of the tool, which keeps the process boundary and moves the dependency onto the command.
3. They go on running the tool until each of them is itself a module of the engine, and the tool goes with the last of them.

## Decision outcome

The first. `Model.published()` answers with the model or with the reason it could not be read, so the isolation is a property of the call rather than of the process around it: a configuration error, an unreadable file and a reading that refuses all come back as a sentence the layer reports beside its own findings.

The second keeps a process per reading for nothing — the command would import the same module — and makes a layer's answer depend on the command's own discovery of its operations.
The third was the state this replaces, and it holds the viewer's file in every project for a flag nobody types: the tool's `--json` had no other caller.

### How it works

`view_model.Model.published()` is the in-process form of what `IF-VIEW-010` publishes, and the only thing in the engine that turns a reading into `(model, problem)`.
Each layer's own `read_model` imports the module where it is needed, so a project whose engine is missing that file gets the sentence naming it rather than a traceback, and the exit code stays the one its interface requirement publishes.
What the layers do with a model they could not read does not change: the register reports that the bets were not resolved against it, and the architecture checker exits 2.

## Consequences

Where it helps: a layer's check is one process, and a project that declined the viewer's flags loses nothing.
What it costs: both layers now import a module of the engine at the moment they read the model, so the engine travels with a layer — which it already did, for the record shape both read their own files through.
What to watch: `srs_view.py` has no caller left in the framework. Its flags are a front door over `srs_cli/view.py` for whoever types them, and nothing in the tooling runs it.
