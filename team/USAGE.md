# Codex development team

Start a new Codex session after installation so it discovers the global skills and custom agents.

- `$team-plan Describe the feature` explores, asks product questions, writes the plan, and runs independent plan review.
- `$team-dev .codex-team/001-feature-name` implements an approved plan, validates, reviews and corrects it.
- Invoke either skill with its feature directory to resume. The coordinator drives sequential subagents in the current session; this is not Claude's JavaScript Workflow runtime or an unattended daemon.

Planner uses `gpt-6.3-astra` with `high`; Developer uses `gpt-6.2-sol` with `medium`; Runner uses `gpt-6-luna` with `medium`. The Reviewer uses a fresh Codex CLI session with `gpt-6.3-astra` and `high`. Review JSON records the requested model, provider, effort and reported token usage. Older features retain their saved Claude reviewer and require Claude CLI authentication.

Definitions are in `~/.codex/agents/`. Limits and Reviewer configuration are in `~/.codex/team/config.json`: five plan reviews, six code reviews (initial implementation plus five corrections). Each new feature snapshots configuration; existing runs retain their own limits. There is no automatic budget reset or silent fallback to another model.

Artifacts live in `<repo>/.codex-team/NNN-slug/`, excluded locally through Git's info/exclude. They include spec, plan, tasks, reviews, gate logs, Developer log and final report. Claude's `.team/` is untouched.

Development requires a clean feature branch, an approved unchanged plan and a gate script. `main`, `master`, `develop` and `staging` are blocked by default; this list is local configuration, not a lookup of GitHub protections. Gate lookup: `<repo>/.codex-team/gates.sh`, then `~/.codex/team/gates/<repository-name>.sh`. The script runs from the repository root, receives BASE_SHA, and must exit nonzero on failure. Missing gates block development. Only team-sandbox has a supplied global script (compile, formatting check, full tests); the Developer must also follow all repo requirements such as mix precommit.

All application changes remain uncommitted. The helper fingerprints tracked diffs and nonignored untracked files. Checks and approval apply to that exact fingerprint; a changed HEAD or branch requires explicit reconciliation. New features use managed worktrees automatically. Legacy runs stay in their recorded checkout. Do not edit state or JSON reviews to manufacture success.

The Codex Reviewer runs in an ephemeral read-only sandbox with approvals set to never, user configuration ignored and apps, plugins, web search, delegation and hooks disabled. Shell reads are available. The Reviewer is instructed to inspect source and gate evidence without running tests. The Runner executes validations. Planner/Developer inherit the parent Codex session permissions.

The scripts enforce plan approval, budgets, validation evidence, previous-finding follow-up and stale-input checks. Role boundaries and the coordinator's sequencing are also instructions; this is not a fully autonomous scheduler. Stop on infrastructure/model/permission errors and fix the cause before retrying. Such failures do not consume a completed review round.

Useful readout: `python3 ~/.codex/team/team.py status <feature-directory>`.
Tests: `python3 -B -m unittest discover -s ~/.codex/team/tests`.
No commits, pushes, PRs, merges or deployments are implied by either skill.
