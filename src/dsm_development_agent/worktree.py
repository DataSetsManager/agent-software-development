from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:48] or "task"


def git_environment(token: str) -> dict[str, str]:
    environment = {
        key: value
        for key, value in os.environ.items()
        if key.upper() not in {"GITHUB_TOKEN", "DSM_GITHUB_APP_TOKEN"}
    }
    environment.update(
        {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "http.extraHeader",
            "GIT_CONFIG_VALUE_0": f"Authorization: Bearer {token}",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    return environment


def verify_remote(repo: Path, repository: str) -> None:
    remote = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip().rstrip("/")
    expected = {
        f"https://github.com/{repository}",
        f"https://github.com/{repository}.git",
    }
    if remote not in expected:
        raise RuntimeError("origin does not match the authorized HTTPS repository")


def prepare(
    repo: Path,
    root: Path,
    number: int,
    title: str,
    repository: str,
    token: str,
) -> tuple[Path, str]:
    repo, root = repo.resolve(), root.resolve()
    verify_remote(repo, repository)
    root.mkdir(parents=True, exist_ok=True)
    branch = f"agent/{number}-{slug(title)}"
    target = (root / f"{number}-{slug(title)}").resolve()
    target.relative_to(root)
    if target.exists():
        raise RuntimeError("worktree already exists")
    with tempfile.TemporaryDirectory(prefix="dsm-empty-hooks-") as hooks:
        subprocess.run(
            ["git", "-c", f"core.hooksPath={hooks}", "fetch", "origin", "main"],
            cwd=repo,
            check=True,
            env=git_environment(token),
        )
        subprocess.run(
            [
                "git",
                "-c",
                f"core.hooksPath={hooks}",
                "worktree",
                "add",
                "-b",
                branch,
                str(target),
                "origin/main",
            ],
            cwd=repo,
            check=True,
        )
    return target, branch


def changed_files(worktree: Path) -> list[str]:
    result = subprocess.run(
        ["git", "status", "--porcelain=v1"],
        cwd=worktree,
        check=True,
        capture_output=True,
        text=True,
    )
    return [line[3:] for line in result.stdout.splitlines() if line]
