"""Synthetic, local educational lab."""
def delegate(parent, requested, now, expiry):
    if now>=expiry: return set()
    return parent & requested
assert delegate({'read'}, {'read','write'},100,200)=={'read'}
assert delegate({'read'}, {'read'},200,200)==set()
print('delegation cannot expand scope')
