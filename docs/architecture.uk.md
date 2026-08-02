# Архітектура

[English](architecture.md) | **Українська**

```mermaid
sequenceDiagram
  participant GitHub
  participant Supervisor
  participant Codex
  Supervisor->>GitHub: читання Issue, labels, comments
  Supervisor->>Supervisor: binding timeline ID + scope SHA-256
  Supervisor->>Supervisor: створення isolated worktree
  Supervisor->>Codex: без GitHub token; workspace_write
  Codex-->>Supervisor: diff + тестові докази
  Supervisor->>GitHub: новий token і повторна перевірка
  Supervisor->>GitHub: push agent branch + draft PR
```

Модель ніколи не отримує GitHub App token. Детермінований supervisor володіє Git-операціями, авторизацією, перевіркою diff і межею draft-only PR. Codex використовує окрему service authentication; API master credential, якщо він застосовується, залишається у Windows Credential Manager/DPAPI за 60-секундною in-memory lease.
