# Agent Software Development architecture

**English** | [Українська](architecture.uk.md)

## System context

```mermaid
flowchart LR
  Owner["NeoUKR / Change Authority"] -->|"label and /agent approve"| GitHub["Authorized GitHub Issue"]
  GitHub --> Supervisor["Development supervisor"]
  Supervisor --> Codex["Pinned openai-codex runtime"]
  Codex --> Worktree["Isolated issue worktree"]
  Supervisor --> PR["Draft pull request"]
  PR --> Owner
```

## Components

```mermaid
flowchart TB
  Worker["Polling worker"] --> Authorization["Authorization verifier"]
  Authorization --> State["Replay and scope state"]
  Authorization --> Worktree["Worktree manager"]
  Worktree --> Broker["Short-lived credential broker"]
  Broker --> Runner["Codex workspace_write runner"]
  Runner --> Boundary["Diff and test boundary validator"]
  Boundary --> Publisher["Supervisor Git push and draft PR publisher"]
  Schemas["Authorization and execution-result schemas"] --> Authorization
  Schemas --> Boundary
```

## Authorized execution data flow

```mermaid
sequenceDiagram
  participant GitHub
  participant Supervisor
  participant State as SQLite
  participant Codex
  Supervisor->>GitHub: Read Issue, label, approval comment and timeline ID
  Supervisor->>Supervisor: Bind scope SHA-256
  Supervisor->>State: Reject replay or changed authorization
  Supervisor->>Supervisor: Create isolated worktree
  Supervisor->>Codex: Scope without GitHub token; workspace_write
  Codex-->>Supervisor: Diff and test evidence
  Supervisor->>GitHub: Re-acquire token and revalidate timeline
  Supervisor->>GitHub: Push agent branch and create draft PR
  Supervisor->>State: Persist execution result
```

## Deployment view

```mermaid
flowchart TB
  Repo["agent-software-development release"] --> Account["Dedicated Windows service account"]
  Account --> Service["DevelopmentAgent Windows Service"]
  Service --> Runtime["Bundled pinned Codex runtime"]
  Service --> State["Private SQLite authorization state"]
  Service --> Credential["Windows Credential Manager / DPAPI broker"]
  Service --> App["Dedicated minimal GitHub App"]
  Service --> Workspace["Restricted worktree root"]
```

## Repository interactions

```mermaid
flowchart LR
  Central["DataSetsManager authorization policy"] --> Agent
  Project["ITSM Project authorized item"] --> Agent["agent-software-development"]
  Agent -->|"draft PR only"| Client
  Agent -->|"draft PR only"| Server
  Agent -->|"execution result"| Central
  Desk["agent-service-desk"] -.->|"cannot authorize"| Agent
  Community[".github PR defaults"] --> Client
  Community --> Server
```

The model never receives a GitHub App token. The deterministic supervisor owns
Git operations, authorization, diff validation, and the draft-only PR boundary.
Merge, release, repository administration, and scope expansion are forbidden.
Codex uses dedicated service authentication; a master credential, when used,
stays behind a short in-memory lease from Windows Credential Manager/DPAPI.
