# Pilot та операційний runbook

[English](runbook.md) | **Українська**

Встановіть сервіс під виділеним non-admin Windows account і окремим least-privilege GitHub App. Repository allowlist і `DSM_ALLOWED_TESTS_JSON` задаються поза текстом Issue. Кожна команда має бути масивом аргументів; shell-рядки команд є неприпустимими. Виконайте один pilot Issue від NeoUKR повністю: authorization → worktree → Codex → supervisor tests → повторна перевірка authorization → draft PR → manual review. Переконайтеся, що execution record проходить `schemas/execution-result.schema.json`. Не вмикайте polling до успішного pilot. За аномальної поведінки зупиніть сервіс, відкличте App token, збережіть authorization/state і worktree evidence та не публікуйте гілку.
