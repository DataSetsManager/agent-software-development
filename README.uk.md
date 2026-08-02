# Agent Software Development 0.1.0

[English](README.md) | **Українська**

Локальний Python 3.12 supervisor для офіційного Python SDK `openai-codex==0.144.4` та його зафіксованого runtime. Робота не починається без трьох одночасних і незмінених фактів авторизації: label `status:ready-for-development`, коментар `/agent approve` від GitHub-користувача `NeoUKR` і timeline event ID цього коментаря, записаний разом із hash точного обсягу Issue.

Supervisor створює `agent/<issue>-<slug>` в окремому worktree, прибирає GitHub credentials і запускає Codex із `Sandbox.workspace_write`. Codex може лише редагувати та запускати дозволені тести. Після виконання supervisor отримує новий короткоживучий GitHub App token, повторно перевіряє авторизацію й diff та може створити лише draft PR. Merge, release, адміністрування репозиторію, розширення обсягу й передавання GitHub token до Codex заборонені.

Сервіс навмисно неактивний, доки не налаштовані окремий GitHub App, виділений Windows account, Codex authentication, захищений worktree root і pilot Issue. Див. [архітектуру](docs/architecture.uk.md) і [runbook](docs/runbook.uk.md).
