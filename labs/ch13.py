"""Synthetic, local educational lab."""
def check(profile):
    return [k for k,expected in [('privileged',False),('root',False),
                                  ('egress_restricted',True)]
            if profile.get(k) is not expected]
assert not check(dict(privileged=False,root=False,egress_restricted=True))
assert check(dict(privileged=True,root=False))==['privileged','egress_restricted']
print('configuration fixtures passed')
