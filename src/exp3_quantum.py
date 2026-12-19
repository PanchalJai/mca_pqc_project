"""Experiment 3: educational demonstrations of Shor's and Grover's algorithms.

IMPORTANT: these are classical state-vector SIMULATIONS on toy inputs. They illustrate the mathematics.
They do NOT break real RSA or AES keys and they say nothing about the cost of attacking real keys.
"""
import math
from fractions import Fraction

import numpy as np
import pandas as pd

from .common import RESULTS, Settings


# ------------------------------------------------------------------ Shor (order finding, simulated)
def true_order(a, N):
    r, x = 1, a % N
    while x != 1:
        x = (x * a) % N
        r += 1
    return r


def recover_period(c, Q, a, N):
    """Classical post-processing: continued fractions on c/Q, then check small multiples."""
    if c == 0:
        return None
    d = Fraction(c, Q).limit_denominator(N).denominator
    for k in range(1, 6):
        r = d * k
        if r < N and pow(a, r, N) == 1:
            return r
    return None


def shor_trial(N, a, rng):
    n = N.bit_length()
    t = 2 * n                       # counting-register qubits (standard choice)
    Q = 2 ** t
    f = np.empty(Q, dtype=np.int64)  # f(x) = a^x mod N, the "modular exponentiation" register
    cur = 1
    for i in range(Q):
        f[i] = cur
        cur = (cur * a) % N
    ys, counts = np.unique(f, return_counts=True)
    y = rng.choice(ys, p=counts / Q)                 # measuring the second register (Born rule)
    ind = (f == y).astype(np.float64)
    amp = np.fft.fft(ind) / math.sqrt(Q * ind.sum())  # quantum Fourier transform of the collapsed state
    prob = np.abs(amp) ** 2
    prob /= prob.sum()
    c = int(rng.choice(Q, p=prob))                   # measuring the counting register
    r = recover_period(c, Q, a, N)
    factors = None
    if r is not None and r % 2 == 0:
        x = pow(a, r // 2, N)
        if x != N - 1:
            p, q = math.gcd(x - 1, N), math.gcd(x + 1, N)
            for g in (p, q):
                if 1 < g < N:
                    factors = (g, N // g)
                    break
    return t, r, factors


def run_shor(S: Settings):
    print(" -> Shor order-finding simulation ...")
    rng = np.random.default_rng(S.seed)
    rows = []
    for N, a in [(15, 7), (21, 2), (35, 3), (77, 2), (91, 2), (143, 2), (221, 2)]:
        r_true = true_order(a, N)
        ok_r = ok_f = 0
        ex = None
        for _ in range(S.n_shor_trials):
            t, r, fac = shor_trial(N, a, rng)
            ok_r += (r == r_true)
            if fac:
                ok_f += 1
                ex = ex or fac
        rows.append(dict(N=N, a=a, true_order=r_true, counting_qubits=t, work_qubits=N.bit_length(),
                         trials=S.n_shor_trials, order_found_rate=ok_r / S.n_shor_trials,
                         factor_success_rate=ok_f / S.n_shor_trials, example_factors=str(ex)))
        print(f"    N={N:<4} a={a:<2} order={r_true:<3} order found {ok_r}/{S.n_shor_trials}, factored {ok_f}/{S.n_shor_trials}, e.g. {ex}")
    pd.DataFrame(rows).to_csv(RESULTS / "exp3_shor.csv", index=False)


# ------------------------------------------------------------------ Grover (state-vector simulation)
def grover_success(n, k, marked=None):
    N = 2 ** n
    marked = N // 3 if marked is None else marked
    psi = np.full(N, 1 / math.sqrt(N))
    for _ in range(k):
        psi[marked] *= -1                  # oracle: flip the sign of the marked item
        psi = 2 * psi.mean() - psi         # diffusion: inversion about the mean
    return float(psi[marked] ** 2)


def run_grover(S: Settings):
    print(" -> Grover search simulation ...")
    rows = []
    for n in range(2, 17):
        N = 2 ** n
        k = int(math.floor(math.pi / 4 * math.sqrt(N)))
        rows.append(dict(qubits=n, N=N, grover_iterations=k, success_probability=grover_success(n, k),
                         classical_expected_queries=(N + 1) / 2))
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "exp3_grover.csv", index=False)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    n = 8
    curve = [dict(qubits=n, iterations=k, success_probability=grover_success(n, k)) for k in range(0, 31)]
    pd.DataFrame(curve).to_csv(RESULTS / "exp3_grover_curve.csv", index=False)


def run_theory():
    """Theoretical (not simulated) search cost for AES key sizes: exhaustive search vs Grover."""
    rows = []
    for bits in (128, 192, 256):
        rows.append(dict(key_bits=bits, classical_log2_trials=bits,
                         grover_log2_iterations=round(bits / 2 + math.log2(math.pi / 4), 2),
                         note="theoretical: iterations only, excludes the cost of the AES circuit per iteration"))
    pd.DataFrame(rows).to_csv(RESULTS / "exp3_theory.csv", index=False)


def run(S: Settings):
    print("\n=== Experiment 3: Quantum threat demonstrations (classical simulations, toy sizes) ===")
    run_shor(S)
    run_grover(S)
    run_theory()
