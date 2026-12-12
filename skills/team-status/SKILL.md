---
name: team-status
description: Show local Codex team progress for all features or one ID on explicit $team-status.
---

Run `python3 ~/.codex/team/team.py status [NNN]` from the project or a managed worktree. Omit the argument for all features. This command is local and read-only. Display phase, branch, checkout, plan and code rounds used (next round minus one), pending tasks and dirty state. For stale, missing, incomplete or error records explain the blocker. A historical verdict does not override the current phase. Do not start agents or refresh remote refs.
