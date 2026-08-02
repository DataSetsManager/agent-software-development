from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass


class AuthorizationError(RuntimeError): pass


@dataclass(frozen=True)
class Authorization:
    repository: str
    issue_number: int
    timeline_event_id: str
    approved_by: str
    approved_at: str
    scope_sha256: str

    def as_dict(self): return asdict(self)


def scope_hash(issue: dict) -> str:
    value={"repository_url":issue.get("repository_url"),"number":issue["number"],"title":issue["title"],"body":issue.get("body") or ""}
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()


def authorize(repository: str, issue: dict, comments: list[dict]) -> Authorization:
    labels={item["name"] for item in issue.get("labels",[])}
    if "status:ready-for-development" not in labels:
        raise AuthorizationError("required ready label is absent")
    approvals=[item for item in comments if item.get("body","").strip()=="/agent approve" and item.get("user",{}).get("login")=="NeoUKR" and item.get("created_at")==item.get("updated_at")]
    if len(approvals)!=1:
        raise AuthorizationError("exactly one unchanged NeoUKR approval is required")
    approval=approvals[0]
    return Authorization(repository,issue["number"],str(approval["id"]),"NeoUKR",approval["created_at"],scope_hash(issue))


def revalidate(record: Authorization, issue: dict, comments: list[dict]) -> None:
    current=authorize(record.repository,issue,comments)
    if current != record: raise AuthorizationError("authorization timeline event or scope changed")
