"""Synthetic, local educational lab."""
from rdflib import Graph, Namespace
E=Namespace('https://example.org/defense/')
g=Graph(); g.add((E.accountService,E.dependsOn,E.database)); g.add((E.database,E.owner,E.dataTeam))
q='PREFIX e: <https://example.org/defense/> SELECT ?owner WHERE { e:accountService e:dependsOn/e:owner ?owner }'
assert list(g.query(q))[0].owner==E.dataTeam
print('dependency owner: dataTeam')
