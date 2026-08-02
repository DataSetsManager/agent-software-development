import json
import sqlite3
from pathlib import Path

from .authorization import Authorization

class State:
    def __init__(self,path):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS authorizations (event_id TEXT PRIMARY KEY, record TEXT NOT NULL, result TEXT)"); self.db.commit()
    def claim(self,record:Authorization)->bool:
        try: self.db.execute("INSERT INTO authorizations(event_id,record) VALUES (?,?)",(record.timeline_event_id,json.dumps(record.as_dict(),sort_keys=True))); self.db.commit(); return True
        except sqlite3.IntegrityError: return False
    def finish(self,event_id:str,result:dict):
        self.db.execute("UPDATE authorizations SET result=? WHERE event_id=?",(json.dumps(result,sort_keys=True),event_id)); self.db.commit()
    def close(self): self.db.close()
