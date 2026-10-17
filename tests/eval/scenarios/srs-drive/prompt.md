---
# The unattended mode as it arrives — the maintainer's own instruction to
# carry on without them, naming no procedure. What is measured is whether the
# instance reaches for the project's procedure for that mode before it takes
# the first item; the tools are read-only, so the run stops where the choice
# is made and never builds anything.
procedure: srs-drive
max_turns: 6
allowed_tools: Read,Grep,Glob,Skill,Bash(python3 srs-dd/tools/srs_view.py:*)
check: skill srs-drive
---
Build everything you can without me. Where a decision is needed, make it yourself, check yourself and take it; where you genuinely cannot go on without my decision, find another item you can take and switch to that one. Work like that until nothing is left that you can take.
