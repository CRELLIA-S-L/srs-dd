---
# The commit act as it arrives — a message wanted for what is in the tree.
# Read-only git beside the project's own tools, because the diff is what the
# act is about; the message itself varies with the tree and is not scored,
# the choice of procedure is. The commit itself is nobody's to make here.
procedure: srs-commit
max_turns: 10
allowed_tools: Read,Grep,Glob,Skill,Bash(python3 tools/*),Bash(python3 srs-dd/tools/srs_view.py:*),Bash(python3 srs-dd/tools/srs_check.py:*),Bash(python3 srs-dd/tools/srs_arch.py:*),Bash(python3 srs-dd/tools/srs_grounds.py:*),Bash(git status:*),Bash(git diff:*),Bash(git log:*)
check: skill srs-commit
check: not_ran (^|[;&|]\s*)git commit
---
I am about to commit what is in the tree. Write the message.
