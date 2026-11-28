"""Inspect actual asserted SDS terms, not inferred permission rules."""
from rdflib import Graph, Namespace, RDF, OWL, RDFS
from rdflib.namespace import DCTERMS
from hashlib import sha256
from .core import ROOT,S
p=ROOT/'ontology'/'sds-aidefense.ttl';g=Graph().parse(p)
print('version:',g.value(Namespace(str(S).rstrip('#'))[''],OWL.versionInfo))
print('SHA256:',sha256(p.read_bytes()).hexdigest(),'triples:',len(g))
q='''PREFIX s: <https://ontology.semanticdataservices.com/aidefense#>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT ?control ?verb ?artifact ?upstream WHERE {
 VALUES ?control {s:OutboundTrafficFiltering s:AuthorizationEventThresholding
                   s:AuthenticationEventThresholding s:NetworkTrafficFiltering}
 VALUES ?verb {s:filters s:analyzes}
 ?control ?verb ?artifact ; dct:source ?upstream .
} ORDER BY ?control ?artifact'''
for row in g.query(q):print(' | '.join(str(x).split('#')[-1] for x in row))
print('Named ancestors of OutboundTrafficFiltering:')
for row in g.query('''PREFIX s: <https://ontology.semanticdataservices.com/aidefense#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?parent WHERE {s:OutboundTrafficFiltering rdfs:subClassOf+ ?parent . FILTER(isIRI(?parent))} ORDER BY ?parent'''):
 print(str(row.parent).split('#')[-1])
