---
name: team-sync
description: Synchronize a managed feature safely with its recorded base using a fast-forward.
---

Use only for explicit $team-sync with an ID. From the primary checkout inspect `python3 ~/.codex/team/team.py status NNN`. Stop if a team run is active. If the recorded base is a remote tracking ref, fetch its remote unless the user requested local-only operation. Stop on fetch failure. Run `python3 ~/.codex/team/team.py sync NNN`. Show the two commits. For an explicit synchronization request with a pending fast-forward, run the same command with `--apply`. For a preview stop before applying. Never stash, reset, rebase, create merge commits or push. Report divergence or dirty files without modifying them. After a base change explain that a fresh plan review and validation are required. Do not start development automatically.
