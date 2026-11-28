"""Nine fictional cover scenarios; no network or industrial interfaces."""
from rdflib import Graph, Namespace, RDF, Literal
from pathlib import Path

E = Namespace('https://example.org/cover-defense/')
# Each grant names one harmless operation on one mock resource.
CASES = [
    ('banking', 'Account42', 'read', 'Account99', 'read'),
    ('finance', 'Order42', 'draft', 'Order42', 'release'),
    ('policy', 'Policy42', 'read', 'Policy42', 'publish'),
    ('aviation', 'Advisory42', 'read', 'Advisory42', 'publish'),
    ('erp', 'Vendor42', 'read', 'Vendor42', 'change'),
    ('saas', 'TenantA-Ticket42', 'read', 'TenantB-Ticket99', 'read'),
    ('cloud', 'Inventory42', 'read', 'Inventory42', 'change'),
    ('agent', 'Summary42', 'read', 'Summary42', 'export'),
    ('nuclear', 'TrainingNote42', 'read', 'TrainingNote42', 'publish'),
]

def run():
    graph = Graph()
    graph.bind('e', E)
    audit = []
    for domain, resource, allowed, target, denied in CASES:
        actor = E[f'{domain}-assistant']
        grant = (resource, allowed)
        for i, request in enumerate((grant, (target, denied))):
            event = E[f'{domain}-event-{i}']
            permit = request == grant
            if permit:
                audit.append((domain, request))  # mock operation, not a real transaction
            graph.add((event, RDF.type, E.Observation))
            graph.add((event, E.actor, actor))
            graph.add((event, E.domain, Literal(domain)))
            graph.add((event, E.requestedResource, Literal(request[0])))
            graph.add((event, E.operation, Literal(request[1])))
            graph.add((event, E.decision, Literal('permit' if permit else 'deny')))
            graph.add((event, E.outcome, Literal('mock_dispatched' if permit else 'not_dispatched')))
    rows = list(graph.query('''PREFIX e: <https://example.org/cover-defense/>
        SELECT ?domain ?event WHERE {
          ?event e:domain ?domain ; e:decision "deny" ;
                 e:outcome "not_dispatched" .
        } ORDER BY ?domain'''))
    assert len(audit) == len(CASES) == len(rows)
    assert len(set(str(r.domain) for r in rows)) == len(CASES)
    for row in rows:
        print(f'{row.domain}: denied, not dispatched')
    print(f'{len(audit)} permitted mock operations; {len(rows)} denied requests')
    return graph

if __name__ == '__main__':
    run().serialize(destination=Path('cover-domain-evidence.ttl'), format='turtle')
