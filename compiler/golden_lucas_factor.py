"""Framework-native factoring: the GOLDEN RING's own Lucas recurrence (p+1 method).

Not Fermat. The golden element phi has order dividing p-(5|p) in Z[phi]/p (the
Fibonacci entry-point law). If that order is SMOOTH, iterating the native golden
Lucas recurrence  V_n = phi^n + psi^n  (V_{2k}=V_k^2-2, V_{2k+1}=V_k V_{k+1}-P)
to a smooth exponent M, then gcd(V_M - 2, N), exposes p. This is Williams' p+1
in the framework's own arithmetic -- a DIFFERENT door than Fermat (exploits p+-1
smoothness, not close primes).
"""
from __future__ import annotations
from math import gcd
from sympy import isprime, nextprime, primerange, factorint

def lucas_V(P, M, N):
    """V_M mod N for the Lucas sequence V_0=2,V_1=P, V_{n+1}=P V_n - V_{n-1} (Q=1)."""
    v0, v1 = 2 % N, P % N
    for bit in bin(M)[2:]:
        if bit == '0':
            v1 = (v0*v1 - P) % N
            v0 = (v0*v0 - 2) % N
        else:
            v0 = (v0*v1 - P) % N
            v1 = (v1*v1 - 2) % N
    return v0

def pplus1(N, B=100000):
    """Golden-Lucas p+1 factoring: smooth exponent M = prod p_i^e (p_i^e<=B)."""
    # build smooth exponent
    M = 1
    for pr in primerange(2, B):
        pe = pr
        while pe*pr <= B:
            pe *= pr
        M *= pe
    for P in (3, 5, 7, 9, 11):                 # try a few Lucas seeds
        v = lucas_V(P, M, N)
        g = gcd(v - 2, N)
        if 1 < g < N:
            return g, N // g, P
    return None

def build_pplus1_smooth_semiprime(pbits=40, B=2000):
    """p with p+1 B-smooth, q a random FAR prime (so Fermat is useless)."""
    # p+1 = product of small primes (+ powers) near 2^pbits, p prime
    import random; random.seed(7)
    while True:
        S = 2
        while S.bit_length() < pbits:
            S *= random.choice(list(primerange(2, B)))
        p = S - 1
        if isprime(p):
            break
    q = nextprime(p * 3 + 1234567)              # far away, unrelated
    return p*q, p, q

def native_fermat_fails(N, cap=500000):
    from math import isqrt
    a = isqrt(N); a += (a*a < N); t = a*a - N; s = 0
    while s <= cap:
        r = isqrt(t)
        if r*r == t: return False   # (found -> not "fails")
        t += 2*a+1; a += 1; s += 1
    return True                       # capped = Fermat fails

print("="*76)
print("FRAMEWORK-NATIVE FACTORING: golden-ring Lucas recurrence (p+1), NOT Fermat")
print("="*76)
N, p, q = build_pplus1_smooth_semiprime(pbits=40)
print(f"  N = p*q,  {N.bit_length()} bits,  |p-q| ~ 2^{abs(p-q).bit_length()} (far apart)")
print(f"  p+1 factorization (smooth by construction): {factorint(p+1)}")
print(f"  q+1 factorization (random):                 {factorint(q+1)}")
print()
print(f"  Fermat (close-prime lane) : {'FAILS (capped, primes far apart)' if native_fermat_fails(N) else 'found'}")
res = pplus1(N)
if res:
    f1, f2, P = res
    ok = f1*f2 == N and isprime(f1) and isprime(f2)
    print(f"  golden-Lucas p+1 lane     : FACTORED  {f1} x {f2}  (Lucas seed P={P}), verified={ok}")
    print(f"                              (found via order of phi mod p dividing p+1, smooth)")
else:
    print(f"  golden-Lucas p+1 lane     : no factor at this bound")
print("-"*76)
print("The framework's OWN door: iterate the golden Lucas recurrence to a smooth")
print("exponent -> gcd exposes p when p+1 (order of phi mod p) is smooth. Different")
print("structure than Fermat. HONEST: fails on RSA 'strong primes' (p+-1 non-smooth")
print("by design) -- like Fermat fails on random gaps. Native lane, not a general break.")
