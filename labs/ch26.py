"""Synthetic, local educational lab."""
from pathlib import Path
from hashlib import sha256
from rdflib import Graph, RDF, OWL
p=Path(__file__).resolve().parents[1]/'ontology'/'sds-aidefense.ttl'
g=Graph().parse(p,format='turtle')
print('SHA256',sha256(p.read_bytes()).hexdigest())
print('triples',len(g)); assert len(g)==53123
for t in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual):
    print(t.split('#')[-1],len(set(g.subjects(RDF.type,t))))
