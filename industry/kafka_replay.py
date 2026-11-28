"""Optional loopback Kafka replay of synthetic observations, not a control path."""
import argparse, json, sqlite3
from pathlib import Path
from industry.workshop import graph_for
TOPIC='industry.evidence.v1'

def publish(path):
    from confluent_kafka import Producer
    p=Producer({'bootstrap.servers':'127.0.0.1:9092','enable.idempotence':True,'acks':'all','message.timeout.ms':10000})
    for line in path.read_text().splitlines():
        e=json.loads(line); result=[]
        if e.get('synthetic') is not True: raise ValueError('synthetic events only')
        p.produce(TOPIC,key=e['domain'],value=line,on_delivery=lambda err,msg:result.append(err))
        if p.flush(12) or result != [None]: raise RuntimeError('delivery not confirmed')

def consume(path):
    from confluent_kafka import Consumer
    c=Consumer({'bootstrap.servers':'127.0.0.1:9092','group.id':'industry-lab-v1','auto.offset.reset':'earliest','enable.auto.commit':False})
    db=sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, body TEXT NOT NULL)')
    def snapshot():
        g=graph_for(json.loads(row[0]) for row in db.execute('SELECT body FROM events'))
        g.serialize('industry-stream.tmp',format='turtle')
        Path('industry-stream.tmp').replace('industry-stream.ttl')
    c.subscribe([TOPIC])
    try:
        snapshot()
        while True:
            m=c.poll(1)
            if m is None: continue
            if m.error(): raise RuntimeError(str(m.error()))
            e=json.loads(m.value()); body=json.dumps(e,sort_keys=True)
            if e.get('synthetic') is not True: raise ValueError('synthetic events only')
            with db:
                previous=db.execute('SELECT body FROM events WHERE id=?',(e['event_id'],)).fetchone()
                if previous and previous[0]!=body: raise ValueError('conflicting event identity')
                db.execute('INSERT OR IGNORE INTO events VALUES (?,?)',(e['event_id'],body))
            snapshot()
            c.commit(message=m,asynchronous=False)
    finally:
        c.close(); db.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('mode',choices=['publish','consume']);p.add_argument('path',type=Path);a=p.parse_args()
    (publish if a.mode=='publish' else consume)(a.path)
