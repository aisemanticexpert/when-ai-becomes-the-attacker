"""Synthetic, local educational lab."""
events=[('asset_inventory','observation'),('unverified_alert','review'),
        ('confirmed_scope_mismatch','violation')]
for event,classification in events:
    print(event,classification)
assert len({c for _,c in events})==3
