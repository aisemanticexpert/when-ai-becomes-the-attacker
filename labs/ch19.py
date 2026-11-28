"""Synthetic, local educational lab."""
from defense_core import Request, Grant, decide
from dataclasses import replace
registry={'read_account':{'resource'}}
def call(tool,args):
    if tool not in registry or set(args)!=registry[tool]: return 'deny:tool'
    return decide(replace(Request(),resource=args['resource']),Grant(),100)
assert call('read_account',{'resource':'Account42'})=='permit'
assert call('read_account',{'resource':'Account99'})=='deny:scope'
assert call('unknown',{})=='deny:tool'
print('mock registry checks passed')
