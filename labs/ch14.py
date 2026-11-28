"""Synthetic, local educational lab."""
from hashlib import sha256
from hmac import compare_digest
artifact=b'approved harmless fixture'
trusted=sha256(artifact).hexdigest()
verify=lambda data: compare_digest(sha256(data).hexdigest(),trusted)
assert verify(artifact) and not verify(artifact+b' changed')
print('digest mismatch detected')
