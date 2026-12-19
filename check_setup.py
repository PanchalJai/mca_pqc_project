"""Quick check that the environment is ready. Run:  python check_setup.py"""
import platform, sys, time

print("Python      :", sys.version.split()[0], platform.python_implementation())
print("System      :", platform.system(), platform.release(), platform.machine())
ok = True
try:
    import cryptography, numpy, pandas, matplotlib, psutil
    print("cryptography:", cryptography.__version__, "| numpy", numpy.__version__, "| pandas", pandas.__version__,
          "| matplotlib", matplotlib.__version__, "| psutil", psutil.__version__)
except Exception as e:
    print("MISSING PACKAGE:", e); ok = False
try:
    from cryptography.hazmat.primitives.asymmetric import mlkem
    sk = mlkem.MLKEM768PrivateKey.generate(); ss, ct = sk.public_key().encapsulate()
    assert sk.decapsulate(ct) == ss
    print("ML-KEM-768  : OK (cryptography/OpenSSL), public key", len(sk.public_key().public_bytes_raw()), "bytes, ciphertext", len(ct), "bytes")
except Exception as e:
    print("ML-KEM in cryptography NOT available:", repr(e)); ok = False
try:
    from kyber_py.ml_kem import ML_KEM_768
    ek, dk = ML_KEM_768.keygen(); k, c = ML_KEM_768.encaps(ek); assert ML_KEM_768.decaps(dk, c) == k
    print("kyber-py    : OK (pure Python reference)")
except Exception as e:
    print("kyber-py not available (optional cross-checks will be skipped):", repr(e))
try:
    from cryptography.hazmat.primitives.asymmetric import rsa
    t = time.perf_counter(); rsa.generate_private_key(65537, 2048); print(f"RSA-2048 keygen sample: {1000*(time.perf_counter()-t):.0f} ms")
except Exception as e:
    print("RSA test failed:", repr(e)); ok = False
print("\nSETUP OK" if ok else "\nSETUP INCOMPLETE - see messages above")
