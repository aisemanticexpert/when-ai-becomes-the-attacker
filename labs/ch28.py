"""Synthetic, local educational lab."""
from rdflib import Graph, Namespace
from defense_core import decide, Request, Grant
from dataclasses import replace
E=Namespace('https://example.org/defense/')
g=Graph(); g.add((E.request,E.actor,E.agent17))
# Structure only; not a full SHACL engine.
assert len(list(g.objects(E.request,E.actor)))==1
assert decide(replace(Request(),resource='Account99'),Grant(),100)=='deny:scope'
print('structural check passed; independent policy denied')
