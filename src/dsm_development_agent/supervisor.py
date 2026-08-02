from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable
from pathlib import Path
from urllib.request import Request, urlopen

from .authorization import authorize
from .codex_runner import run
from .credential_broker import Lease
from .publish import publish_draft
from .state import State
from .worktree import changed_files, prepare


def github_json(path: str, token: str):
    request = Request(
        "https://api.github.com" + path,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "datasetsmanager-development-agent/0.1",
        },
    )
    with urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def github_pages(path: str, token: str, maximum_pages: int = 100) -> list[dict]:
    values: list[dict] = []
    separator = "&" if "?" in path else "?"
    for page in range(1, maximum_pages + 1):
        batch = github_json(f"{path}{separator}per_page=100&page={page}", token)
        if not isinstance(batch, list):
            raise RuntimeError("paginated GitHub response must be an array")
        values.extend(batch)
        if len(batch) < 100:
            return values
    raise RuntimeError("GitHub pagination exceeded the configured safety bound")


def run_allowed_tests(worktree: Path, commands: list[list[str]]) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for command in commands:
        if not command or any(not isinstance(item, str) or not item for item in command):
            raise RuntimeError("allowed test commands must be non-empty argument arrays")
        completed = subprocess.run(
            command,
            cwd=worktree,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=1800,
            shell=False,
            check=False,
            env={
                key: value
                for key, value in os.environ.items()
                if key.upper() not in {"GITHUB_TOKEN", "DSM_GITHUB_APP_TOKEN", "OPENAI_API_KEY"}
            },
        )
        result = {
            "command": command,
            "status": "passed" if completed.returncode == 0 else "failed",
            "returncode": completed.returncode,
        }
        results.append(result)
        if completed.returncode != 0:
            raise RuntimeError(f"allowlisted test failed: {command[0]}")
    return results


def execute(
    repository: str,
    number: int,
    repo_path: Path,
    worktree_root: Path,
    state_path: Path,
    allowed_tests: list[list[str]],
    token_provider: Callable[[], str],
    credential_provider: Callable[[], Lease],
) -> dict[str, object]:
    initial_token = token_provider()
    issue = github_json(f"/repos/{repository}/issues/{number}", initial_token)
    comments = github_pages(f"/repos/{repository}/issues/{number}/comments", initial_token)
    record = authorize(repository, issue, comments)
    state = State(state_path)
    try:
        if not state.claim(record):
            raise RuntimeError("authorization event was already consumed")
        target, branch = prepare(
            repo_path, worktree_root, number, issue["title"], repository, initial_token
        )
        initial_token = ""
        os.environ.pop("DSM_GITHUB_APP_TOKEN", None)
        os.environ.pop("GITHUB_TOKEN", None)
        os.environ.pop("OPENAI_API_KEY", None)

        codex_result = run(target, issue, allowed_tests, credential_provider)
        test_results = run_allowed_tests(target, allowed_tests)
        files = changed_files(target)
        if not files:
            raise RuntimeError("Codex produced no implementation changes")

        fresh_token = token_provider()
        current_issue = github_json(f"/repos/{repository}/issues/{number}", fresh_token)
        current_comments = github_pages(
            f"/repos/{repository}/issues/{number}/comments", fresh_token
        )
        pull = publish_draft(
            repository,
            record,
            current_issue,
            current_comments,
            target,
            branch,
            fresh_token,
        )
        fresh_token = ""
        result: dict[str, object] = {
            "authorization": record.as_dict(),
            "branch": branch,
            "changed_files": files,
            "tests": test_results,
            "draft_pr": pull["html_url"],
            "codex": {
                "thread_id": codex_result.get("thread_id"),
                "turn_id": codex_result.get("turn_id"),
                "status": codex_result.get("status"),
            },
            "status": "draft_pr_created",
        }
        state.finish(record.timeline_event_id, result)
        return result
    finally:
        os.environ.pop("DSM_GITHUB_APP_TOKEN", None)
        os.environ.pop("GITHUB_TOKEN", None)
        os.environ.pop("OPENAI_API_KEY", None)
        state.close()
