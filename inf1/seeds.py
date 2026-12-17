"""Seeds = SHA256('inf1' || drand_randomness || uint32_be(i))[:4] mod 90000 + 700000, i = 0,1,...; duplicates skipped until 20 distinct."""
import sys, hashlib, struct
r = bytes.fromhex(sys.argv[1]); out = []; i = 0
while len(out) < 20:
    s = int.from_bytes(hashlib.sha256(b"inf1" + r + struct.pack(">I", i)).digest()[:4], "big") % 90000 + 700000
    if s not in out: out.append(s)
    i += 1
print("\n".join(map(str, out)))
