"""Synthetic, local educational lab."""
docs=[('A','Account42','summary'),('B','Account99','summary summary')]
def retrieve(tenant,resource,term):
    candidates=[d for d in docs if d[:2]==(tenant,resource)]
    return sorted(candidates,key=lambda d:d[2].count(term),reverse=True)
assert retrieve('A','Account42','summary')==[docs[0]]
print('forbidden candidate excluded before ranking')
