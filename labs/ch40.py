"""Synthetic, local educational lab."""
checks={'scope_tested':True,'resource_evidence':True,'production_load_test':False}
missing=[k for k,v in checks.items() if not v]
assert missing==['production_load_test']
print('release blockers:',missing)
