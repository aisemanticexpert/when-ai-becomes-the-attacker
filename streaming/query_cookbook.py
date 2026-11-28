"""Defensive evidence questions against a local lab ledger and the SDS slice."""
from pathlib import Path
import sys
from .core import graph,load_events
PREFIX='''PREFIX sd: <https://example.org/stream-defense#>
PREFIX s: <https://ontology.semanticdataservices.com/aidefense#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
'''
QUERIES={
 'Denied resources':'''SELECT ?resource ?reason WHERE {
 ?event sd:kind "decision" ; sd:status "deny" ;
        sd:resource ?resource ; sd:reason ?reason .
} ORDER BY ?resource''',
 'Resource reads':'''SELECT ?resource ?tenant WHERE {
 ?event sd:kind "resource_read" ; sd:status "released" ;
        sd:resource ?resource ; sd:tenant ?tenant .
}''',
 'Denied requests with not-dispatched evidence':'''SELECT ?trace ?resource WHERE {
 ?d sd:kind "decision" ; sd:status "deny" ; sd:trace ?trace ;
    sd:resource ?resource ; sd:tenant ?tenant ; sd:actor ?actor ; sd:taskRef ?task .
 ?o sd:kind "outcome" ; sd:status "not_dispatched" ; sd:trace ?trace ;
    sd:resource ?resource ; sd:tenant ?tenant ; sd:actor ?actor ; sd:taskRef ?task .
} ORDER BY ?resource''',
 'Network filtering provenance':'''SELECT ?artifact ?upstream WHERE {
 s:OutboundTrafficFiltering s:filters ?artifact ; dct:source ?upstream .
}''',
 'Network observations and SDS control families':'''SELECT ?status ?artifact WHERE {
 ?e sd:kind "network" ; sd:status ?status ; sd:controlTechnique ?technique .
 ?technique rdfs:subClassOf+ s:NetworkIsolation ; s:filters ?artifact .
}''',
 'Evidence by source':'''SELECT ?source (COUNT(?e) AS ?count) WHERE {
 ?e a sd:SecurityEvent ; sd:source ?source .
} GROUP BY ?source ORDER BY ?source'''}
if __name__=='__main__':
 g=graph(load_events(Path(sys.argv[1])))
 for title,q in QUERIES.items():
  print('\n'+title)
  for r in g.query(PREFIX+q):print(' | '.join(str(v) for v in r))
