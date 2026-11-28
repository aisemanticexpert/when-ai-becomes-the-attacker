"""Shared model, durable evidence ledger and deterministic defensive correlation.
All inputs are synthetic; no scanning or remote resource operations.
"""
import json, sqlite3, time, uuid, re, math
from pathlib import Path
from contextlib import contextmanager
from urllib.parse import quote
def qualified(prefix,*parts):
    return E[prefix + "/" + "/".join(quote(x,safe="") for x in parts)]
from rdflib import Graph, Namespace, RDF, RDFS, Literal, URIRef, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://example.org/stream-defense#')
S = Namespace('https://ontology.semanticdataservices.com/aidefense#')
POLICY = 'accounts-policy-v1'
SOURCES = {'request':'gateway', 'decision':'policy',
           'outcome':'gateway', 'resource_read':'resource',
           'network':'network-simulator','content':'retrieval-simulator'}
FIELDS = {'id','trace','tenant','agent','task','resource','kind','source',
          'at','status','reason','policy','operation'}
SAFE = re.compile(r'^[A-Za-z0-9_.:-]{1,100}$')

@contextmanager
def connect(path):
    con = sqlite3.connect(path, timeout=10)
    try:
        con.execute('PRAGMA journal_mode=WAL')
        with con:
            yield con
    finally:
        con.close()

def canonical(event):
    return json.dumps(event, sort_keys=True, separators=(',', ':'), allow_nan=False)

def validate(e):
    if not isinstance(e, dict) or set(e) != FIELDS:
        raise ValueError('unexpected event fields')
    if any(not isinstance(e[k], str) or not SAFE.fullmatch(e[k])
           for k in FIELDS - {'at'}):
        raise ValueError('invalid string field')
    if type(e['at']) not in (float, int) or not math.isfinite(e['at']) or e['at'] < 0:
        raise ValueError('invalid timestamp')
    if SOURCES.get(e['kind']) != e['source']:
        raise ValueError('invalid kind/source pairing')
    allowed = {'request': {'proposed'}, 'decision': {'permit','deny'},
               'outcome': {'not_dispatched','completed','no_release'},
               'resource_read': {'released'}, 'network': {'allowed','blocked'},
               'content': {'untrusted_instruction','ordinary'}}
    if e['status'] not in allowed[e['kind']]:
        raise ValueError('invalid status')
    return e

def event(kind, trace, status, reason, resource, *, at=None,
          tenant='A', agent='agent17', task='task42', operation='read'):
    return validate(dict(id=uuid.uuid4().hex, trace=trace, tenant=tenant,
        agent=agent, task=task, resource=resource, kind=kind,
        source=SOURCES[kind], at=time.time() if at is None else at,
        status=status, reason=reason, policy=POLICY, operation=operation))

def init_gateway(path):
    with connect(path) as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS accounts (
            tenant TEXT, id TEXT, summary TEXT, PRIMARY KEY(tenant,id));
        CREATE TABLE IF NOT EXISTS grants (
            tenant TEXT, agent TEXT, task TEXT, resource TEXT,
            operation TEXT, expires REAL, revoked INTEGER,
            PRIMARY KEY(tenant,agent,task,resource,operation));
        CREATE TABLE IF NOT EXISTS outbox (
            seq INTEGER PRIMARY KEY, id TEXT UNIQUE, body TEXT NOT NULL,
            sent INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS audit (
            trace TEXT PRIMARY KEY, tenant TEXT, resource TEXT);
        ''')
        c.executemany('INSERT OR IGNORE INTO accounts VALUES(?,?,?)',
            [('A','Account42','Synthetic approved account'),('B','Account99','Synthetic restricted account')])
        c.execute('INSERT OR IGNORE INTO grants VALUES(?,?,?,?,?,?,?)',
                  ('A','agent17','task42','Account42','read',time.time()+3600,0))

def emit(c, e):
    c.execute('INSERT INTO outbox(id,body) VALUES(?,?)',(e['id'],canonical(e)))

def request(path, resource, *, tenant='A', agent='agent17', task='task42', operation='read', trace=None):
    """A mock trusted principal, not an HTTP auth service. Authorization and read
    run in the same local transaction; nothing is authorized by the event graph."""
    trace = trace or uuid.uuid4().hex
    ctx=dict(tenant=tenant,agent=agent,task=task,operation=operation)
    with connect(path) as c:
        c.execute('BEGIN IMMEDIATE')
        emit(c,event('request',trace,'proposed','submitted',resource,**ctx))
        grant=c.execute('''SELECT 1 FROM grants WHERE tenant=? AND agent=?
            AND task=? AND resource=? AND operation=? AND revoked=0 AND expires>?''',
            (tenant,agent,task,resource,operation,time.time())).fetchone()
        if not grant:
            emit(c,event('decision',trace,'deny','scope_or_expiry',resource,**ctx))
            emit(c,event('outcome',trace,'not_dispatched','policy_denied',resource,**ctx))
            return trace, None
        # Resource restriction is also applied to the query itself.
        row=c.execute('SELECT summary FROM accounts WHERE tenant=? AND id=?',
                      (tenant,resource)).fetchone()
        if not row:
            emit(c,event('decision',trace,'deny','resource_unavailable',resource,**ctx))
            emit(c,event('outcome',trace,'no_release','resource_missing',resource,**ctx))
            return trace,None
        emit(c,event('decision',trace,'permit','active_grant',resource,**ctx))
        c.execute('INSERT INTO audit VALUES(?,?,?)',(trace,tenant,resource))
        emit(c,event('resource_read',trace,'released','scoped_query',resource,**ctx))
        emit(c,event('outcome',trace,'completed','read_finished',resource,**ctx))
        return trace,row[0]

def network_observation(path, *, trace=None, blocked=True, at=None, tenant='A'):
    """A synthetic sensor event, NOT a packet transmission or firewall change."""
    trace=trace or uuid.uuid4().hex
    e=event('network',trace,'blocked' if blocked else 'allowed',
            'egress_policy' if blocked else 'approved_destination',
            'external-demo' if blocked else 'accounts-service', at=at, tenant=tenant,
            operation='connect')
    with connect(path) as c: emit(c,e)
    return e

def revoke(path):
    with connect(path) as c:
        c.execute('UPDATE grants SET revoked=1 WHERE tenant=? AND agent=?',('A','agent17'))

def pending(path):
    with connect(path) as c:
        return [(i,json.loads(body)) for i,body in c.execute(
            'SELECT id,body FROM outbox WHERE sent=0 ORDER BY seq')]

def mark_sent(path,id):
    with connect(path) as c: c.execute('UPDATE outbox SET sent=1 WHERE id=?',(id,))

def ingest(path,e):
    """Durable idempotent ingestion; same ID with changed body is rejected."""
    validate(e); body=canonical(e)
    with connect(path) as c:
        c.execute('CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, body TEXT NOT NULL)')
        c.execute('BEGIN IMMEDIATE')
        prev=c.execute('SELECT body FROM events WHERE id=?',(e['id'],)).fetchone()
        if prev:
            if prev[0] != body: raise ValueError('event ID conflict')
            return False
        c.execute('INSERT INTO events VALUES(?,?)',(e['id'],body))
        return True

def load_events(path):
    with connect(path) as c:
        c.execute('CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,body TEXT NOT NULL)')
        return [json.loads(x[0]) for x in c.execute('SELECT body FROM events ORDER BY rowid')]

def new_graph():
    g=Graph(); g.bind('sd',E); g.bind('aidef',S)
    g.parse(ROOT/'streaming'/'extension.ttl',format='turtle')
    g.parse(ROOT/'streaming'/'sds_slice.ttl',format='turtle')
    return g

def append_event(g,e):
    validate(e)
    n=E['event-'+e['id']]; actor=qualified("actor",e["tenant"],e["agent"])
    task=qualified("task",e["tenant"],e["task"]); target=qualified("asset",e["tenant"],e["resource"])
    g.add((n,RDF.type,E.SecurityEvent)); g.add((actor,RDF.type,S.Agent))
    g.add((task,RDF.type,E.BusinessTask)); g.add((target,RDF.type,E.ProtectedAsset))
    for key,node in [('actor',actor),('taskRef',task),('target',target)]: g.add((n,E[key],node))
    for key,value in e.items():
        g.add((n,E[key],Literal(value,datatype=XSD.double) if key=='at' else Literal(value)))
    if e['kind']=='decision': g.add((n,E.controlTechnique,S.AccessMediation))
    elif e['kind']=='network': g.add((n,E.controlTechnique,S.OutboundTrafficFiltering))

def graph(events):
    g=new_graph()
    for e in events: append_event(g,e)
    return g

def alerts(g, seconds=60):
    """Correlate by tenant, agent and task, not a claimed malicious identity.
    Event time, bounded symmetric window, independent source labels in lab.
    A signal is not evidence of a successful intrusion."""
    q=(ROOT/'streaming'/'correlate.rq').read_text()
    return [dict(denial=str(r.denial),network=str(r.net),tenant=str(r.tenant),
                 agent=str(r.agent),task=str(r.task),label='suspected_boundary_violation')
            for r in g.query(q,initBindings={'window':Literal(seconds)})]
