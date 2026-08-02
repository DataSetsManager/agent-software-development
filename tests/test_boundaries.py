import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dsm_development_agent.codex_runner import run
from dsm_development_agent.credential_broker import Lease
from dsm_development_agent.worktree import slug

class BoundariesTest(unittest.TestCase):
    def test_github_token_blocks_codex_start(self):
        with mock.patch.dict(os.environ,{"DSM_GITHUB_APP_TOKEN":"secret"},clear=True):
            with self.assertRaisesRegex(RuntimeError,"must be removed"): run(Path("."),{"number":1,"title":"x"},[])
    def test_branch_slug_is_bounded(self): self.assertEqual("hello-world",slug("Hello, World!")); self.assertLessEqual(len(slug("x"*100)),48)
    def test_credential_lease_expires_and_revokes(self):
        lease=Lease("secret",10**9); self.assertEqual("secret",lease.read()); lease.revoke()
        with self.assertRaises(RuntimeError): lease.read()

if __name__=="__main__": unittest.main()
