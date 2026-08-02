import tempfile
import unittest
from pathlib import Path

from dsm_development_agent.authorization import AuthorizationError,authorize,revalidate
from dsm_development_agent.state import State

def issue(body="Authorized scope",labels=True):
    return {"number":42,"title":"Implement safe change","body":body,"repository_url":"https://api.github.com/repos/DataSetsManager/server","labels":[{"name":"status:ready-for-development"}] if labels else []}
def comment(login="NeoUKR",body="/agent approve",event=900,edited=False):
    return {"id":event,"body":body,"user":{"login":login},"created_at":"2026-08-02T10:00:00Z","updated_at":"2026-08-02T10:01:00Z" if edited else "2026-08-02T10:00:00Z"}

class AuthorizationTest(unittest.TestCase):
    def test_valid_authorization_binds_event_and_scope(self):
        record=authorize("DataSetsManager/server",issue(),[comment()])
        self.assertEqual("900",record.timeline_event_id); revalidate(record,issue(),[comment()])
    def test_spoofed_approval_is_rejected(self):
        with self.assertRaises(AuthorizationError): authorize("DataSetsManager/server",issue(),[comment(login="attacker")])
    def test_edited_approval_is_rejected(self):
        with self.assertRaises(AuthorizationError): authorize("DataSetsManager/server",issue(),[comment(edited=True)])
    def test_label_is_required(self):
        with self.assertRaises(AuthorizationError): authorize("DataSetsManager/server",issue(labels=False),[comment()])
    def test_scope_change_invalidates_record(self):
        record=authorize("DataSetsManager/server",issue(),[comment()])
        with self.assertRaises(AuthorizationError): revalidate(record,issue(body="expanded scope"),[comment()])
    def test_event_replay_is_rejected_after_restart(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"state.sqlite3"; record=authorize("DataSetsManager/server",issue(),[comment()])
            first=State(path); self.assertTrue(first.claim(record)); first.close()
            second=State(path); self.assertFalse(second.claim(record)); second.close()

if __name__=="__main__": unittest.main()
