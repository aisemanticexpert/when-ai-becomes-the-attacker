"""Optional real Kafka transport. Broker and client must be installed locally."""
import json, time
from .core import pending, mark_sent, ingest
TOPIC='defense.events.v1'

def relay(gateway, bootstrap='127.0.0.1:9092', once=False):
    from confluent_kafka import Producer
    producer=Producer({'bootstrap.servers':bootstrap,'enable.idempotence':True,
                       'acks':'all','message.timeout.ms':10000})
    while True:
        for id,e in pending(gateway):
            result=[]
            producer.produce(TOPIC, key=f"{e['tenant']}:{e['agent']}",
                value=json.dumps(e),on_delivery=lambda err,msg:result.append(err))
            left=producer.flush(12)
            if left or result != [None]: raise RuntimeError('delivery not confirmed; retry outbox')
            mark_sent(gateway,id)
        if once: return
        time.sleep(.4)

def consume(ledger, bootstrap='127.0.0.1:9092', group='semantic-defense-lab-v1'):
    from confluent_kafka import Consumer
    c=Consumer({'bootstrap.servers':bootstrap,'group.id':group,
                'auto.offset.reset':'earliest','enable.auto.commit':False,
                'enable.auto.offset.store':False})
    c.subscribe([TOPIC])
    try:
        while True:
            m=c.poll(1)
            if m is None: continue
            if m.error(): raise RuntimeError(str(m.error()))
            # On poison data stop without committing; operator must investigate.
            ingest(ledger,json.loads(m.value()))
            c.commit(message=m,asynchronous=False)
    finally:
        c.close()
