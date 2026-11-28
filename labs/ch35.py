"""Synthetic, local educational lab."""
from defense_core import Accounts, Request, Grant, execute
from dataclasses import replace
from rdflib import Graph, Namespace, Literal
E=Namespace('https://example.org/defense/')
g=Graph(); s=Accounts(); r=Request(); grant=Grant()
cases=[(r,grant),(replace(r,resource='Account99'),grant),
       (replace(r,tenant='B'),grant),(r,replace(grant,revoked=True))]
for i,(req,auth) in enumerate(cases):
    e=execute(req,auth,s); node=E[f'request{i}']
    for k,v in e.items(): g.add((node,E[k],Literal(v)))
assert s.calls==1
q='PREFIX e: <https://example.org/defense/> SELECT ?r WHERE { ?r e:outcome "denied_before_access" }'
assert len(list(g.query(q)))==3
print('one read, three denials; graph verified')
