"""Synthetic, local educational lab."""
assets=[('owned-A',3,False),('owned-B',2,True),('owned-C',1,False)]
review=sorted((a for a in assets if not a[2]),key=lambda a:-a[1])
assert [a[0] for a in review]==['owned-A','owned-C']
print('review queue:',review)
