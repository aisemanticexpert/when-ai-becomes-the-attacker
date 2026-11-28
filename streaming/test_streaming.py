import unittest,tempfile,time
from pathlib import Path
from dataclasses import replace
from .core import *
from .demo import drain
from .dashboard import snapshot
class StreamingTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); p=Path(self.tmp.name)
        self.gw=p/'gw.db';self.ledger=p/'ledger.db';init_gateway(self.gw)
    def tearDown(self): self.tmp.cleanup()
    def test_actual_scoped_read(self):
        trace,row=request(self.gw,'Account42');self.assertIsNotNone(row)
        trace2,row=request(self.gw,'Account99');self.assertIsNone(row)
        with connect(self.gw) as c: self.assertEqual(c.execute('SELECT trace FROM audit').fetchall(),[(trace,)])
    def test_revocation(self):
        revoke(self.gw);self.assertIsNone(request(self.gw,'Account42')[1])
    def test_duplicate_and_conflict(self):
        e=event('network','tr','blocked','egress_policy','external-demo')
        self.assertTrue(ingest(self.ledger,e));self.assertFalse(ingest(self.ledger,e))
        with self.assertRaises(ValueError): ingest(self.ledger,dict(e,reason='changed'))
    def test_replay_outbox(self):
        request(self.gw,'Account99'); items=pending(self.gw);ingest(self.ledger,items[0][1]);drain(self.gw,self.ledger)
        self.assertEqual(len(load_events(self.ledger)),3)
    def test_correlation_late_arrival(self):
        request(self.gw,'Account99'); network_observation(self.gw)
        for _,e in reversed(pending(self.gw)): ingest(self.ledger,e)
        self.assertEqual(len(alerts(graph(load_events(self.ledger)))),1)
    def test_other_tenant_no_join(self):
        request(self.gw,'Account99');network_observation(self.gw,tenant='B');drain(self.gw,self.ledger)
        self.assertEqual(alerts(graph(load_events(self.ledger))),[])
    def test_old_event_no_join(self):
        request(self.gw,'Account99');network_observation(self.gw,at=time.time()-500);drain(self.gw,self.ledger)
        self.assertEqual(alerts(graph(load_events(self.ledger))),[])
    def test_no_signal_from_denial_alone(self):
        request(self.gw,'Account99');drain(self.gw,self.ledger)
        self.assertEqual(snapshot(self.ledger)['alerts'],[])
    def test_malformed_source(self):
        e=event('network','tr','blocked','egress_policy','external-demo')
        with self.assertRaises(ValueError): ingest(self.ledger,dict(e,source='gateway'))
    def test_snapshot(self):
        request(self.gw,'Account99');network_observation(self.gw);drain(self.gw,self.ledger)
        d=snapshot(self.ledger);self.assertEqual(len(d['events']),4);self.assertEqual(len(d['alerts']),1)
    def test_ontology_mapping(self):
        g=Graph().parse(ROOT/'ontology'/'sds-aidefense.ttl');self.assertEqual(len(g),53123)
        self.assertIn((S.OutboundTrafficFiltering,S.filters,S.OutboundNetworkTraffic),g)
        self.assertIn((S.AuthorizationEventThresholding,S.analyzes,S.Authorization),g)
    def test_incremental_projection(self):
        from .projection import Projection
        p=Projection(self.ledger)
        request(self.gw,'Account99');drain(self.gw,self.ledger)
        self.assertEqual(len(p.refresh()['alerts']),0)
        network_observation(self.gw);drain(self.gw,self.ledger)
        self.assertEqual(len(p.refresh()['alerts']),1)
        self.assertEqual(p.refresh(),snapshot(self.ledger))
        self.assertIn((S.OutboundTrafficFiltering,S.filters,S.OutboundNetworkTraffic),p.g)
    def test_expired_grant(self):
        with connect(self.gw) as c:c.execute('UPDATE grants SET expires=0')
        self.assertIsNone(request(self.gw,'Account42')[1])
if __name__=='__main__':unittest.main()
