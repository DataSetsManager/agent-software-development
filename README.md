# Agent Software Development 0.1.0

**English** | [Українська](README.uk.md)

A local Python 3.12 supervisor for the official `openai-codex==0.144.4` Python SDK and its pinned runtime. It performs no work unless all three authorization facts are present and unchanged: label `status:ready-for-development`, `/agent approve` by GitHub user `NeoUKR`, and that approval comment's timeline event ID recorded with the exact Issue scope hash.

The supervisor creates `agent/<issue>-<slug>` in an isolated worktree, removes GitHub credentials, and runs Codex with `Sandbox.workspace_write`. Codex may edit and run approved tests only. A new short-lived GitHub App token is acquired by the supervisor after the run, authorization is revalidated, the diff is checked, and only a draft PR may be created. Merge, release, repository administration, scope expansion, and passing the GitHub token to Codex are prohibited.

This service is intentionally inactive until its separate GitHub App, dedicated Windows account, Codex authentication, protected worktree root, and pilot Issue are configured. See [architecture](docs/architecture.md) and [runbook](docs/runbook.md).
