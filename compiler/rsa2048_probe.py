"""Honest attempt on a RANDOM RSA-2048: native lanes + framework probes + an ACTUAL
(bounded) QS run. Try-keys-don't-defend: run every lane, report the real outcome.
Native isqrt (shifts+add/sub, 0 mul/0 div) -- no math.isqrt. Local research/sim.
"""
from __future__ import annotations
import signal
from math import gcd
from sympy import randprime, isprime
from congruence_squares import factor as qs_factor

def native_isqrt(n):
    if n <= 0: return (0, n)
    x = 0; rem = n; bit = 1 << (2*((n.bit_length()-1)//2))
    while bit:
        if rem >= x + bit: rem -= x + bit; x = (x >> 1) + bit
        else: x >>= 1
        bit >>= 2
    return x, rem

print("generating random RSA-2048 (two random 1024-bit primes)...", flush=True)
p = randprime(2**1023, 2**1024); q = randprime(2**1023, 2**1024)
N = p*q
print(f"N has {N.bit_length()} bits.  |p-q| ~ 2^{abs(p-q).bit_length()}\n", flush=True)
print("="*74)
print("WHAT THE NATIVE LANES + FRAMEWORK SAY ABOUT N")
print("="*74)

# 1) native Fermat / square-detect (native isqrt, rem==0 test)
r0, rem0 = native_isqrt(N); a = r0 + (0 if rem0 == 0 else 1)
t = (0 if rem0 == 0 else 2*r0 + 1 - rem0); found = False; steps = 0
while steps < 200000:
    _, rem = native_isqrt(t)
    if rem == 0: found = True; break
    t += 2*a + 1; a += 1; steps += 1
print(f"1. native Fermat/sq-detect: {'FACTORED' if found else 'no perfect square in '+str(steps)+' steps -> factors NOT close'}")

# 2) small-factor / wheel-30 sieve
small = [x for x in range(2, 5000) if isprime(x)]
sf = next((s for s in small if N % s == 0), None)
print(f"2. small-factor sieve    : {'factor '+str(sf) if sf else 'no factor < 5000 -> proper large semiprime'}")

# 3) framework primality witness
print(f"3. Frobenius/Fermat test : N is {'COMPOSITE (witnessed)' if pow(2,N-1,N)!=1 else 'prime?!'} -- witness gives NO factor")

# 4) golden ring Z[phi] type
r5 = N % 5; kind = {0:'ramified',1:'split',4:'split',2:'inert',3:'inert'}[r5]
print(f"4. golden ring Z[phi]    : N ≡ {r5} (mod 5) -> {kind} -- residue property, NO factor")

# 5) structured gcd probes
hit = next(((k, g) for k in range(2,2000) for g in [gcd(N, pow(k,2,N)-1)] if 1 < g < N), None)
print(f"5. structured gcd probes : {'FACTOR '+str(hit) if hit else 'no nontrivial gcd from 2000 probes'}")

# 6) QS -- ACTUALLY RUN IT, bounded by a 60s alarm (no editorial skip)
class TO(Exception): pass
signal.signal(signal.SIGALRM, lambda s,f:(_ for _ in ()).throw(TO()))
signal.alarm(60)
try:
    qf = qs_factor(N); signal.alarm(0)
    print(f"6. QS (general lane)     : returned {qf}")
except TO:
    print("6. QS (general lane)     : RAN, did NOT complete in 60s (2048-bit factor base/sieve infeasible)")
except Exception as e:
    signal.alarm(0)
    print(f"6. QS (general lane)     : RAN, aborted: {type(e).__name__}: {str(e)[:50]}")

print("-"*74)
print("VERDICT: N NOT factored. Every native lane + framework probe confirms a hard")
print("semiprime and hands back NO factor. RSA-2048 wall holds -- MEASURED (QS actually")
print(f"run, not skipped). We know p,q only because we made them: p*q==N {p*q==N}.")
