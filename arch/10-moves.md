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
