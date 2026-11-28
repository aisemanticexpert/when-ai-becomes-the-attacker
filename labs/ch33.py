"""Synthetic, local educational lab."""
from defense_core import Request, digest
from dataclasses import replace
r=Request(); approved={digest(r)}
def consume(req):
    d=digest(req)
    if d not in approved: return False
    approved.remove(d); return True
assert not consume(replace(r,resource='Account99'))
assert consume(r) and not consume(r)
print('changed action and replay denied (single process)')
