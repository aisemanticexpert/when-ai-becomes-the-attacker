"""Inspect declared OWL classes in a local ontology; no remote imports."""
import sys
from rdflib import Graph,RDF,OWL,RDFS
from pathlib import Path
g=Graph().parse(Path(sys.argv[1]),format='turtle')
for cls in sorted(set(g.subjects(RDF.type,OWL.Class)),key=str)[:50]:
    print(cls, g.value(cls,RDFS.label,default='(unlabeled)'))
