# A local, synthetic scope manifest; no scanning or network calls.
from datetime import datetime, timezone
scope = {'assets': {'lab-api'}, 'actions': {'review_config'},
         'expires': '2099-01-01T00:00:00+00:00'}

def authorized(asset, action, now):
    expiry = datetime.fromisoformat(scope['expires'])
    return asset in scope['assets'] and action in scope['actions'] and now < expiry

now = datetime(2026, 11, 28, tzinfo=timezone.utc)
assert authorized('lab-api', 'review_config', now)
assert not authorized('prod-api', 'review_config', now)
assert not authorized('lab-api', 'change_config', now)
print('Authorized scope checks passed')
