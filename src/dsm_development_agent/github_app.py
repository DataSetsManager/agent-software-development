import json
import os
import time
from pathlib import Path
from urllib.request import Request,urlopen

import jwt

def installation_token()->str:
    private_key=Path(os.environ["DSM_GITHUB_PRIVATE_KEY_FILE"]).read_text(encoding="utf-8")
    now=int(time.time()); assertion=jwt.encode({"iat":now-30,"exp":now+540,"iss":os.environ["DSM_GITHUB_APP_ID"]},private_key,algorithm="RS256")
    request=Request(f"https://api.github.com/app/installations/{os.environ['DSM_GITHUB_INSTALLATION_ID']}/access_tokens",data=b"{}",method="POST",headers={"Authorization":f"Bearer {assertion}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"datasetsmanager-development-agent/0.1"})
    with urlopen(request,timeout=30) as response: return json.loads(response.read())["token"]
