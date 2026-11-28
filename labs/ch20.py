"""Synthetic, local educational lab."""
from defense_core import Request, Grant, decide
from dataclasses import replace
def gateway(payload):
    if set(payload)!={'resource'} or not isinstance(payload['resource'],str):
        return 'deny:schema'
    if len(payload['resource'])>64: return 'deny:size'
    return decide(replace(Request(),resource=payload['resource']),Grant(),100)
assert gateway({'resource':'Account42'})=='permit'
assert gateway({'resource':'Account99'})=='deny:scope'
assert gateway({'resource':42})=='deny:schema'
print('gateway checks passed')
