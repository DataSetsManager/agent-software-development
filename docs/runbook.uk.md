# Pilot та операційний runbook

[English](runbook.md) | **Українська**

Встановіть сервіс під виділеним non-admin Windows account і окремим least-privilege GitHub App. Repository allowlist і дозволені test commands задаються поза текстом Issue. Виконайте один pilot Issue від NeoUKR повністю: authorization → worktree → Codex → supervisor tests → draft PR → manual review. Не вмикайте polling до успішного pilot. За аномальної поведінки зупиніть сервіс, відкличте App token, збережіть authorization/state і worktree evidence та не публікуйте гілку.
