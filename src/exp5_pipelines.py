"""Experiment 5: complete key-establishment pipelines followed by AES-256-GCM.

  RSA pipeline    : receiver key pair -> sender encrypts a random 32-byte secret with RSA-OAEP
                    -> receiver decrypts -> both derive a session key with HKDF-SHA256 -> AES-256-GCM
  ML-KEM pipeline : receiver key pair -> sender encapsulates -> receiver decapsulates
                    -> both derive a session key with HKDF-SHA256 -> AES-256-GCM

Scenarios: 'ephemeral' (a fresh key pair for every session) and 'static' (one long-lived key pair).
The two pipelines are run alternately inside the same loop so that any drift in machine load affects both equally.
"""
import os
import time

import pandas as pd
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import mlkem, padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from .common import MSG_SIZES, RESULTS, Recorder, Settings

pc = time.perf_counter_ns
OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
INFO = b"mca-project pipeline session key"


def hkdf(secret: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=INFO).derive(secret)


class RSAPipeline:
    name = "RSA-2048 + AES-256-GCM"

    def keygen(self):
        sk = rsa.generate_private_key(65537, 2048)
        return sk, sk.public_key()

    def send(self, pk):
        secret = os.urandom(32)
        return secret, pk.encrypt(secret, OAEP)

    def recv(self, sk, ct):
        return sk.decrypt(ct, OAEP)

    def pk_bytes(self, pk):
        return len(pk.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo))


class MLKEMPipeline:
    name = "ML-KEM-768 + AES-256-GCM"

    def keygen(self):
        sk = mlkem.MLKEM768PrivateKey.generate()
        return sk, sk.public_key()

    def send(self, pk):
        ss, ct = pk.encapsulate()
        return ss, ct

    def recv(self, sk, ct):
        return sk.decapsulate(ct)

    def pk_bytes(self, pk):
        return len(pk.public_bytes_raw())


def one_session(p, msg, static_keys):
    """Run one complete session; return (stage times in ns, ok, kem_ciphertext_bytes)."""
    t0 = pc()
    sk, pk = static_keys if static_keys else p.keygen()
    t1 = pc()
    secret_s, ct = p.send(pk)
    t2 = pc()
    secret_r = p.recv(sk, ct)
    t3 = pc()
    key_s = hkdf(secret_s)
    t4 = pc()
    key_r = hkdf(secret_r)
    t5 = pc()
    nonce = os.urandom(12)
    c = AESGCM(key_s).encrypt(nonce, msg, None)
    t6 = pc()
    m = AESGCM(key_r).decrypt(nonce, c, None)
    t7 = pc()
    ok = (m == msg) and (key_s == key_r)
    keygen_ns = 0 if static_keys else (t1 - t0)
    stages = (keygen_ns, t2 - t1, t3 - t2, t4 - t3, t5 - t4, t6 - t5, t7 - t6)
    total = (t7 - t0) if not static_keys else (t7 - t1)
    return stages, total, ok, len(ct)


def run(S: Settings):
    print("\n=== Experiment 5: key-establishment pipelines (RSA vs ML-KEM) + AES-256-GCM ===")
    rec = Recorder()
    pipes = [RSAPipeline(), MLKEMPipeline()]
    rows = []
    failures = 0
    for scenario in ("static", "ephemeral"):
        static = {p.name: p.keygen() for p in pipes} if scenario == "static" else None
        for size in MSG_SIZES:
            msg = os.urandom(size)
            print(f" -> scenario={scenario:<9} message={size:>8} bytes ({S.n_pipeline} runs per pipeline) ...")
            for i in range(S.warmup // 5 + 1):                       # discarded warm-up sessions
                for p in pipes:
                    one_session(p, msg, static[p.name] if static else None)
            for run_no in range(1, S.n_pipeline + 1):
                order = pipes if run_no % 2 else pipes[::-1]          # alternate which pipeline goes first
                for p in order:
                    st, total, ok, ctlen = one_session(p, msg, static[p.name] if static else None)
                    failures += (not ok)
                    rows.append((p.name, scenario, size, run_no) + st + (total, ctlen))
    cols = ["pipeline", "scenario", "message_bytes", "run", "t_keygen_ns", "t_kem_send_ns", "t_kem_recv_ns",
            "t_hkdf_send_ns", "t_hkdf_recv_ns", "t_aes_enc_ns", "t_aes_dec_ns", "t_total_ns", "kem_ct_bytes"]
    pd.DataFrame(rows, columns=cols).to_csv(RESULTS / "exp5_pipelines.csv", index=False)

    rec.add_check("exp5", f"all sessions: decrypted message identical and both session keys equal ({len(rows)} sessions)",
                  failures == 0)
    for p in pipes:
        sk, pk = p.keygen()
        _, ct = p.send(pk)
        pkb = p.pk_bytes(pk)
        rec.add_size("exp5", p.name, "", "public_key_sent_per_session_if_ephemeral", pkb, "")
        rec.add_size("exp5", p.name, "", "key_establishment_ciphertext", len(ct), "")
        rec.add_size("exp5", p.name, "", "bytes_exchanged_ephemeral", pkb + len(ct) + 12 + 16,
                     "public key + KEM ciphertext + 12-byte nonce + 16-byte GCM tag")
        rec.add_size("exp5", p.name, "", "bytes_exchanged_static", len(ct) + 12 + 16,
                     "KEM ciphertext + nonce + tag (public key already distributed)")
    rec.save("exp5_pipelines")
    return rec
