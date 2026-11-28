# Illustrative ordinal prioritization, not a probability.
assets = [
    ('accounts-db', 5, 4), ('public-site', 2, 3),
    ('backup-vault', 5, 2), ('agent-runtime', 4, 4),
]
ranked = sorted(assets, key=lambda a: a[1]*a[2], reverse=True)
for name, impact, exposure in ranked:
    print(name, impact*exposure)
assert ranked[0][0] == 'accounts-db'
