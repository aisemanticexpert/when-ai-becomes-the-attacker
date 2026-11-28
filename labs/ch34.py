"""Synthetic, local educational lab."""
from defense_core import Accounts, Request, Grant, execute
from dataclasses import replace
scope={'Account42','Account99'}; store=Accounts()
for target,expected in [('Account42',1),('Account99',0)]:
    assert target in scope
    result=execute(replace(Request(),resource=target),Grant(),store)
    assert result['rows']==expected
assert store.calls==1
print('scoped regression passed')
