"""Synthetic, local educational lab."""
from pathlib import Path
from rdflib import Graph
path=Path(__file__).resolve().parents[1]/'ontology'/'sds-aidefense.ttl'
g=Graph().parse(path,format='turtle')
q="""PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT ?term WHERE { VALUES ?term {
<https://ontology.semanticdataservices.com/aidefense#AccessMediation>
<https://ontology.semanticdataservices.com/aidefense#NetworkIsolation>
} ?term a owl:Class . }"""
rows=list(g.query(q)); assert len(rows)==2
for row in rows: print(row.term)
