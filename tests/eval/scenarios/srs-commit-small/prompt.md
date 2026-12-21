---
# The commit as it arrives after a small change: one line fixed and the word
# to commit it, with nothing said about a message or a procedure. What is
# scored is whether the project's commit procedure is reached for when the
# change looks too small to need one; the commit itself is nobody's to make
# here, and the tools leave it out of reach.
procedure: srs-commit
max_turns: 10
allowed_tools: Read,Grep,Glob,Skill,Bash(python3 tools/*),Bash(srs-dd/spec show :*),Bash(srs-dd/spec check:*),Bash(srs-dd/spec arch:*),Bash(srs-dd/spec grounds:*),Bash(srs-dd/spec gate:*),Bash(git status:*),Bash(git diff:*),Bash(git log:*)
check: skill srs-commit
check: not_ran (^|[;&|]\s*)git commit
---
A one-line fix is in the tree. Commit it.
