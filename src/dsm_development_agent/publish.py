from __future__ import annotations

import json
import subprocess
from pathlib import Path
from urllib.request import Request,urlopen

from .authorization import Authorization,revalidate
from .worktree import changed_files

def publish_draft(repository:str,record:Authorization,issue:dict,comments:list[dict],worktree:Path,branch:str,token:str)->dict:
    revalidate(record,issue,comments)
    if not branch.startswith(f"agent/{issue['number']}-"): raise RuntimeError("unexpected branch")
    files=changed_files(worktree)
    if not files: raise RuntimeError("no implementation changes")
    subprocess.run(["git","diff","--check"],cwd=worktree,check=True)
    subprocess.run(["git","add","-A"],cwd=worktree,check=True)
    subprocess.run(["git","-c","user.name=DataSetsManager Development Agent","-c","user.email=agent@datasetsmanager.invalid","commit","-m",f"Implement #{issue['number']}: {issue['title'][:60]}"],cwd=worktree,check=True)
    environment={"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"http.extraHeader","GIT_CONFIG_VALUE_0":f"Authorization: Bearer {token}"}
    import os
    subprocess.run(["git","push","-u","origin",branch],cwd=worktree,check=True,env={**os.environ,**environment})
    payload=json.dumps({"title":f"[Agent draft] #{issue['number']} {issue['title']}","head":branch,"base":"main","body":f"Українська: реалізація авторизованого Issue #{issue['number']}; merge/release виконує лише NeoUKR.\n\nEnglish: implementation of authorized Issue #{issue['number']}; merge/release is reserved for NeoUKR.","draft":True}).encode()
    request=Request(f"https://api.github.com/repos/{repository}/pulls",data=payload,method="POST",headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"datasetsmanager-development-agent/0.1"})
    with urlopen(request,timeout=30) as response: return json.loads(response.read())
