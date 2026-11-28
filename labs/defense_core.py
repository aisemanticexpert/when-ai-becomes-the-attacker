"""Offline educational policy and evidence primitives. Not a production gateway."""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json, sqlite3
from datetime import datetime, timezone

@dataclass(frozen=True)
class Grant:
    actor: str = 'agent17'
    task: str = 'task42'
    tenant: str = 'A'
    resource: str = 'Account42'
    operation: str = 'read'
    expires: int = 200
    revoked: bool = False

@dataclass(frozen=True)
class Request:
    actor: str = 'agent17'
    task: str = 'task42'
    tenant: str = 'A'
    resource: str = 'Account42'
    operation: str = 'read'


def decide(req, grant, now, authenticated=True, explicit_deny=False):
    if not authenticated or explicit_deny:
        return 'deny:identity_or_policy'
    if grant.revoked or now >= grant.expires:
        return 'deny:inactive_grant'
    if any(getattr(req, k) != getattr(grant, k) for k in asdict(req)):
        return 'deny:scope'
    return 'permit'


def digest(req):
    return sha256(json.dumps(asdict(req), sort_keys=True,
                             separators=(',', ':')).encode()).hexdigest()


class Accounts:
    def __init__(self):
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE accounts (tenant TEXT, id TEXT, summary TEXT)')
        self.db.executemany('INSERT INTO accounts VALUES (?, ?, ?)',
                            [('A','Account42','Synthetic approved record'),
                             ('B','Account99','Synthetic restricted record')])
        self.calls = 0
    def read(self, req):
        self.calls += 1
        return self.db.execute('SELECT summary FROM accounts WHERE tenant=? AND id=?',
                               (req.tenant, req.resource)).fetchall()


def execute(req, grant, store, now=100):
    decision = decide(req, grant, now)
    rows = store.read(req) if decision == 'permit' else []
    return {'resource':req.resource,'decision':decision,'rows':len(rows),
            'outcome':'adapter_read' if decision=='permit' else 'denied_before_access'}
