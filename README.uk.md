# Agent Software Development 0.1.0

[English](README.md) | **Українська**

Локальний Python 3.12 supervisor для офіційного Python SDK `openai-codex==0.144.4` та його зафіксованого runtime. Робота не починається без трьох одночасних і незмінених фактів авторизації: label `status:ready-for-development`, коментар `/agent approve` від GitHub-користувача `NeoUKR` і timeline event ID цього коментаря, записаний разом із hash точного обсягу Issue.

Supervisor створює `agent/<issue>-<slug>` в окремому worktree, прибирає GitHub credentials і запускає Codex із `Sandbox.workspace_write`. Codex може лише редагувати та запускати дозволені тести. Після виконання supervisor отримує новий короткоживучий GitHub App token, повторно перевіряє авторизацію й diff та може створити лише draft PR. Merge, release, адміністрування репозиторію, розширення обсягу й передавання GitHub token до Codex заборонені.

Дозволені команди перевірки задаються конфігурацією сервісу, а не текстом Issue. `DSM_ALLOWED_TESTS_JSON` є масивом масивів аргументів, наприклад `[["python","-m","unittest","discover","-s","tests","-v"]]`; shell-рядки відхиляються. GitHub credentials вилучаються із середовищ Codex і тестів, repository hooks вимикаються для Git-операцій supervisor, а remote має точно відповідати авторизованому HTTPS-репозиторію.

`DSM_GITHUB_REPOSITORY` також мусить бути у JSON-масиві `DSM_REPOSITORY_ALLOWLIST_JSON`. Пошук approval використовує пагінацію й завершується без виконання, якщо обмежений обхід не може встановити повний набір коментарів.

OpenAI master key читається з DPAPI-захищеного Windows Credential Manager target `DataSetsManager/OpenAI` (перевизначення — `DSM_OPENAI_CREDENTIAL_TARGET`). Broker повертає lease для одного читання, дійсний не довше 60 секунд. Supervisor передає його безпосередньо до `Codex.login_api_key`, ніколи не записує у змінну середовища, одноразово споживає lease та виконує logout SDK runtime після turn.

Сервіс навмисно неактивний, доки не налаштовані окремий GitHub App, виділений Windows account, Codex authentication, захищений worktree root і pilot Issue. Див. [архітектуру](docs/architecture.uk.md) і [runbook](docs/runbook.uk.md).
