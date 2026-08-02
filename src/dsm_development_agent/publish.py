from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from .authorization import Authorization, revalidate
from .worktree import changed_files, git_environment, verify_remote


def publish_draft(
    repository: str,
    record: Authorization,
    issue: dict,
    comments: list[dict],
    worktree: Path,
    branch: str,
    token: str,
) -> dict:
    revalidate(record, issue, comments)
    verify_remote(worktree, repository)
    if not branch.startswith(f"agent/{issue['number']}-"):
        raise RuntimeError("unexpected branch")
    files = changed_files(worktree)
    if not files:
        raise RuntimeError("no implementation changes")

    with tempfile.TemporaryDirectory(prefix="dsm-empty-hooks-") as hooks:
        git = ["git", "-c", f"core.hooksPath={hooks}"]
        subprocess.run(git + ["diff", "--check"], cwd=worktree, check=True)
        subprocess.run(git + ["add", "-A"], cwd=worktree, check=True)
        subprocess.run(
            git
            + [
                "-c",
                "user.name=DataSetsManager Development Agent",
                "-c",
                "user.email=agent@datasetsmanager.invalid",
                "commit",
                "-m",
                f"Implement #{issue['number']}: {issue['title'][:60]}",
            ],
            cwd=worktree,
            check=True,
        )
        subprocess.run(
            git + ["push", "-u", "origin", branch],
            cwd=worktree,
            check=True,
            env=git_environment(token),
        )

    payload = json.dumps(
        {
            "title": f"[Agent draft] #{issue['number']} {issue['title']}",
            "head": branch,
            "base": "main",
            "body": (
                f"Українська: реалізація авторизованого Issue #{issue['number']}; "
                "merge/release виконує лише NeoUKR.\n\n"
                f"English: implementation of authorized Issue #{issue['number']}; "
                "merge/release is reserved for NeoUKR."
            ),
            "draft": True,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = Request(
        f"https://api.github.com/repos/{repository}/pulls",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json; charset=utf-8",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "datasetsmanager-development-agent/0.1",
        },
    )
    with urlopen(request, timeout=30) as response:
        pull = json.loads(response.read())
    if not pull.get("draft") or pull.get("base", {}).get("ref") != "main":
        raise RuntimeError("GitHub did not create the required draft PR against main")
    return pull
