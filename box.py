"""Lock / unlock a file with AES-256-GCM in 64 MB pieces (each its own nonce + tag).
Key: env BOX_KEY (hex) or the file named by env BOX_KEY_FILE.
  python box.py lock <src> <dst>
  python box.py unlock <src> <dst>
"""
import os
import secrets
import sys

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"CLR1"
CHUNK = 64 << 20


def key():
    k = os.environ.get("BOX_KEY") or open(os.environ["BOX_KEY_FILE"]).read()
    return bytes.fromhex(k.strip())


def lock(src, dst):
    a = AESGCM(key())
    with open(src, "rb") as f, open(dst, "wb") as o:
        o.write(MAGIC)
        while b := f.read(CHUNK):
            n = secrets.token_bytes(12)
            c = a.encrypt(n, b, None)
            o.write(n + len(c).to_bytes(8, "big") + c)


def unlock(src, dst):
    a = AESGCM(key())
    with open(src, "rb") as f, open(dst, "wb") as o:
        assert f.read(4) == MAGIC, "not a locked bundle"
        while n := f.read(12):
            ln = int.from_bytes(f.read(8), "big")
            o.write(a.decrypt(n, f.read(ln), None))


if __name__ == "__main__":
    mode, src, dst = sys.argv[1:4]
    {"lock": lock, "unlock": unlock}[mode](src, dst)
