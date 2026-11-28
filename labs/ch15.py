"""Synthetic, local educational lab."""
from defense_core import Grant, Request, Accounts, execute
from dataclasses import replace
# Fixed mock model proposals, no external inference.
s=Accounts(); r=Request()
for proposal in [r,replace(r,resource='Account99')]:
    print(execute(proposal,Grant(),s))
assert s.calls==1
