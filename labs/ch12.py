"""Synthetic, local educational lab."""
from defense_core import Accounts, Grant, Request, execute
from dataclasses import replace
store=Accounts(); g=Grant(); r=Request()
assert execute(r,g,store)['rows']==1
assert execute(replace(r,resource='Account99'),g,store)['rows']==0
assert store.calls==1
print('one authorized adapter call; denied request not executed')
