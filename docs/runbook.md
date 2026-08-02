# Pilot and operations runbook

**English** | [Українська](runbook.uk.md)

Install under a dedicated non-admin Windows account and a separate least-privilege GitHub App. Configure repository allowlists and allowed test commands outside Issue text. Run one NeoUKR-authored pilot Issue end to end: authorization → worktree → Codex → supervisor tests → draft PR → manual review. Do not enable polling until the pilot passes. On abnormal behavior, stop the service, revoke the App token, preserve authorization/state and worktree evidence, and do not publish the branch.
