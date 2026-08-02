from __future__ import annotations

import time
from dataclasses import dataclass

@dataclass
class Lease:
    value: str
    expires_at: float
    def read(self)->str:
        if not self.value or time.monotonic()>=self.expires_at:
            self.revoke()
            raise RuntimeError("credential lease expired or was already consumed")
        value = self.value
        self.revoke()
        return value
    def revoke(self): self.value=""; self.expires_at=0

def windows_credential(target:str="DataSetsManager/OpenAI",ttl_seconds:int=60)->Lease:
    import win32cred
    credential=win32cred.CredRead(target,win32cred.CRED_TYPE_GENERIC)
    value=credential["CredentialBlob"]
    if isinstance(value,bytes): value=value.decode("utf-16-le").rstrip("\x00")
    return Lease(value,time.monotonic()+min(max(ttl_seconds,1),60))
