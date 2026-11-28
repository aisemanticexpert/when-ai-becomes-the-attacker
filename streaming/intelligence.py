"""Offline STIX import for defensive coverage and ontology alignment.
It does not download, run or reproduce offensive software.
"""
import json, argparse, hashlib
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS
from rdflib.namespace import DCTERMS
C=Namespace('https://example.org/cti#')
TYPES={'attack-pattern':'Technique','course-of-action':'Mitigation',
       'tool':'Tool','malware':'Malware','intrusion-set':'Group',
       'campaign':'Campaign','x-mitre-detection-strategy':'DetectionStrategy',
       'x-mitre-analytic':'Analytic','x-mitre-data-component':'DataComponent',
       'x-mitre-tactic':'Tactic','x-mitre-matrix':'Matrix'}
def node(id):return URIRef('urn:stix:'+id)
def convert(bundle):
    g=Graph();g.bind('cti',C);items={x['id']:x for x in bundle['objects'] if x.get('id') and not x.get('revoked') and not x.get('x_mitre_deprecated') and x.get('type') in TYPES}
    for id,x in items.items():
        n=node(id);g.add((n,RDF.type,C[TYPES[x['type']]]))
        g.add((n,RDFS.label,Literal(x.get('name','unnamed'))))
        if x.get('modified'):g.add((n,C.modified,Literal(x['modified'])))
        for ref in x.get('external_references',[]):
            if ref.get('source_name') in ('mitre-attack','mitre-mobile-attack','mitre-ics-attack'):
                if ref.get('external_id'):g.add((n,C.externalId,Literal(ref['external_id'])))
                if ref.get('url','').startswith('https://attack.mitre.org/'):g.add((n,DCTERMS.source,URIRef(ref['url'])))
        for p in x.get('x_mitre_platforms',[]):g.add((n,C.platform,Literal(p)))
    for x in bundle['objects']:
        if x.get('type')!='relationship' or x.get('revoked') or x.get('x_mitre_deprecated'):continue
        a,b=x.get('source_ref'),x.get('target_ref')
        if a not in items or b not in items:continue
        r=node(x['id']);g.add((r,RDF.type,C.Relationship));g.add((r,C.subject,node(a)));g.add((r,C.object,node(b)));g.add((r,C.relationshipType,Literal(x['relationship_type'])))
    return g
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bundle');p.add_argument('output');a=p.parse_args()
    raw=Path(a.bundle).read_bytes();g=convert(json.loads(raw));g.serialize(a.output,format='turtle')
    print('Input SHA256',hashlib.sha256(raw).hexdigest(),'Output triples',len(g))
