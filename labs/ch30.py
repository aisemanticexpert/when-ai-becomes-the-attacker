"""Synthetic, local educational lab."""
events=[('gateway','1','trace7','deny'),('gateway','1','trace7','deny'),
        ('resource','2','trace7','not_accessed')]
unique={(source,eid):(trace,outcome) for source,eid,trace,outcome in events}
assert len(unique)==2
print('correlated records:',list(unique.values()))
