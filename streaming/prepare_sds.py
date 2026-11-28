"""Materialize a small, provenance-preserving slice of actual named SDS triples."""
from rdflib import Graph, URIRef, RDF, RDFS, OWL
from rdflib.namespace import DCTERMS
from .core import ROOT,S
src=Graph().parse(ROOT/'ontology'/'sds-aidefense.ttl')
terms={S[x] for x in ['Agent','AccessMediation','NetworkIsolation','DefensiveTechnique',
    'NetworkTrafficAnalysis','NetworkTrafficFiltering','OutboundTrafficFiltering',
    'OutboundNetworkTraffic','NetworkTraffic','OTProtocolMessage','RemoteCommand',
    'AuthorizationEventThresholding','Authorization','AuthenticationEventThresholding','Authentication',
    'ResourceAccessPatternAnalysis','ProcessAnalysis','Process','File','Credential']}
props={RDF.type,RDFS.label,RDFS.subClassOf,DCTERMS.source,S.filters,S.analyzes,S.enables}
out=Graph();out.bind('aidef',S);out.bind('dct',DCTERMS)
for term in terms:
    assert (term,RDF.type,OWL.Class) in src,term
    for p,o in src.predicate_objects(term):
        if p in props and not isinstance(o,__import__('rdflib').BNode):out.add((term,p,o))
out.serialize(ROOT/'streaming'/'sds_slice.ttl',format='turtle'); print('Selected asserted SDS triples:',len(out))
