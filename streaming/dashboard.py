"""Read-only loopback dashboard; snapshots rebuild from the durable ledger."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from .core import load_events,graph,alerts
from pathlib import Path

def snapshot(ledger):
    events=load_events(ledger); g=graph(events)
    return {'events':events,'alerts':alerts(g),'triples':len(g)}

def serve(ledger):
    from .projection import Projection
    projection=Projection(ledger)
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path=='/':
                body=Path(__file__).with_name('dashboard.html').read_bytes(); kind='text/html; charset=utf-8'
            elif self.path=='/snapshot':
                body=json.dumps(projection.refresh()).encode(); kind='application/json'
            else: self.send_error(404); return
            self.send_response(200); self.send_header('Content-Type',kind)
            self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body)))
            self.end_headers(); self.wfile.write(body)
    print('Read-only lab dashboard: http://127.0.0.1:8765',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
