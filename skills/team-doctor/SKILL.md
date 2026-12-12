---
name: team-doctor
description: Inspect repository readiness, Codex login, tools, Git base, local files and validation on explicit $team-doctor.
---

Run `python3 ~/.codex/team/team.py doctor [--base REF]` from the target project. Present failures first, then warnings and concrete remedies. Check the repository's own instructions and manifests for additional requirements. Report whether tests share a database. This is a read-only diagnosis. Do not install software, copy secrets, modify settings or run suites. Readiness is not proof that tests pass.
