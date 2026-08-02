# Architecture

**English** | [Українська](architecture.uk.md)

```mermaid
sequenceDiagram
  participant GitHub
  participant Supervisor
  participant Codex
  Supervisor->>GitHub: read Issue, labels, comments
  Supervisor->>Supervisor: bind timeline ID + scope SHA-256
  Supervisor->>Supervisor: create isolated worktree
  Supervisor->>Codex: no GitHub token; workspace_write
  Codex-->>Supervisor: diff + test evidence
  Supervisor->>GitHub: acquire fresh token and revalidate
  Supervisor->>GitHub: push agent branch + draft PR
```

The model never receives the GitHub App token. The deterministic supervisor owns Git operations, authorization, diff validation, and the draft-only PR boundary. Codex reuses its dedicated service authentication; an API master credential, when used, stays in Windows Credential Manager/DPAPI behind a 60-second in-memory lease.
