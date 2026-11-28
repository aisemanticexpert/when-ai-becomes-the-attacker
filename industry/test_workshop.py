import unittest
from dataclasses import replace
from rdflib import RDF
from industry.workshop import CASES, E, QUERY, Request, decide, run_case, graph_for

class Tests(unittest.TestCase):
    def test_each_domain(self):
        for c in CASES:
            with self.subTest(domain=c.domain):
                good,bad=run_case(c)
                self.assertEqual((good['decision'],good['rows']),('permit',1))
                self.assertEqual((bad['decision'],bad['rows'],bad['reason']),('deny',0,c.reason))
                self.assertEqual(bad['outcome'],'not_dispatched')
    def test_graph(self):
        events=[e for c in CASES for e in run_case(c)]
        g=graph_for(events)
        self.assertEqual(len(set(g.subjects(RDF.type,E.Observation))),18)
        self.assertEqual(len(list(g.query(QUERY))),9)
    def test_replay(self):
        events=run_case(CASES[0]); g=graph_for(events)
        self.assertEqual(len(g),len(graph_for(events+events)))
    def test_common_scope(self):
        for c in CASES:
            r=Request(c.resource,c.operation)
            for change in ({'tenant':'B'},{'resource':'other'},{'operation':'unknown'},{'active':False}):
                self.assertNotEqual(decide(c,replace(r,**change)),'permit')

if __name__=='__main__': unittest.main()
