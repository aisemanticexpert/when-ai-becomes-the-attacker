"""Synthetic, local educational lab."""
from rdflib import Graph, Namespace
EX=Namespace('https://example.org/defense/')
g=Graph(); g.add((EX.grant,EX.permittedResource,EX.Account42))
rows=list(g.query('SELECT ?r WHERE { <https://example.org/defense/grant> <https://example.org/defense/permittedResource> ?r }'))
assert rows[0].r==EX.Account42
print(rows[0].r)
