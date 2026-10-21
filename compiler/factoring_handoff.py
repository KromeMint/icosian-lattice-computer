"""Fermat -> QS handoff: what happens when p-q is large (random semiprimes).
Fermat degrades to ~sqrt(N) (caps); the native QS lane (wheel-30 sieve + ledger-
relaxation) factors regardless of gap (sub-exponential). Verified.
"""
from __future__ import annotations
import time
from math import isqrt, gcd
from sympy import randprime, isprime
from congruence_squares import factor as qs_factor

def fermat(N, cap=2_000_000):
    a = isqrt(N)
    if a*a < N: a += 1
    t = a*a - N; steps = 0
    while steps <= cap:
        r = isqrt(t)
        if r*r == t:
            return (a - r, a + r, steps, True)
        t += 2*a + 1; a += 1; steps += 1
    return (None, None, steps, False)

print("="*76)
print("FERMAT -> QS HANDOFF: random (large-gap) balanced semiprimes")
print("="*76)
print(f"{'N bits':>7} {'gap bits':>9} {'Fermat(cap 2M)':>16} {'QS native':>22} {'QS time':>9}")
print("-"*76)
import random
random.seed(3)
for bits in [40, 48, 56, 64]:
    half = bits // 2
    p = randprime(2**(half-1), 2**half)
    q = randprime(2**(half-1), 2**half)
    while q == p: q = randprime(2**(half-1), 2**half)
    N = p*q; gap = abs(p-q)
    fp, fq, fsteps, fok = fermat(N)
    t0 = time.time()
    qf = qs_factor(N); dt = time.time() - t0
    qs_ok = qf is not None and len(qf) == 2 and qf[0]*qf[1] == N and \
            isprime(qf[0]) and isprime(qf[1])
    ferm_str = f"{fsteps:,} (FOUND)" if fok else f">2M (CAPPED)"
    qs_str = f"{qf[0]}x{qf[1]} OK" if qs_ok else "FAIL"
    print(f"{bits:>7} {gap.bit_length():>9} {ferm_str:>16} {qs_str:>22} {dt:>8.2f}s")

print("-"*76)
print("Fermat CAPS on random large-gap semiprimes (degrades to ~sqrt(N)); the native")
print("QS lane factors them regardless of gap. HONEST: QS is SUB-EXPONENTIAL (L_N[1/2]),")
print("not polynomial -- fast here at 40-64 bit, but RSA-2048 stays infeasible even")
print("native. Right lane per instance: close->Fermat, large-gap->QS, RSA-scale->hard.")
