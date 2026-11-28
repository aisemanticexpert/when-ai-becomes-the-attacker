"""Export selected graph evidence into Cytoscape.js elements and Graphviz PDF.
The offline browser dashboard does not require JavaScript packages.
"""
import json,argparse,subprocess
from pathlib import Path
from .core import load_events,graph,alerts,E

def elements(events):
    nodes={}; edges=[]
    def node(id,label,kind):nodes[id]={'data':{'id':id,'label':label,'kind':kind}}
    def edge(a,b,label):edges.append({'data':{'id':f'e{len(edges)}','source':a,'target':b,'label':label}})
    for e in events:
        a=f"actor:{e['tenant']}:{e['agent']}"; b=f"asset:{e['tenant']}:{e['resource']}"; n='event-'+e['id']
        t=f"task:{e['tenant']}:{e['task']}"
        node(a,e['agent'],'actor');node(b,e['resource'],'asset');node(t,e['task'],'task')
        node(n,e['kind']+' / '+e['status'],'deny' if e['status'] in ('deny','blocked') else 'event')
        edge(a,n,'observed');edge(n,b,'target');edge(n,t,'task')
        if e['kind'] in ('decision','network'):
            control='AccessMediation' if e['kind']=='decision' else 'OutboundTrafficFiltering'
            node(control,control,'technique');edge(n,control,'maps to')
    for h in alerts(graph(events)):
        edge(h['denial'].split('#')[-1],h['network'].split('#')[-1],'correlated')
    return list(nodes.values())+edges

def main():
    p=argparse.ArgumentParser();p.add_argument('ledger');p.add_argument('--output',default='runtime/cytoscape-elements.json');a=p.parse_args()
    data=elements(load_events(a.ledger));Path(a.output).write_text(json.dumps(data,indent=2));print('Exported',len(data),'nodes and edges')
if __name__=='__main__':main()
