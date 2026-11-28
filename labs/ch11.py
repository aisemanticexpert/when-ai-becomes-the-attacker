"""Synthetic, local educational lab."""
approved = {'accounts-worker': 'digest-approved'}
events = [('accounts-worker','digest-approved'), ('accounts-worker','unknown')]
results = ['expected' if approved.get(name)==digest else 'review'
           for name,digest in events]
assert results == ['expected','review']
print(results)
