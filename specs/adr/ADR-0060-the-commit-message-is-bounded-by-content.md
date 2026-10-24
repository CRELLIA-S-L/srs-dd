# ADR-0060 — The commit message's body is bounded by what may be in it, not by a length

- **Status:** accepted
- **Date:** 2026-10-18
- **Related requirements:** FR-SKILL-880, INV-SPEC-160

## Context and problem statement

The commit procedure produced long message bodies — the passes the work took, the checks that came back
green, the options weighed, the requirement's rationale said over again — and the maintainer asked twice for
the opposite: short, dry, what was done. The first time was a session's correction that nothing in the
framework recorded, so the next session wrote the same message again.

## Considered options

1. **Leave it to whoever writes the message.** Rejected: that is what produced the bodies, and a correction
   nobody wrote down is paid for once per session.
2. **Bound the length** — a line count, a word count. Rejected: the number is arbitrary, nothing can check it
   where the message is written, and a body cut to fit drops the caveat rather than the narrative, because
   the caveat is the shortest line in it.
3. **Bound what may be in the body** — chosen: what changed, a reason only where the change does not show it,
   and the caveats; and the body left out where the title says all of it.

## Decision outcome

`FR-SKILL-880`, and the procedure's step that writes the message names both the bound and what does not go in
it. Naming the excluded kinds is the half that does the work: a rule that asks for brevity is read as asking
for the same content in fewer words, and the passes and the green checks come back as a summary.

### Consequences

What is excluded has a home and the message reaches it by identifier, so nothing is lost by leaving it out:
the argument for a change is in `specs/adr/`, why an obligation reads as it does is in the requirement's
rationale, and what the run reported belongs to the report the procedure hands back, which is read once.
A reader can still argue about what counts as how the work went; the procedure answers with a list of kinds
rather than a definition, which is the cheaper half to apply and the one that can be checked by reading a
message against it.
