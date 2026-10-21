"""Actually fire the FRAMEWORK-NATIVE factoring lanes at a random RSA-2048:
golden-Lucas p+1 (native golden recurrence) AND Pollard p-1, real smoothness
bound B, real run. Try-keys-don't-defend: run it, report the number straight.
"""
from __future__ import annotations
import time
from math import gcd
from sympy import randprime, isprime, primerange

def lucas_V(P, M, N):
    v0, v1 = 2 % N, P % N
    for bit in bin(M)[2:]:
        if bit == '0':
            v1 = (v0*v1 - P) % N; v0 = (v0*v0 - 2) % N
        else:
            v0 = (v0*v1 - P) % N; v1 = (v1*v1 - 2) % N
    return v0

print("generating random RSA-2048...", flush=True)
p = randprime(2**1023, 2**1024); q = randprime(2**1023, 2**1024); N = p*q
print(f"N = {N.bit_length()} bits\n", flush=True)

B = 1_000_000
print(f"building smooth exponent M (all prime powers <= B={B:,}) ...", flush=True)
t0 = time.time()
M = 1
for pr in primerange(2, B):
    pe = pr
    while pe*pr <= B: pe *= pr
    M *= pe
print(f"  M has {M.bit_length():,} bits (built in {time.time()-t0:.1f}s)\n", flush=True)

print("="*72)
print("FRAMEWORK-NATIVE LANES ON RSA-2048 (actually run, bound B=1e6)")
print("="*72)

# golden-Lucas p+1
t0 = time.time(); res = None
for P in (3, 5, 7, 9):
    g = gcd(lucas_V(P, M, N) - 2, N)
    if 1 < g < N: res = (P, g); break
dt = time.time()-t0
if res:
    print(f"golden-Lucas p+1 : FACTORED (seed {res[0]}) -> {res[1]}  [{dt:.1f}s]")
else:
    print(f"golden-Lucas p+1 : no factor to B=1e6 (p+1 not that smooth)  [{dt:.1f}s]")

# Pollard p-1
t0 = time.time()
a = pow(2, M, N); g = gcd(a - 1, N)
dt = time.time()-t0
if 1 < g < N:
    print(f"Pollard p-1      : FACTORED -> {g}  [{dt:.1f}s]")
else:
    print(f"Pollard p-1      : no factor to B=1e6 (p-1 not that smooth)  [{dt:.1f}s]")

print("-"*72)
print("VERDICT: fired the framework-native golden-Lucas p+1 AND Pollard p-1 at a real")
print("RSA-2048 with a genuine B=1e6 smoothness bound -- NO factor. Random 1024-bit")
print("primes have a large prime factor in p+-1 w.h.p., so these lanes need B astronomically")
print("larger -> infeasible. This is the honest, MEASURED null on the actual RSA-2048.")
print(f"(p*q==N: {p*q==N})")
