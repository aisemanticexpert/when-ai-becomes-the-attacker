# HMAC authenticates bytes using a shared secret.
import hmac
import secrets
from hashlib import sha256

key = secrets.token_bytes(32)
original = b'account=42;status=reviewed'
tag = hmac.new(key, original, sha256).digest()

def verify(message, supplied_tag):
    expected = hmac.new(key, message, sha256).digest()
    return hmac.compare_digest(expected, supplied_tag)

assert verify(original, tag)
assert not verify(b'account=99;status=reviewed', tag)
print('Original accepted; modified message rejected')
