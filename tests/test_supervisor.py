import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from dsm_development_agent import publish, supervisor
from dsm_development_agent.authorization import authorize
from dsm_development_agent.worker import configured_repository, configured_tests
from dsm_development_agent.worktree import verify_remote


def issue():
    return {
        "number": 42,
        "title": "Implement safe change",
        "body": "Authorized scope",
        "repository_url": "https://api.github.com/repos/DataSetsManager/server",
        "labels": [{"name": "status:ready-for-development"}],
    }


def comments():
    return [
        {
            "id": 900,
            "body": "/agent approve",
            "user": {"login": "NeoUKR"},
            "created_at": "2026-08-02T10:00:00Z",
            "updated_at": "2026-08-02T10:00:00Z",
        }
    ]


class SupervisorTest(unittest.TestCase):
    def test_configured_tests_are_argument_arrays(self):
        with mock.patch.dict(
            os.environ,
            {"DSM_ALLOWED_TESTS_JSON": '[["python","-m","unittest"]]'},
            clear=True,
        ):
            self.assertEqual([["python", "-m", "unittest"]], configured_tests())
        with mock.patch.dict(
            os.environ,
            {"DSM_ALLOWED_TESTS_JSON": '["python -m unittest"]'},
            clear=True,
        ):
            with self.assertRaisesRegex(RuntimeError, "argument arrays"):
                configured_tests()

    def test_repository_must_be_explicitly_allowlisted(self):
        with mock.patch.dict(
            os.environ,
            {
                "DSM_GITHUB_REPOSITORY": "DataSetsManager/server",
                "DSM_REPOSITORY_ALLOWLIST_JSON": '["DataSetsManager/server"]',
            },
            clear=True,
        ):
            self.assertEqual("DataSetsManager/server", configured_repository())
        with mock.patch.dict(
            os.environ,
            {
                "DSM_GITHUB_REPOSITORY": "attacker/repository",
                "DSM_REPOSITORY_ALLOWLIST_JSON": '["DataSetsManager/server"]',
            },
            clear=True,
        ):
            with self.assertRaisesRegex(RuntimeError, "must be in"):
                configured_repository()

    def test_allowed_tests_strip_github_tokens(self):
        completed = SimpleNamespace(returncode=0)
        with mock.patch.dict(
            os.environ,
            {"GITHUB_TOKEN": "secret", "DSM_GITHUB_APP_TOKEN": "secret"},
            clear=True,
        ), mock.patch.object(supervisor.subprocess, "run", return_value=completed) as run:
            result = supervisor.run_allowed_tests(Path("."), [["python", "-V"]])
        self.assertEqual("passed", result[0]["status"])
        self.assertNotIn("GITHUB_TOKEN", run.call_args.kwargs["env"])
        self.assertNotIn("DSM_GITHUB_APP_TOKEN", run.call_args.kwargs["env"])
        self.assertNotIn("OPENAI_API_KEY", run.call_args.kwargs["env"])
        self.assertFalse(run.call_args.kwargs["shell"])

    def test_github_comment_pagination_reaches_later_approval(self):
        first_page = [{"id": value} for value in range(100)]
        second_page = [{"id": 900, "body": "/agent approve"}]
        with mock.patch.object(
            supervisor, "github_json", side_effect=[first_page, second_page]
        ) as github_json:
            values = supervisor.github_pages("/repos/DataSetsManager/server/issues/42/comments", "token")
        self.assertEqual(101, len(values))
        self.assertEqual(2, github_json.call_count)
        self.assertIn("page=2", github_json.call_args_list[1].args[0])

    def test_execute_reacquires_token_and_publishes_only_after_tests(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            worktree = root / "worktree"
            worktree.mkdir()
            provider = mock.Mock(side_effect=["initial-token", "fresh-token"])

            def codex_without_token(*args, **kwargs):
                self.assertNotIn("GITHUB_TOKEN", os.environ)
                self.assertNotIn("DSM_GITHUB_APP_TOKEN", os.environ)
                return {"thread_id": "thread-1", "turn_id": "turn-1", "status": "completed"}

            with mock.patch.dict(
                os.environ,
                {"GITHUB_TOKEN": "stale", "DSM_GITHUB_APP_TOKEN": "stale"},
                clear=False,
            ), mock.patch.object(
                supervisor,
                "github_json",
                side_effect=[issue(), issue()],
            ) as github_json, mock.patch.object(
                supervisor,
                "github_pages",
                side_effect=[comments(), comments()],
            ) as github_pages, mock.patch.object(
                supervisor,
                "prepare",
                return_value=(worktree, "agent/42-implement-safe-change"),
            ), mock.patch.object(
                supervisor, "run", side_effect=codex_without_token
            ), mock.patch.object(
                supervisor,
                "run_allowed_tests",
                return_value=[
                    {"command": ["python", "-m", "unittest"], "status": "passed", "returncode": 0}
                ],
            ), mock.patch.object(
                supervisor, "changed_files", return_value=["src/example.py"]
            ), mock.patch.object(
                supervisor,
                "publish_draft",
                return_value={"html_url": "https://github.com/DataSetsManager/server/pull/42"},
            ) as publish_draft:
                result = supervisor.execute(
                    "DataSetsManager/server",
                    42,
                    root / "repo",
                    root / "worktrees",
                    root / "state.sqlite3",
                    [["python", "-m", "unittest"]],
                    provider,
                    mock.Mock(),
                )

            self.assertEqual(2, provider.call_count)
            self.assertEqual("initial-token", github_json.call_args_list[0].args[1])
            self.assertEqual("fresh-token", github_json.call_args_list[1].args[1])
            self.assertEqual("initial-token", github_pages.call_args_list[0].args[1])
            self.assertEqual("fresh-token", github_pages.call_args_list[1].args[1])
            self.assertEqual("fresh-token", publish_draft.call_args.args[-1])
            self.assertEqual("draft_pr_created", result["status"])

    def test_publish_uses_token_only_for_push_and_draft_api(self):
        current_issue = issue()
        record = authorize("DataSetsManager/server", current_issue, comments())
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {
                "html_url": "https://github.com/DataSetsManager/server/pull/42",
                "draft": True,
                "base": {"ref": "main"},
            }
        ).encode()
        with mock.patch.object(publish, "verify_remote"), mock.patch.object(
            publish, "changed_files", return_value=["src/example.py"]
        ), mock.patch.object(publish.subprocess, "run") as run, mock.patch.object(
            publish, "urlopen", return_value=response
        ) as urlopen:
            pull = publish.publish_draft(
                "DataSetsManager/server",
                record,
                current_issue,
                comments(),
                Path("."),
                "agent/42-implement-safe-change",
                "fresh-token",
            )
        self.assertTrue(pull["draft"])
        self.assertEqual(4, run.call_count)
        for call in run.call_args_list[:3]:
            self.assertNotIn("env", call.kwargs)
        self.assertEqual(
            "Authorization: Bearer fresh-token",
            run.call_args_list[3].kwargs["env"]["GIT_CONFIG_VALUE_0"],
        )
        request = urlopen.call_args.args[0]
        self.assertIn("Українська", request.data.decode("utf-8"))

    def test_ssh_remote_is_rejected(self):
        completed = SimpleNamespace(stdout="git@github.com:DataSetsManager/server.git\n")
        with mock.patch("dsm_development_agent.worktree.subprocess.run", return_value=completed):
            with self.assertRaisesRegex(RuntimeError, "authorized HTTPS repository"):
                verify_remote(Path("."), "DataSetsManager/server")


if __name__ == "__main__":
    unittest.main()
