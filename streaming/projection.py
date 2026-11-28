"""Incremental RDF projection of a single append-only local event ledger.
Restart reconstructs it from durable events. No destructive ledger changes in this lab.
"""
from threading import RLock
import json
from .core import connect,new_graph,append_event,alerts
class Projection:
    def __init__(self,ledger):
        self.ledger=ledger;self.cursor=0;self.events=[];self.g=new_graph();self.lock=RLock()
    def refresh(self):
        with self.lock:
            with connect(self.ledger) as c:
                c.execute('CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, body TEXT NOT NULL)')
                rows=c.execute('SELECT rowid,body FROM events WHERE rowid>? ORDER BY rowid',(self.cursor,)).fetchall()
            for index,body in rows:
                e=json.loads(body);append_event(self.g,e);self.events.append(e);self.cursor=index
            return {'events':list(self.events),'alerts':alerts(self.g),'triples':len(self.g)}
