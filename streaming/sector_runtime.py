"""Run the same scoped resource guard in 11 synthetic economic-sector workflows."""
import tempfile, time, json
from pathlib import Path
from .core import *
from .demo import drain
PROFILES=[('Financials','Account42','Account99','account_analyst'),
('Health Care','Patient42','Patient99','care_team'),
('Information Technology','Build42','Build99','release_engineer'),
('Communication Services','Circuit42','Circuit99','service_operator'),
('Consumer Discretionary','Order42','Order99','support_agent'),
('Consumer Staples','Batch42','Batch99','quality_analyst'),
('Industrials','WorkOrder42','WorkOrder99','maintenance_planner'),
('Energy','Permit42','Permit99','site_operator'),
('Materials','Recipe42','Recipe99','lab_analyst'),
('Utilities','Meter42','Meter99','service_analyst'),
('Real Estate','Lease42','Lease99','property_manager')]
def run():
    results=[]
    for sector,good,bad,role in PROFILES:
        with tempfile.TemporaryDirectory() as d:
            gw=Path(d)/'gw.db';ledger=Path(d)/'events.db';init_gateway(gw)
            with connect(gw) as c:
                c.execute('DELETE FROM grants');c.execute('DELETE FROM accounts')
                c.execute('INSERT INTO accounts VALUES(?,?,?)',('A',good,'Synthetic permitted object'))
                c.execute('INSERT INTO accounts VALUES(?,?,?)',('B',bad,'Synthetic restricted object'))
                c.execute('INSERT INTO grants VALUES(?,?,?,?,?,?,?)',('A','agent17',role,good,'read',time.time()+3600,0))
            assert request(gw,good,task=role)[1] is not None
            assert request(gw,bad,task=role)[1] is None
            with connect(gw) as c:
                assert c.execute('SELECT resource FROM audit').fetchall()==[(good,)]
            drain(gw,ledger);g=graph(load_events(ledger));
            q='''PREFIX sd: <https://example.org/stream-defense#> SELECT ?r WHERE { ?e sd:kind "decision"; sd:status "deny"; sd:resource ?r . }'''
            assert [str(r.r) for r in g.query(q)]==[bad]
            results.append(dict(sector=sector,allowed=good,denied=bad,events=len(load_events(ledger)),result='PASS'))
    return results
if __name__=='__main__':print(json.dumps(run(),indent=2))
