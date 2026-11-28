"""Synthetic, local educational lab."""
controls=[('synthetic-technique-A','tested'),('synthetic-technique-B','planned')]
covered={t for t,s in controls if s=='tested'}
assert len(covered)==1
print('tested coverage:',len(covered),'of',len(controls))
