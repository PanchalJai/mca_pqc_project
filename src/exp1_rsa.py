"""Experiment 1: RSA-OAEP key generation, encryption and decryption (cryptography library)."""
import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from .common import Recorder, Settings, bench

OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
E = 65537


def run(S: Settings):
    print("\n=== Experiment 1: RSA-OAEP ===")
    rec = Recorder()
    sets = [(2048, S.n_rsa2048_keygen)]
    if S.include_rsa3072:
        sets.append((3072, S.n_rsa3072_keygen))
    for bits, n_keygen in sets:
        label = f"RSA-{bits}"
        print(f" -> {label}: key generation ({n_keygen} runs) ...")
        t = bench(lambda _: rsa.generate_private_key(E, bits), [None] * n_keygen, S.warmup_keygen)
        rec.add_timings("exp1", "RSA-OAEP", label, "key_generation", 0, t)

        key = rsa.generate_private_key(E, bits)
        pub = key.public_key()
        msgs = [os.urandom(32) for _ in range(S.n_fast)]      # 32-byte secrets, as used in the pipelines
        cts = [pub.encrypt(m, OAEP) for m in msgs]
        print(f" -> {label}: encryption / decryption ({S.n_fast} runs each) ...")
        rec.add_timings("exp1", "RSA-OAEP", label, "encryption", 32,
                        bench(lambda m: pub.encrypt(m, OAEP), msgs, S.warmup))
        rec.add_timings("exp1", "RSA-OAEP", label, "decryption", 32,
                        bench(lambda c: key.decrypt(c, OAEP), cts, S.warmup))

        # correctness checks
        ok = all(key.decrypt(c, OAEP) == m for c, m in zip(cts, msgs))
        rec.add_check("exp1", f"{label} OAEP round trip ({len(msgs)} random 32-byte messages)", ok)
        max_len = bits // 8 - 2 * 32 - 2                         # k - 2*hLen - 2 for SHA-256
        okmax = key.decrypt(pub.encrypt(b"A" * max_len, OAEP), OAEP) == b"A" * max_len
        try:
            pub.encrypt(b"A" * (max_len + 1), OAEP)
            toolong = False
        except ValueError:
            toolong = True
        rec.add_check("exp1", f"{label} maximum OAEP plaintext = {max_len} bytes accepted, {max_len + 1} rejected",
                      okmax and toolong)
        wrong = rsa.generate_private_key(E, bits)
        try:
            wrong.decrypt(cts[0], OAEP)
            rejected = False
        except ValueError:
            rejected = True
        rec.add_check("exp1", f"{label} decryption with the wrong private key is rejected", rejected)

        # sizes (serialization defined in Chapter 3, Section 3.4)
        pub_der = pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
        prv_der = key.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
                                    serialization.NoEncryption())
        rec.add_size("exp1", "RSA-OAEP", label, "public_key", len(pub_der), "DER SubjectPublicKeyInfo")
        rec.add_size("exp1", "RSA-OAEP", label, "private_key", len(prv_der), "DER PKCS#8, unencrypted")
        rec.add_size("exp1", "RSA-OAEP", label, "ciphertext", len(cts[0]), "OAEP output = modulus length")
    rec.save("exp1_rsa")
    return rec
