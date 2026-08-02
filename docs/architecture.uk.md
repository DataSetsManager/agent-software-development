# Архітектура Agent Software Development

[English](architecture.md) | **Українська**

## Контекст системи

```mermaid
flowchart LR
  Owner["NeoUKR / Change Authority"] -->|"label і /agent approve"| GitHub["Авторизований GitHub Issue"]
  GitHub --> Supervisor["Development supervisor"]
  Supervisor --> Codex["Pinned openai-codex runtime"]
  Codex --> Worktree["Ізольований issue worktree"]
  Supervisor --> PR["Draft pull request"]
  PR --> Owner
```

## Компоненти

```mermaid
flowchart TB
  Worker["Polling worker"] --> Authorization["Authorization verifier"]
  Authorization --> State["Replay і scope state"]
  Authorization --> Worktree["Worktree manager"]
  Worktree --> Broker["Short-lived credential broker"]
  Broker --> Runner["Codex workspace_write runner"]
  Runner --> Boundary["Validator diff і test boundaries"]
  Boundary --> Publisher["Supervisor Git push і draft PR publisher"]
  Schemas["Schemas authorization та execution result"] --> Authorization
  Schemas --> Boundary
```

## Потік авторизованого виконання

```mermaid
sequenceDiagram
  participant GitHub
  participant Supervisor
  participant State as SQLite
  participant Codex
  Supervisor->>GitHub: Читає Issue, label, approval comment і timeline ID
  Supervisor->>Supervisor: Фіксує scope SHA-256
  Supervisor->>State: Відхиляє replay або змінену авторизацію
  Supervisor->>Supervisor: Створює ізольований worktree
  Supervisor->>Codex: Scope без GitHub token; workspace_write
  Codex-->>Supervisor: Diff і test evidence
  Supervisor->>GitHub: Повторно отримує token і перевіряє timeline
  Supervisor->>GitHub: Push agent branch і створення draft PR
  Supervisor->>State: Зберігає execution result
```

## Схема розгортання

```mermaid
flowchart TB
  Repo["Release agent-software-development"] --> Account["Окремий Windows service account"]
  Account --> Service["Windows Service DevelopmentAgent"]
  Service --> Runtime["Bundled pinned Codex runtime"]
  Service --> State["Приватний SQLite authorization state"]
  Service --> Credential["Broker Windows Credential Manager / DPAPI"]
  Service --> App["Окремий minimal GitHub App"]
  Service --> Workspace["Restricted worktree root"]
```

## Взаємодія репозиторіїв

```mermaid
flowchart LR
  Central["Authorization policy DataSetsManager"] --> Agent
  Project["Авторизований item ITSM Project"] --> Agent["agent-software-development"]
  Agent -->|"лише draft PR"| Client
  Agent -->|"лише draft PR"| Server
  Agent -->|"execution result"| Central
  Desk["agent-service-desk"] -.->|"не може авторизувати"| Agent
  Community["PR defaults .github"] --> Client
  Community --> Server
```

Модель ніколи не отримує GitHub App token. Детермінований supervisor володіє
Git-операціями, authorization, diff validation і draft-only PR boundary. Merge,
release, repository administration і scope expansion заборонені. Codex
використовує окрему service authentication; master credential, якщо потрібен,
залишається за short in-memory lease з Windows Credential Manager/DPAPI.
