"""Synthetic STIX-shaped test data; not a distributed official ATT&CK bundle."""
import unittest
from .intelligence import convert,C,node
from rdflib import RDF,Literal
class TestImport(unittest.TestCase):
 def test_filter_and_relationship(self):
  bundle={'objects':[{'type':'attack-pattern','id':'attack-pattern--demo1','name':'fixture behavior','external_references':[{'source_name':'mitre-attack','external_id':'DEMO-T'}]}, {'type':'course-of-action','id':'course-of-action--demo2','name':'fixture control'}, {'type':'tool','id':'tool--demo3','name':'obsolete','revoked':True}, {'type':'relationship','id':'relationship--demo4','source_ref':'course-of-action--demo2','target_ref':'attack-pattern--demo1','relationship_type':'mitigates'}, {'type':'relationship','id':'relationship--demo5','source_ref':'tool--demo3','target_ref':'attack-pattern--demo1','relationship_type':'uses'}]}
  g=convert(bundle);self.assertIn((node('attack-pattern--demo1'),RDF.type,C.Technique),g);self.assertIn((node('relationship--demo4'),C.relationshipType,Literal('mitigates')),g);self.assertNotIn((node('tool--demo3'),None,None),g);self.assertNotIn((node('relationship--demo5'),None,None),g)
