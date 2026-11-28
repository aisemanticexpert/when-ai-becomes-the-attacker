import unittest
from enterprise.lab import Workshop, APPROVED, ALTERED, artifact_gate, run
class EnterpriseTest(unittest.TestCase):
    def test_manifest(self):
        self.assertTrue(artifact_gate(APPROVED)); self.assertFalse(artifact_gate(ALTERED))
    def test_cross_tenant(self):
        w=Workshop()
        try:
            self.assertEqual(w.request('saas-agent','other-tenant','Ticket42','read'),'deny')
            self.assertEqual(w.db.execute('SELECT count(*) FROM audit').fetchone()[0],0)
        finally: w.close()
    def test_read_not_write(self):
        w=Workshop()
        try:
            self.assertEqual(w.request('bank-agent','bank-a','Account42','release_payment'),'deny')
            self.assertEqual(len(w.review()),1)
        finally: w.close()
    def test_end_to_end(self):
        result=run(); self.assertEqual(result['events'],17); self.assertEqual(len(result['denied']),11)
if __name__ == '__main__': unittest.main()
