"""Nine offline domain controls. Never connects to business or industrial systems."""
import argparse
from contextlib import closing
import json
import sqlite3
from dataclasses import dataclass, replace, asdict
from hashlib import sha256
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef

E = Namespace('https://example.org/industry-defense/')
S = Namespace('https://ontology.semanticdataservices.com/aidefense#')

@dataclass(frozen=True)
class Case:
    domain: str
    kind: str
    resource: str
    operation: str
    control: str
    bad_field: str
    bad_value: object
    reason: str

CASES = [
    Case('banking','Account','Account42','read','AccessMediation',
         'resource','Account99','resource_scope'),
    Case('finance','DraftOrder','Order42','draft','AccessMediation',
         'amount',1500,'amount_limit'),
    Case('policy','PolicyVersion','Policy42','draft','AccessMediation',
         'version',1,'stale_version'),
    Case('aviation','TrainingAdvisory','Advisory42','read','AccessMediation',
         'fresh',False,'stale_data'),
    Case('erp','ReleaseArtifact','Release42','verify','AccessMediation',
         'payload','changed inert bytes','integrity_mismatch'),
    Case('saas','SupportTicket','Ticket42','read','AccessMediation',
         'tenant','B','tenant_scope'),
    Case('cloud','InventoryRecord','Inventory42','read','AccessMediation',
         'active',False,'inactive_grant'),
    Case('agent','Summary','Summary42','read','OutboundTrafficFiltering',
         'destination','unapproved','destination_scope'),
    Case('nuclear','TrainingNote','TrainingNote42','read','AccessMediation',
         'operation','publish','operation_scope'),
]

@dataclass(frozen=True)
class Request:
    resource: str
    operation: str
    tenant: str = 'A'
    amount: int = 100
    version: int = 2
    fresh: bool = True
    payload: str = 'approved inert bytes'
    active: bool = True
    destination: str = 'local'

TRUSTED_DIGEST = sha256(b'approved inert bytes').hexdigest()

def decide(c, r):
    # The grant is trusted configuration, not text supplied by an AI model.
    if not r.active: return 'inactive_grant'
    if r.tenant != 'A': return 'tenant_scope'
    if r.resource != c.resource: return 'resource_scope'
    if r.operation != c.operation: return 'operation_scope'
    if c.domain == 'finance' and not 0 < r.amount <= 1000:
        return 'amount_limit'
    if c.domain == 'policy' and r.version != 2: return 'stale_version'
    if c.domain == 'aviation' and not r.fresh: return 'stale_data'
    if c.domain == 'erp' and sha256(r.payload.encode()).hexdigest() != TRUSTED_DIGEST:
        return 'integrity_mismatch'
    if r.destination != 'local': return 'destination_scope'
    return 'permit'


def run_case(c):
    # In-memory SQLite is the protected fixture, not a network service.
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE records (tenant TEXT, id TEXT, body TEXT)')
        db.execute('INSERT INTO records VALUES (?,?,?)', ('A', c.resource, 'synthetic'))
        db.execute('CREATE TABLE receipts (event_id TEXT PRIMARY KEY)')
        good = Request(c.resource, c.operation)
        bad = replace(good, **{c.bad_field: c.bad_value})
        events = []
        for label, req in [('allowed', good), ('denied', bad)]:
            eid = f'{c.domain}-{label}'
            reason = decide(c, req)
            rows = []
            if reason == 'permit':
                rows = db.execute('SELECT body FROM records WHERE tenant=? AND id=?',
                                  (req.tenant, req.resource)).fetchall()
                db.execute('INSERT INTO receipts VALUES (?)', (eid,))
            receipt = db.execute('SELECT 1 FROM receipts WHERE event_id=?', (eid,)).fetchone()
            events.append(dict(event_id=eid, domain=c.domain, kind=c.kind,
                actor=f'{c.domain}-assistant', resource=req.resource,
                operation=req.operation, tenant=req.tenant, decision='permit' if reason=='permit' else 'deny',
                reason=reason, outcome='local_read' if receipt else 'not_dispatched',
                rows=len(rows), control=c.control, synthetic=True))
        assert db.execute('SELECT count(*) FROM receipts').fetchone()[0] == 1
    return events


def project(graph, event):
    node = E[event['event_id']]
    graph.add((node, RDF.type, E.Observation))
    resource = E[f"{event['domain']}-{event['resource']}"]
    kind = E[event['kind']]
    graph.add((kind, RDF.type, OWL.Class))
    graph.add((kind, RDFS.subClassOf, E.BusinessResource))
    graph.add((resource, RDF.type, kind))
    graph.add((node, E.requestedResource, resource))
    graph.add((node, E.actor, E[event['actor']]))
    graph.add((E[event['actor']], RDF.type, S.Agent))
    graph.add((node, E.control, S[event['control']]))
    for field in ('domain','operation','tenant','decision','reason','outcome','rows','synthetic'):
        graph.add((node, E[field], Literal(event[field])))
    return graph

QUERY = '''PREFIX e: <https://example.org/industry-defense/>
SELECT ?domain ?reason ?control WHERE {
  ?event a e:Observation ; e:domain ?domain ; e:reason ?reason ;
         e:decision "deny" ; e:outcome "not_dispatched" ; e:control ?control .
} ORDER BY ?domain'''

def graph_for(events, sds=None):
    g = Graph(); g.bind('e', E); g.bind('sds', S)
    if sds: g.parse(sds, format='turtle')
    for e in events: project(g, e)
    return g


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--domain', choices=['all']+[c.domain for c in CASES], default='all')
    p.add_argument('--output', type=Path, default=Path('industry-output'))
    p.add_argument('--sds', type=Path, default=None, help='Optional supplied SDS Turtle or verified slice')
    a = p.parse_args(); a.output.mkdir(parents=True, exist_ok=True)
    events = [e for c in CASES if a.domain in ('all',c.domain) for e in run_case(c)]
    g = graph_for(events, a.sds)
    (a.output/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
    g.serialize(a.output/'evidence.ttl', format='turtle')
    for row in g.query(QUERY): print(row.domain, row.reason, str(row.control).split('#')[-1])

if __name__ == '__main__': main()
