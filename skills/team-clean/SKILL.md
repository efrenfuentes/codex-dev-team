---
name: team-clean
description: Preview and remove a clean, explicitly selected managed worktree while retaining its branch and reports.
---

Use only for explicit $team-clean. Require an ID or feature directory. Run `python3 ~/.codex/team/team.py clean NNN` from the primary checkout. Check for active work and show the exact path and retained branch. Only when the user explicitly authorized removal of that specific worktree run the same command with `--apply`. If the request only asked for a preview, stop there. Never force removal, delete a branch, remove ignored files, clean a database or erase reports. Show the resulting status.
