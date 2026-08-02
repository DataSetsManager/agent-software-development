from __future__ import annotations

import json
import os
from pathlib import Path

from .github_app import installation_token
from .credential_broker import windows_credential
from .supervisor import execute


def configured_tests() -> list[list[str]]:
    value = json.loads(os.environ.get("DSM_ALLOWED_TESTS_JSON", "[]"))
    if not isinstance(value, list) or any(
        not isinstance(command, list)
        or not command
        or any(not isinstance(item, str) or not item for item in command)
        for command in value
    ):
        raise RuntimeError("DSM_ALLOWED_TESTS_JSON must be an array of argument arrays")
    return value


def configured_repository() -> str:
    repository = os.environ["DSM_GITHUB_REPOSITORY"]
    allowlist = json.loads(os.environ.get("DSM_REPOSITORY_ALLOWLIST_JSON", "[]"))
    if (
        not isinstance(allowlist, list)
        or any(not isinstance(item, str) or not item for item in allowlist)
        or repository not in allowlist
    ):
        raise RuntimeError("DSM_GITHUB_REPOSITORY must be in DSM_REPOSITORY_ALLOWLIST_JSON")
    return repository


def run_once():
    return execute(
        configured_repository(),
        int(os.environ["DSM_ISSUE_NUMBER"]),
        Path(os.environ["DSM_REPOSITORY_PATH"]),
        Path(os.environ["DSM_WORKTREE_ROOT"]),
        Path(os.environ.get("DSM_STATE_DATABASE", "var/development-agent.sqlite3")),
        configured_tests(),
        installation_token,
        lambda: windows_credential(os.environ.get("DSM_OPENAI_CREDENTIAL_TARGET", "DataSetsManager/OpenAI")),
    )
