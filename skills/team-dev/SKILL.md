---
name: team-dev
description: Implement an approved team plan through GPT-6.2 Sol medium, Luna medium validation, and independent GPT-6.3 Astra high code review. Use when explicitly invoked as $team-dev or asked to run the development team on an approved plan.
---

# Development team: implementation

This skill explicitly authorizes sequential agent delegation. Developer is `gpt-6.2-sol` / `medium`; Runner is `gpt-6-luna` / `medium`; Reviewer is a separate read-only Codex `gpt-6.3-astra` / `high` session by default. Respect the saved reviewer configuration on resume. Use the installed custom agents. If only generic spawning is available, load the matching `~/.codex/agents/team-*.toml` instructions and spawn with fresh context and explicit model/effort. Do not silently replace models.
Helper: `python3 ~/.codex/team/team.py`. Quote paths properly. Select the requested `.codex-team/NNN-*` feature; if ambiguous, ask which one.

Run helper commands from the primary checkout. Accept a numeric ID or absolute feature directory for resume. Use the returned `repo` as the source checkout for every agent, command, path and validation. Pass the absolute `feature_dir` separately for artifacts. Never edit the primary source checkout for an isolated feature. Inspect project setup requirements before testing. Do not copy secret files or share a database between simultaneous test runs.

1. Run `team.py start <feature-directory>`. It requires a current approved plan, a configured gate script, a feature branch and an initially clean working tree. On resume it checks branch/base and current approval. Stop on errors; do not silently stash, reset, switch branches or change limits. If finished, report the existing result. Do not rerun a completed loop.
2. If gates are missing, inspect repo instructions and prepare `.codex-team/gates.sh` in the primary checkout with its required test/lint commands, executed sequentially with nonzero exit on failure. Do not invent a passing placeholder. Then retry start. A global Phoenix gate is installed for team-sandbox; other repos need their own script.
3. Delegate to team-developer with the feature directory and current iteration/max. Wait. If blocked, stop and report the blocker instead of burning remaining iterations. For bug fixes require a failing regression test before changing production code and a passing rerun afterward. Record both results in dev-log.md. The Developer runs mandatory repository checks and leaves edits uncommitted.
4. Delegate `team.py gates <feature-directory>` to team-runner, then `team.py review <feature-directory> code` to team-runner. Each command is executed once; poll running processes. A recorded failing gate can be reviewed for actionable fixes. ERROR stops execution for diagnosis. Never treat a missing, failed, or stale gate as a pass.
5. APPROVED ends the loop. CHANGES_REQUESTED goes back to the Developer with the new corrections, unless the returned review limit is exhausted. On resume, use status/next rounds, not an invented counter. Never reset the budget without explicit user instruction.
6. Run `team.py final <feature-directory>` and read final-report.md. Report approval/incomplete, iterations, changes, tests and open findings, and link the final/review/dev reports. Add concise user-facing explanation based on code and evidence. The helper's final status is authoritative.

No concurrent edits or tests. No automatic commits, push, PR, merge or deployment. Preserve unrelated work. Do not modify spec/plan or reviewer artifacts to force approval. If requirements change, return to planning; do not bypass the plan fingerprint check.
