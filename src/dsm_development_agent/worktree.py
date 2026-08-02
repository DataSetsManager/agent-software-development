from __future__ import annotations

import re
import subprocess
from pathlib import Path

def slug(value:str)->str:
    return re.sub(r"[^a-z0-9]+","-",value.lower()).strip("-")[:48] or "task"

def prepare(repo:Path,root:Path,number:int,title:str)->tuple[Path,str]:
    repo,root=repo.resolve(),root.resolve(); root.mkdir(parents=True,exist_ok=True)
    branch=f"agent/{number}-{slug(title)}"; target=(root/f"{number}-{slug(title)}").resolve()
    target.relative_to(root)
    if target.exists(): raise RuntimeError("worktree already exists")
    subprocess.run(["git","worktree","add","-b",branch,str(target),"origin/main"],cwd=repo,check=True)
    return target,branch

def changed_files(worktree:Path)->list[str]:
    result=subprocess.run(["git","status","--porcelain=v1"],cwd=worktree,check=True,capture_output=True,text=True)
    return [line[3:] for line in result.stdout.splitlines() if line]
