"""Regression checks for the nine fictional domain examples on page 230."""
import contextlib
import io
import unittest
from rdflib import Literal, RDF
from enterprise.cover_domains import CASES, E, run


class CoverDomainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.graph = run()

    def check_domain(self, domain):
        _, resource, allowed, target, denied = next(c for c in CASES if c[0] == domain)
        for i, expected in enumerate(((resource, allowed, 'permit', 'mock_dispatched'),
                                      (target, denied, 'deny', 'not_dispatched'))):
            event = E[f'{domain}-event-{i}']
            self.assertIn((event, RDF.type, E.Observation), self.graph)
            self.assertEqual(self.graph.value(event, E.actor), E[f'{domain}-assistant'])
            self.assertEqual(self.graph.value(event, E.domain), Literal(domain))
            for prop, value in zip((E.requestedResource, E.operation, E.decision, E.outcome), expected):
                self.assertEqual(list(self.graph.objects(event, prop)), [Literal(value)])

    def test_banking(self): self.check_domain('banking')
    def test_finance(self): self.check_domain('finance')
    def test_policy(self): self.check_domain('policy')
    def test_aviation(self): self.check_domain('aviation')
    def test_erp(self): self.check_domain('erp')
    def test_saas(self): self.check_domain('saas')
    def test_cloud(self): self.check_domain('cloud')
    def test_agent(self): self.check_domain('agent')
    def test_nuclear(self): self.check_domain('nuclear')

    def test_total_events(self):
        self.assertEqual(len(set(self.graph.subjects(RDF.type, E.Observation))), 18)
        self.assertEqual(len(set(self.graph.subjects(E.decision, Literal('deny')))), 9)
        self.assertEqual(len(set(self.graph.subjects(E.decision, Literal('permit')))), 9)


if __name__ == '__main__':
    unittest.main()
