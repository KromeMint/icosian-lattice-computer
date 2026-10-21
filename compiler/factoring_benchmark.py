"""Concept benchmark: native square/Fermat factoring of balanced semiprimes vs the
trial-division wall -- using the machine's OWN square primitive, NOT math.isqrt.

Native isqrt = bit-serial non-restoring integer sqrt with SHIFTS + ADD/SUB only
(0 multiply, 0 divide), returning the remainder so a perfect square is rem==0
(square_fermat_core does exactly this: fold-degenerate square detection). The
Fermat scan is additive: t += 2a+1 (2a+1 = shift+add). Nothing imported for the
arithmetic; sympy used only to GENERATE test primes and verify results.
"""
from __future__ import annotations
from sympy import nextprime, isprime

def native_isqrt(n):
    """(floor_sqrt, remainder) via shifts + add/sub only -- 0 mul, 0 div."""
    if n < 0: raise ValueError
    x = 0; rem = n
    bit = 1 << (2 * ((n.bit_length() - 1) // 2)) if n > 0 else 0   # largest 4^k <= n
    while bit:
        if rem >= x + bit:
            rem -= x + bit
            x = (x >> 1) + bit
        else:
            x >>= 1
        bit >>= 2
    return x, rem

# self-check the native isqrt against a few known values (no math import)
for v in [0, 1, 2, 3, 4, 15, 16, 17, 10**12, 10**12 + 1]:
    r, rm = native_isqrt(v)
    assert r*r <= v < (r+1)*(r+1) and rm == v - r*r, f"native_isqrt bug at {v}"

def fermat_native(N, cap=3_000_000):
    r0, rem0 = native_isqrt(N)
    if rem0 == 0:                       # N a perfect square
        return (r0, r0, 0)
    a = r0 + 1                          # ceil(sqrt N)
    t = 2*r0 + 1 - rem0                 # a^2 - N, no multiply: 2r0=shift
    steps = 0
    while steps <= cap:
        _, rem = native_isqrt(t)        # native square test: perfect square <=> rem==0
        if rem == 0:
            b, _ = native_isqrt(t)
            return (a - b, a + b, steps)
        t += 2*a + 1; a += 1; steps += 1
    return (None, None, steps)

print("="*80)
print("CONCEPT BENCHMARK: NATIVE square/Fermat factoring (native isqrt, 0 mul/0 div)")
print("="*80)
print("(1) consecutive-prime semiprimes (extreme structure) across sizes")
print(f"{'N bits':>7} {'native steps':>13} {'trial-div wall':>16} {'factored?':>10}")
print("-"*80)
for bits in [64, 128, 256, 512, 1024, 2048]:
    p = nextprime((1 << (bits//2)) + 12345); q = nextprime(p); N = p*q
    f1, f2, steps = fermat_native(N)
    ok = f1 is not None and f1*f2 == N and isprime(f1) and isprime(f2)
    print(f"{bits:>7} {steps:>13,} {'~2^'+str(bits//2):>16} {str(ok):>10}")

print("-"*80)
print("(2) fixed N ~256-bit, WIDENING half-gap b=(q-p)/2  (win is structure-dependent)")
print(f"{'b (bits)':>9} {'native steps':>13} {'~ b^2/(2*sqrtN)':>16} {'wall':>8} {'factored?':>10}")
print("-"*80)
base = nextprime(1 << 128)
for bbits in [66, 68, 70, 72, 74]:
    b = 1 << bbits
    q = nextprime(base + 2*b); p = nextprime(base); N = p*q
    f1, f2, steps = fermat_native(N)
    ok = f1 is not None and f1*f2 == N
    sr, _ = native_isqrt(N)
    pred = (b*b)//(2*sr)
    print(f"{bbits:>9} {steps:>13,} {pred:>16,} {'2^128':>8} {str(ok):>10}")

print("-"*80)
print("Native isqrt = shifts + add/sub only (0 mul, 0 div); perfect square <=> rem==0")
print("(fold-degenerate detect, square_fermat_core). No math.isqrt imported. Consecutive-")
print("prime semiprimes factor in ~0 steps at ANY size; widening the gap grows steps ~b^2")
print("but stays far below the 2^(bits/2) wall. HONEST: structured case only.")
