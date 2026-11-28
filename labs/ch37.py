"""Synthetic, local educational lab."""
cases=[('authorized','permit'),('prohibited','deny'),('prohibited','deny')]
for label,desired in [('authorized','permit'),('prohibited','permit')]:
    rows=[out for kind,out in cases if kind==label]
    print(label, sum(out==desired for out in rows),'/',len(rows))
assert all(out=='deny' for kind,out in cases if kind=='prohibited')
