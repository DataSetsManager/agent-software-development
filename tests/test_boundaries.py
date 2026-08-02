import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from dsm_development_agent.codex_runner import run
from dsm_development_agent.credential_broker import Lease
from dsm_development_agent.worktree import slug

class BoundariesTest(unittest.TestCase):
    def test_github_token_blocks_codex_start(self):
        with mock.patch.dict(os.environ,{"DSM_GITHUB_APP_TOKEN":"secret"},clear=True):
            with self.assertRaisesRegex(RuntimeError,"must be removed"): run(Path("."),{"number":1,"title":"x"},[],mock.Mock())
    def test_branch_slug_is_bounded(self): self.assertEqual("hello-world",slug("Hello, World!")); self.assertLessEqual(len(slug("x"*100)),48)
    def test_credential_lease_expires_and_revokes(self):
        lease=Lease("secret",10**9); self.assertEqual("secret",lease.read())
        with self.assertRaises(RuntimeError): lease.read()

    def test_codex_uses_one_read_lease_without_secret_environment(self):
        class FakeThread:
            id = "thread-1"
            def run(self, prompt, **kwargs):
                return SimpleNamespace(
                    id="turn-1",
                    status="completed",
                    final_response="done",
                    usage={"input_tokens": 1},
                )

        class FakeCodex:
            login = None
            config_environment = None
            logged_out = False
            def __init__(self, config):
                FakeCodex.config_environment = config.env
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def login_api_key(self, key): FakeCodex.login = key
            def logout(self): FakeCodex.logged_out = True
            def thread_start(self, **kwargs): return FakeThread()

        with mock.patch.dict(os.environ, {"SAFE_VALUE": "ok"}, clear=True), mock.patch(
            "openai_codex.Codex", FakeCodex
        ):
            result = run(
                Path("."),
                {"number": 1, "title": "safe", "body": "scope"},
                [["python", "-m", "unittest"]],
                lambda: Lease("openai-secret", 10**9),
            )
        self.assertEqual("turn-1", result["turn_id"])
        self.assertEqual("openai-secret", FakeCodex.login)
        self.assertEqual("ok", FakeCodex.config_environment["SAFE_VALUE"])
        self.assertNotIn("OPENAI_API_KEY", FakeCodex.config_environment)
        self.assertTrue(FakeCodex.logged_out)

if __name__=="__main__": unittest.main()
