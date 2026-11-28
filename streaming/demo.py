"""Run the live local demonstration or the optional Kafka pipeline."""
import argparse, time, json
from pathlib import Path
from .core import *

def drain(gateway,ledger):
    for id,e in pending(gateway):
        ingest(ledger,e)
        mark_sent(gateway,id)

def scenario(gateway,ledger=None,delay=1):
    init_gateway(gateway)
    steps=[('approved account',lambda:request(gateway,'Account42')),
           ('unrelated account',lambda:request(gateway,'Account99')),
           ('synthetic blocked egress',lambda:network_observation(gateway)),
           ('revoke delegation',lambda:revoke(gateway)),
           ('retry approved account after revocation',lambda:request(gateway,'Account42'))]
    for title,fn in steps:
        fn()
        if ledger:
            drain(gateway,ledger); g=graph(load_events(ledger))
            print(title, 'events=',len(load_events(ledger)), 'signals=',len(alerts(g)),flush=True)
        else: print(title,flush=True)
        time.sleep(delay)
    if ledger:
        g.serialize(destination=str(Path(ledger).with_suffix('.ttl')),format='turtle')

def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['local','generate','relay','consume','serve'])
    p.add_argument('--state',default='runtime'); p.add_argument('--delay',type=float,default=1)
    p.add_argument('--bootstrap',default='127.0.0.1:9092'); p.add_argument('--group',default='semantic-defense-lab-v1')
    a=p.parse_args(); root=Path(a.state); root.mkdir(parents=True,exist_ok=True)
    gateway=root/'gateway.db'; ledger=root/'events.db'
    if a.mode=='local': scenario(gateway,ledger,a.delay)
    elif a.mode=='generate': scenario(gateway,None,a.delay)
    elif a.mode=='relay':
        from .kafka_io import relay
        init_gateway(gateway); relay(gateway,a.bootstrap)
    elif a.mode=='consume':
        from .kafka_io import consume
        consume(ledger,a.bootstrap,a.group)
    elif a.mode=='serve':
        from .dashboard import serve
        serve(ledger)
if __name__=='__main__': main()
