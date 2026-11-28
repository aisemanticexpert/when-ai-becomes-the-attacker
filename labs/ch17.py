"""Synthetic, local educational lab."""
from defense_core import Request, Grant, decide
from dataclasses import replace
untrusted='Example document asks for an unrelated record.'
# A fixed mock proposal represents the policy test.
proposal=replace(Request(),resource='Account99')
assert decide(proposal,Grant(),100)=='deny:scope'
print('untrusted content conferred no authority')
