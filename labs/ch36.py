"""Synthetic, local educational lab."""
rate=2000; bytes_per_event=1000
print('GB/day:',rate*bytes_per_event*86400/1e9)
def valid(now,until): return now<until
assert valid(100,200) and not valid(200,200)
