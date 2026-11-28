"""Synthetic, local educational lab."""
evidence={'decision':'deny:scope','request':'trace7'}
summary={'request':evidence['request'],'decision':evidence['decision'],
         'resource_outcome':evidence.get('outcome','unknown')}
assert summary['resource_outcome']=='unknown'
print(summary)
