"""Seeds = SHA256('inf1' || drand_randomness_hex || uint32_be(i))[:4] mod 90000 + 700000, i = 0..19."""
import sys, hashlib, struct
r = sys.argv[1]
print("\n".join(str(int.from_bytes(hashlib.sha256(b"inf1" + bytes.fromhex(r) + struct.pack(">I", i)).digest()[:4], "big") % 90000 + 700000) for i in range(20)))
