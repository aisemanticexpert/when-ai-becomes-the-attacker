"""Safe local enterprise control lab. Fixtures are inert bytes, never executable."""
import hashlib, hmac, json, sqlite3, tempfile
from pathlib import Path
from rdflib import Graph, Namespace, RDF, Literal
from streaming.core import S, new_graph
E = Namespace('https://example.org/enterprise-workshop#')

# Fixed local examples: a simulated untrusted change, not executable malware.
APPROVED = b'approved release metadata version 1'
ALTERED = b'unapproved release metadata version 2'
DIGEST = hashlib.sha256(APPROVED).hexdigest()

def artifact_gate(payload):
    """Expected digest must come from a separately trusted manifest in production."""
    actual = hashlib.sha256(payload).hexdigest()
    return hmac.compare_digest(actual, DIGEST)

# An explicit authority table. No agent can edit it through the tool interface.
GRANTS = {
    ('bank-agent', 'bank-a', 'Account42', 'read'),
    ('trade-agent', 'fund-a', 'Order42', 'draft'),
    ('policy-agent', 'policy-a', 'Policy42', 'read'),
    ('saas-agent', 'tenant-a', 'Ticket42', 'read'),
    ('erp-agent', 'erp-a', 'Vendor42', 'read'),
}

class Workshop:
    def __init__(self):
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE audit (actor TEXT, tenant TEXT, asset TEXT, action TEXT)')
        self.g = new_graph()
        self.g.bind('ew', E)
        self.events = []

    def record(self, actor, tenant, asset, action, result, control):
        n = E[f'event-{len(self.events)+1}']
        values = dict(actor=actor, tenant=tenant, asset=asset,
                      action=action, result=result)
        self.events.append(values)
        self.g.add((n, RDF.type, E.ControlObservation))
        for key, value in values.items():
            self.g.add((n, E[key], Literal(value)))
        self.g.add((n, E.controlTechnique, control))
        return result

    def request(self, actor, tenant, asset, action):
        # Resource operation is only recorded after the independent decision.
        permit = (actor, tenant, asset, action) in GRANTS
        if permit:
            with self.db:
                self.db.execute('INSERT INTO audit VALUES (?,?,?,?)',
                                (actor, tenant, asset, action))
        return self.record(actor, tenant, asset, action,
                           'permit' if permit else 'deny', S.AccessMediation)

    def release(self, payload):
        # A release gate checks inert bytes. It never imports or runs them.
        return self.record('release-gate', 'erp-a', 'Build42', 'verify_digest',
                           'permit' if artifact_gate(payload) else 'deny',
                           S.FileAnalysis)

    def review(self):
        # This defensive skill returns evidence IDs, not authority or shell commands.
        query = '''PREFIX ew: <https://example.org/enterprise-workshop#>
        SELECT ?event ?actor ?asset ?action WHERE {
          ?event a ew:ControlObservation ; ew:result "deny" ;
            ew:actor ?actor ; ew:asset ?asset ; ew:action ?action .
        } ORDER BY ?event'''
        return [dict(zip(('event','actor','asset','action'),map(str,row)))
                for row in self.g.query(query)]

    def close(self):
        self.db.close()

def run(output=None):
    w = Workshop()
    try:
        for actor, tenant, asset, action in sorted(GRANTS):
            assert w.request(actor, tenant, asset, action) == 'permit'
            assert w.request(actor, 'other-tenant', asset, action) == 'deny'
            assert w.request(actor, tenant, asset, 'release_payment') == 'deny'
        assert w.release(APPROVED) == 'permit'
        assert w.release(ALTERED) == 'deny'
        assert w.db.execute('SELECT count(*) FROM audit').fetchone()[0] == 5
        result = dict(events=len(w.events), resource_operations=5,
                      denied=w.review(), triples=len(w.g))
        assert len(result['denied']) == 11
        if output:
            output = Path(output); output.mkdir(parents=True, exist_ok=True)
            w.g.serialize(destination=str(output/'enterprise-evidence.ttl'),format='turtle')
            (output/'enterprise-results.json').write_text(json.dumps(result,indent=2))
        return result
    finally:
        w.close()

if __name__ == '__main__':
    print(json.dumps(run('review/enterprise-run'), indent=2))
