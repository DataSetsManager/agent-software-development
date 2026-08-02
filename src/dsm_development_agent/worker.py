import os
from pathlib import Path

from .github_app import installation_token
from .supervisor import execute

def run_once():
    os.environ["DSM_GITHUB_APP_TOKEN"]=installation_token()
    return execute(os.environ["DSM_GITHUB_REPOSITORY"],int(os.environ["DSM_ISSUE_NUMBER"]),Path(os.environ["DSM_REPOSITORY_PATH"]),Path(os.environ["DSM_WORKTREE_ROOT"]),Path(os.environ.get("DSM_STATE_DATABASE","var/development-agent.sqlite3")),os.environ.get("DSM_ALLOWED_TESTS","").split(";;"))
