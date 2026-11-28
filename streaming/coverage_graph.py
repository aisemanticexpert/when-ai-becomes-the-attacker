"""A source-verified reference catalog plus proposed local control/test records."""
from rdflib import Graph,Namespace,RDF,RDFS,Literal,URIRef
from rdflib.namespace import DCTERMS
from .core import new_graph,S
C=Namespace('https://example.org/coverage#')
RECORDS=[('T1078','DET0560','M1032','AuthenticationEventThresholding','identity','verified-local-fixture'),
 ('T1698','DET0942','M1038','AccessMediation','agent-tool','verified-local-fixture'),
 ('T1699','DET0941','M1038','AccessMediation','agent-tool','unverified'),
 ('T1698','DET0942','M1030','OutboundTrafficFiltering','network','unverified')]
def build():
 g=new_graph();g.bind('cv',C)
 for i,(t,d,m,s,owner,status) in enumerate(RECORDS):
  n=C[f'deployment{i}'];g.add((n,RDF.type,C.ControlAssessment));g.add((n,C.technique,URIRef('https://attack.mitre.org/techniques/'+t+'/')));g.add((n,C.strategy,URIRef('https://attack.mitre.org/detectionstrategies/'+d+'/')));g.add((n,C.mitigation,URIRef('https://attack.mitre.org/mitigations/'+m+'/')));g.add((n,C.sdsReference,S[s]));g.add((n,C.owner,Literal(owner)));g.add((n,C.status,Literal(status)));g.add((n,C.mappingStatus,Literal('proposed-local-mapping')))
 return g
if __name__=='__main__':
 g=build();q='''PREFIX cv: <https://example.org/coverage#>
SELECT ?control ?owner ?sds WHERE {
 ?control a cv:ControlAssessment ; cv:status "unverified" ;
  cv:owner ?owner ; cv:sdsReference ?sds .
} ORDER BY ?owner'''
 rows=list(g.query(q));assert len(rows)==2
 for r in rows:print(r.owner, str(r.sds).split('#')[-1], 'requires verification')
