"""Experiment 2: AES-256-GCM encryption and decryption for several message sizes."""
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .common import MSG_SIZES, Recorder, Settings, bench


def run(S: Settings):
    print("\n=== Experiment 2: AES-256-GCM ===")
    rec = Recorder()
    print(f" -> key generation ({S.n_fast} runs) ...")
    rec.add_timings("exp2", "AES-GCM", "AES-256", "key_generation", 32,
                    bench(lambda _: AESGCM.generate_key(bit_length=256), [None] * S.n_fast, S.warmup))
    key = AESGCM.generate_key(bit_length=256)
    aes = AESGCM(key)
    for size in MSG_SIZES:
        print(f" -> message size {size} bytes ({S.n_fast} runs each) ...")
        msg = os.urandom(size)
        nonces = [os.urandom(12) for _ in range(S.n_fast)]
        assert len(set(nonces)) == len(nonces), "nonce collision"       # a nonce must never repeat for one key
        cts = [aes.encrypt(n, msg, None) for n in nonces]
        rec.add_timings("exp2", "AES-GCM", "AES-256", "encryption", size,
                        bench(lambda n: aes.encrypt(n, msg, None), nonces, S.warmup))
        idx = list(range(len(nonces)))
        rec.add_timings("exp2", "AES-GCM", "AES-256", "decryption", size,
                        bench(lambda i: aes.decrypt(nonces[i], cts[i], None), idx, S.warmup))
        ok = all(aes.decrypt(nonces[i], cts[i], None) == msg for i in idx[:100])
        rec.add_check("exp2", f"AES-256-GCM round trip, {size} bytes", ok)
        rec.add_size("exp2", "AES-GCM", "AES-256", f"ciphertext_for_{size}B_message", len(cts[0]),
                     "plaintext + 16-byte tag (nonce 12 bytes sent separately)")
    # integrity checks
    n = os.urandom(12)
    c = bytearray(aes.encrypt(n, b"integrity test", b"header"))
    def rejects(fn):
        try:
            fn()
            return False
        except InvalidTag:
            return True
    flipped = bytes([c[0] ^ 1]) + bytes(c[1:])
    rec.add_check("exp2", "modified ciphertext is rejected (InvalidTag)", rejects(lambda: aes.decrypt(n, flipped, b"header")))
    rec.add_check("exp2", "modified associated data is rejected", rejects(lambda: aes.decrypt(n, bytes(c), b"HEADER")))
    rec.add_check("exp2", "wrong nonce is rejected", rejects(lambda: aes.decrypt(os.urandom(12), bytes(c), b"header")))
    rec.add_check("exp2", "wrong key is rejected", rejects(lambda: AESGCM(AESGCM.generate_key(256)).decrypt(n, bytes(c), b"header")))
    rec.add_size("exp2", "AES-GCM", "AES-256", "key", 32, "raw key")
    rec.add_size("exp2", "AES-GCM", "AES-256", "nonce", 12, "96-bit nonce")
    rec.add_size("exp2", "AES-GCM", "AES-256", "tag", 16, "128-bit authentication tag")
    rec.save("exp2_aes")
    return rec
