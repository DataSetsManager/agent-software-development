from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from urllib.request import Request,urlopen

from .authorization import authorize,revalidate
from .codex_runner import run
from .state import State
from .worktree import changed_files,prepare

def github_json(path:str):
    request=Request("https://api.github.com"+path,headers={"Authorization":f"Bearer {os.environ['DSM_GITHUB_APP_TOKEN']}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"datasetsmanager-development-agent/0.1"})
    with urlopen(request,timeout=30) as response: return json.loads(response.read())

def execute(repository:str,number:int,repo_path:Path,worktree_root:Path,state_path:Path,allowed_tests:list[str]):
    issue=github_json(f"/repos/{repository}/issues/{number}"); comments=github_json(f"/repos/{repository}/issues/{number}/comments?per_page=100")
    record=authorize(repository,issue,comments); state=State(state_path)
    if not state.claim(record): raise RuntimeError("authorization event was already consumed")
    target,branch=prepare(repo_path,worktree_root,number,issue["title"])
    os.environ.pop("DSM_GITHUB_APP_TOKEN",None); os.environ.pop("GITHUB_TOKEN",None)
    result=run(target,issue,allowed_tests)
    # A fresh short-lived token must be installed by the outer service before this point.
    if not os.getenv("DSM_GITHUB_APP_TOKEN"): result["publication"]="pending-supervisor-token"
    result.update({"branch":branch,"changed_files":changed_files(target),"authorization":record.as_dict()})
    state.finish(record.timeline_event_id,result)
    return result
