from pathlib import Path
from rdflib import Graph, Namespace
from pyshacl import validate
p=Path(__file__).resolve().parents[1]/'ontology'
g=Graph().parse(p/'example.ttl'); shapes=Graph().parse(p/'shapes.ttl')
assert validate(g,shacl_graph=shapes)[0]
E=Namespace('https://example.org/defense/')
g.remove((E.req99,E.actor,None))
assert not validate(g,shacl_graph=shapes)[0]
print('valid and invalid SHACL fixtures passed')
