<!-- The redraws this layer has agreed: what changes hands, between which parts, and the decision it stands on. -->

# Moves

### M-010 — The baseline and the dating command become operations

```yaml
status: done
from: [E-040]
to: [E-140]
moves: [srs-dd/tools/srs_cli/ops/baseline.py, srs-dd/tools/srs_cli/ops/dates.py]
adr: ADR-0082
```

Hands two of the three commands a maintainer runs by hand to the command they are already reached through, because their code is the plugin's now.

**Rationale.** The redraw is the code's, not the boundary's: freezing a specification and dating one were operations of `E-140` before this and computed in `E-040`, and `ADR-0082` put the computing where the operation is.
What is left in the part they came from is the release command, which has no operation and is not reached through the command at all.

### M-020 — The gate becomes an operation

```yaml
status: done
from: [E-090]
to: [E-140]
moves: [srs-dd/tools/srs_cli/ops/gate.py]
adr: ADR-0082
```

Hands the gate's own program to the command it is reached through, leaving the part it came from what makes the rules binding: the suites, the hook, this repository's pipeline and the templates a target installs.

**Rationale.** The gate was a tool so that a hook could call one thing and an upgrade could move it (`ADR-0037`), and both are still true of the operation that replaced it.
What it stops being is a file of its own: the checkers it runs answer with their reports (`ADR-0081`), so the gate is the plugin that reads them and compares what they wrote.
`E-090` keeps every requirement it held, because each of them is also carried by a hook, a template or a suite that part owns.
