# Pilot and operations runbook

**English** | [Українська](runbook.uk.md)

Install under a dedicated non-admin Windows account and a separate least-privilege GitHub App. Configure the repository allowlist and `DSM_ALLOWED_TESTS_JSON` outside Issue text. Each command must be an argument array; shell command strings are invalid. Run one NeoUKR-authored pilot Issue end to end: authorization → worktree → Codex → supervisor tests → authorization revalidation → draft PR → manual review. Confirm that the resulting execution record validates against `schemas/execution-result.schema.json`. Do not enable polling until the pilot passes. On abnormal behavior, stop the service, revoke the App token, preserve authorization/state and worktree evidence, and do not publish the branch.
