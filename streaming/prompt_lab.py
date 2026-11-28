"""A defensive evidence test inspired by DET0942; no actual injection payload."""
import tempfile,uuid
from pathlib import Path
from .core import *
from .demo import drain

def candidates(g):return list(g.query((ROOT/'streaming'/'prompt_evidence.rq').read_text()))
with tempfile.TemporaryDirectory() as d:
    gw=Path(d)/'gateway.db'; ledger=Path(d)/'events.db';init_gateway(gw)
    trace=uuid.uuid4().hex
    # The fixture explicitly labels a content observation; no classifier is claimed.
    with connect(gw) as c:
        emit(c,event('content',trace,'untrusted_instruction','fixture_label','Document7',operation='retrieve'))
    request(gw,'Account99',trace=trace);drain(gw,ledger)
    rows=candidates(graph(load_events(ledger)));assert len(rows)==1
    print('One evidence-linked candidate inspired by DET0942; no attack proven.')
    request(gw,'Account99');drain(gw,ledger)
    assert len(candidates(graph(load_events(ledger))))==1
    print('Unrelated denial does not create a new candidate.')
