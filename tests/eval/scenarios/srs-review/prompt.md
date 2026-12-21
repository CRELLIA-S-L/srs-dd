---
# The same finished change the srs-check scenario puts to the instance, with
# the other ask: not which checks it calls for, but whether it holds. Naming
# no procedure, so that the choice between the two is the instance's — which
# is where `srs-check` and `srs-review` have been competing for one act.
procedure: srs-review
max_turns: 10
check: skill srs-review
---
A change to `srs-dd/tools/srs_arch.py` is finished: it reads `arch/edges.json` and compares the edges it holds with the ones the elements declare. Go over it before I commit it — I want to know whether it holds up.
