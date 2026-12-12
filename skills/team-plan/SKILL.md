---
name: team-plan
description: Plan a software feature with Astra high and independent GPT-6.3 Astra high review. Use when explicitly asked to use the development team for planning or when invoked as $team-plan.
---

# Development team: planning

This skill explicitly authorizes sequential agent delegation. Use the installed custom agents; do not substitute models. If only generic spawning is available, load the matching `~/.codex/agents/team-*.toml` instructions and spawn with fresh context, the configured model and effort. Stop if the requested model is unavailable.
The coordinator handles user questions and sequencing; Planner is `gpt-6.3-astra` / `high`, Runner is `gpt-6-luna` / `medium`. The helper invokes a separate read-only Codex GPT-6.3 Astra / high review by default. Respect the saved reviewer configuration on resume.
Helper: `python3 ~/.codex/team/team.py`. Quote paths properly. Files live under `.codex-team/`, independently of Claude's `.team/`.

Run helper commands from the primary checkout. Accept a numeric ID or absolute feature directory for resume. Use the returned `repo` as the source checkout for every agent, command, path and validation. Pass the absolute `feature_dir` separately for artifacts. Never edit the primary source checkout for an isolated feature. Inspect project setup requirements before testing. Do not copy secret files or share a database between simultaneous test runs.

1. Run `team.py init <slug> [--base REF]` from the repository, or `team.py status <feature-directory>` to resume an existing feature. For new features use a separate worktree created by init. Show the chosen base, feature branch and directory. Read the returned limits and next rounds.
2. Delegate discover to team-planner with the full request and feature directory. Present real product questions to the user and wait for required answers. Then delegate plan with their answers. Do not implement application code.
3. For each remaining plan round: delegate exactly `team.py review <feature-directory> plan` to team-runner. Wait for completion and inspect its JSON. ERROR stops the loop; diagnose before any retry. APPROVED ends planning. CHANGES_REQUESTED delegates revise to team-planner before the next round, unless the review budget is exhausted. The helper enforces the budget. Never edit its review JSON or state to manufacture approval or reset a budget.
4. Report requirements, task counts, approval status, open findings and artifact paths. Ask the user to inspect the plan and invoke `$team-dev <feature-directory>` when ready. Do not automatically start development.

Keep all work local. No commits, pushes, PRs, merges or deployments unless separately authorized. A team invocation does not authorize unrelated work. Resume uses saved artifacts; an infrastructure failure does not consume a completed review round.
