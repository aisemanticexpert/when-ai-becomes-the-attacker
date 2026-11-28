# Correlate synthetic observations, not attacker instructions.
events = [
    {'trace':'r1', 'kind':'scope_denied'},
    {'trace':'r1', 'kind':'resource_not_called'},
    {'trace':'r2', 'kind':'scope_denied'},
]
for trace in sorted({e['trace'] for e in events}):
    kinds = {e['kind'] for e in events if e['trace']==trace}
    status = ('denial corroborated' if
              {'scope_denied','resource_not_called'} <= kinds
              else 'needs evidence')
    print(trace, status)
assert len(events) == 3
