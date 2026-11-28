"""Synthetic, local educational lab."""
from defense_core import Grant, Request, decide
from dataclasses import replace
g = Grant(); r = Request()
assert decide(r,g,100) == 'permit'
assert decide(replace(r,tenant='B'),g,100) == 'deny:scope'
assert decide(r,replace(g,revoked=True),100).startswith('deny')
assert decide(r,g,200).startswith('deny')
print('four authority checks passed')
