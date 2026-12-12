# Optional software development team

Activate the team only when the user explicitly invokes `$team-plan`, `$team-dev`, or asks to use the development team. Ordinary coding tasks do not activate it.

- Planning: read `~/.codex/skills/team-plan/SKILL.md`.
- Implementation of an approved plan: read `~/.codex/skills/team-dev/SKILL.md`.
- Planner: `gpt-6.3-astra`, reasoning effort `high`.
- Developer: `gpt-6.2-sol`, reasoning effort `medium`.
- Runner: `gpt-6-luna`, reasoning effort `medium`.
- Independent Reviewer: Codex `gpt-6.3-astra`, effort `high`, invoked through `~/.codex/team/team.py` in a separate read-only session.

Keep team changes local and uncommitted unless the user explicitly authorizes commits. Never infer push, PR, merge, or deployment permission from team activation. Follow repository-specific instructions and required validation.
