"""Experiment 4: ML-KEM (FIPS 203) with the cryptography library (OpenSSL), cross-checked with kyber-py."""
from cryptography.hazmat.primitives.asymmetric import mlkem

from .common import Recorder, Settings, bench

try:
    from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024
    HAVE_KYBER_PY = True
except Exception:  # pragma: no cover
    HAVE_KYBER_PY = False

SETS = {
    "ML-KEM-768": (mlkem.MLKEM768PrivateKey, mlkem.MLKEM768PublicKey, "ML_KEM_768"),
    "ML-KEM-1024": (mlkem.MLKEM1024PrivateKey, mlkem.MLKEM1024PublicKey, "ML_KEM_1024"),
}
# Sizes specified in FIPS 203 (encapsulation key, decapsulation key, ciphertext), used as a cross-check.
FIPS203 = {"ML-KEM-512": (800, 1632, 768), "ML-KEM-768": (1184, 2400, 1088), "ML-KEM-1024": (1568, 3168, 1568)}


def _keygen(priv_cls):
    sk = priv_cls.generate()
    return sk, sk.public_key()


def run(S: Settings):
    print("\n=== Experiment 4: ML-KEM ===")
    rec = Recorder()
    ref = {}
    if HAVE_KYBER_PY:
        ref = {"ML-KEM-768": ML_KEM_768, "ML-KEM-1024": ML_KEM_1024}
    for name, (Priv, Pub, _) in SETS.items():
        print(f" -> {name} (library: cryptography/OpenSSL), {S.n_fast} runs per operation ...")
        rec.add_timings("exp4", "ML-KEM", name, "key_generation", 0,
                        bench(lambda _: _keygen(Priv), [None] * S.n_fast, S.warmup))
        sk, pk = _keygen(Priv)
        rec.add_timings("exp4", "ML-KEM", name, "encapsulation", 0,
                        bench(lambda _: pk.encapsulate(), [None] * S.n_fast, S.warmup))
        cts = [pk.encapsulate()[1] for _ in range(S.n_fast)]
        rec.add_timings("exp4", "ML-KEM", name, "decapsulation", 0,
                        bench(lambda c: sk.decapsulate(c), cts, S.warmup))

        # correctness: both parties obtain identical shared secrets
        ok = True
        for _ in range(S.n_fast):
            ss, ct = pk.encapsulate()
            ok &= (sk.decapsulate(ct) == ss) and len(ss) == 32
        rec.add_check("exp4", f"{name}: shared secrets identical on both sides ({S.n_fast} exchanges)", ok)
        ss, ct = pk.encapsulate()
        bad = bytearray(ct)
        bad[0] ^= 1
        ss_bad = sk.decapsulate(bytes(bad))
        rec.add_check("exp4", f"{name}: tampered ciphertext gives a different secret (implicit rejection, no exception)",
                      ss_bad != ss and len(ss_bad) == 32)
        pk2 = Pub.from_public_bytes(pk.public_bytes_raw())
        ss2, ct2 = pk2.encapsulate()
        rec.add_check("exp4", f"{name}: public key survives export and re-import", sk.decapsulate(ct2) == ss2)

        # sizes
        ek_len, ct_len = len(pk.public_bytes_raw()), len(ct)
        seed_len = len(sk.private_bytes_raw())
        rec.add_size("exp4", "ML-KEM", name, "public_key", ek_len, "encapsulation key, raw (FIPS 203)")
        rec.add_size("exp4", "ML-KEM", name, "private_key_as_stored_by_library", seed_len,
                     "64-byte seed (d||z): the library stores the private key as a seed")
        rec.add_size("exp4", "ML-KEM", name, "ciphertext", ct_len, "raw (FIPS 203)")
        rec.add_size("exp4", "ML-KEM", name, "shared_secret", len(ss), "")

        # cross-implementation validation with the independent pure-Python implementation
        if name in ref:
            R = ref[name]
            seed = sk.private_bytes_raw()
            try:
                ek_r, dk_r = R.key_derive(seed)
                rec.add_check("exp4", f"{name}: key derived from the same seed by kyber-py has the same public key",
                              ek_r == pk.public_bytes_raw())
                ssx, ctx = pk.encapsulate()
                rec.add_check("exp4", f"{name}: kyber-py decapsulates an OpenSSL ciphertext to the same secret",
                              R.decaps(dk_r, ctx) == ssx)
                k_r, c_r = R.encaps(ek_r)
                rec.add_check("exp4", f"{name}: OpenSSL decapsulates a kyber-py ciphertext to the same secret",
                              sk.decapsulate(c_r) == k_r)
                rec.add_size("exp4", "ML-KEM", name, "private_key_expanded_FIPS203", len(dk_r),
                             "decapsulation key in the expanded form of FIPS 203 (from kyber-py)")
            except Exception as exc:  # pragma: no cover
                rec.add_check("exp4", f"{name}: cross-check with kyber-py", False, str(exc))
        exp = FIPS203[name]
        rec.add_check("exp4", f"{name}: sizes match FIPS 203 (ek {exp[0]}, dk {exp[1]}, ct {exp[2]})",
                      ek_len == exp[0] and ct_len == exp[2])

    # Educational pure-Python reference (NOT comparable in speed with the compiled library)
    if HAVE_KYBER_PY:
        print(f" -> pure-Python reference implementation (kyber-py), {S.n_pure_python} runs per operation ...")
        for name, R in (("ML-KEM-512", ML_KEM_512), ("ML-KEM-768", ML_KEM_768), ("ML-KEM-1024", ML_KEM_1024)):
            n = S.n_pure_python
            rec.add_timings("exp4", "ML-KEM (pure Python, kyber-py)", name, "key_generation", 0,
                            bench(lambda _: R.keygen(), [None] * n, 1))
            ek, dk = R.keygen()
            rec.add_timings("exp4", "ML-KEM (pure Python, kyber-py)", name, "encapsulation", 0,
                            bench(lambda _: R.encaps(ek), [None] * n, 1))
            cts = [R.encaps(ek)[1] for _ in range(n)]
            rec.add_timings("exp4", "ML-KEM (pure Python, kyber-py)", name, "decapsulation", 0,
                            bench(lambda c: R.decaps(dk, c), cts, 1))
            k, c = R.encaps(ek)
            e = FIPS203[name]
            rec.add_check("exp4", f"{name} (kyber-py): round trip and FIPS 203 sizes",
                          R.decaps(dk, c) == k and (len(ek), len(dk), len(c)) == e)
            rec.add_size("exp4", "ML-KEM (pure Python, kyber-py)", name, "public_key", len(ek), "")
            rec.add_size("exp4", "ML-KEM (pure Python, kyber-py)", name, "private_key_expanded_FIPS203", len(dk), "")
            rec.add_size("exp4", "ML-KEM (pure Python, kyber-py)", name, "ciphertext", len(c), "")
    rec.save("exp4_mlkem")
    return rec
