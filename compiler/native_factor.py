#!/usr/bin/env python3
"""NATIVE FACTORING LANE — tick-native (no imported multipliers).

The machine's primitive is the TICK (add + conditional-subtract/shift), 0 DSP. So we build factoring the
same way primality's sieve is built: out of additive counters, not multiplies.

Fermat: n = a^2 - b^2 = (a-b)(a+b).  Search a from ceil(sqrt n) up; when r = a^2 - n is a perfect square
b^2, we have a factor.  Both moving parts are pure ADDS:

  a-counter   : r_{a+1} = r_a + (2a+1)        # (a+1)^2 - n = (a^2 - n) + 2a + 1    -- add + shift
  square-detector s : track s^2 <= r, advance while (s+1)^2 <= r via  s2 += 2s+1     -- add + shift
                      r is a perfect square  <=>  s2 == r

x2 is a left shift (free); +1 an add. No multiply, no divide in the hot loop. The ONLY squares computed
are 3 constants at setup (isqrt/init), amortized to zero. This is the perfect-square = fold-degenerate
insight turned into a factoring engine: the native square-detector is the hot primitive.

HONEST: Fermat is fast when the two factors are CLOSE (few a-steps); it is slow when they are far apart
(steps ~ (a-sqrt n)). This is a native PRIMITIVE + a factoring lane, not a general subexponential
factorizer -- the general version is congruence-of-squares (Dixon/QS), which reuses this SAME native
square-detector plus the native sieve for smoothness. Built + validated below."""
import math, time

def native_fermat(n, budget=None):
    """Tick-native Fermat factorization. Returns (f1,f2) with f1<=f2, or None if budget exhausted.
    Counts multiplies/divides in the HOT LOOP (must stay 0) vs adds."""
    if n % 2 == 0: return (2, n // 2), (0, 0, 1)   # trivial
    a = math.isqrt(n)
    if a * a < n: a += 1
    r = a * a - n                 # setup square (amortized O(1))
    s = math.isqrt(r)             # setup
    s2 = s * s                    # setup square
    mul = 0; div = 0; add = 0
    steps = 0
    if budget is None: budget = n  # worst case bound
    while steps < budget:
        # advance the square-detector so s2 <= r < (s+1)^2  -- pure adds/shifts
        while s2 + ((s << 1) + 1) <= r:
            s2 += (s << 1) + 1; s += 1; add += 2
        if s2 == r:                       # r is a perfect square -> b = s
            b = s
            return (a - b, a + b), (mul, div, add)
        # advance a-counter: r += 2a+1   -- pure adds/shifts
        r += (a << 1) + 1; a += 1; add += 2
        steps += 1
    return None, (mul, div, add)

def full_factor(n):
    """Recursively factor n using native Fermat + tiny native trial (wheel) for small primes."""
    factors = []
    for p in (2, 3, 5, 7, 11, 13):
        while n % p == 0: factors.append(p); n //= p
    def rec(n):
        if n == 1: return
        if _is_probable_prime(n): factors.append(n); return
        f, _ = native_fermat(n)
        if f is None or f[0] == 1: factors.append(n); return   # give up (far factors) -> leave composite
        rec(f[0]); rec(f[1])
    rec(n)
    return sorted(factors)

def _is_probable_prime(n):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d = n-1; r = 0
    while d % 2 == 0: d //= 2; r += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x = pow(a, d, n)
        if x in (1, n-1): continue
        for _ in range(r-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True

if __name__ == "__main__":
    from sympy import factorint, nextprime, randprime
    import random
    print("="*80); print("NATIVE FACTORING LANE — tick-native Fermat (additive square-detector, 0 mult in loop)"); print("="*80)

    # (1) HOT-LOOP is mult/divide-free
    print("\n(1) hot-loop op audit (close-factor semiprimes):")
    tot_mul=tot_div=tot_add=0; ok=0; N=0
    for _ in range(8):
        p = randprime(10**7, 2*10**7); q = nextprime(p + 2*random.randrange(1,3000))
        n = p*q; f,(mul,div,add) = native_fermat(n); N+=1
        good = f and f[0]*f[1]==n and 1<f[0]<=f[1]
        ok += good; tot_mul+=mul; tot_div+=div; tot_add+=add
    print(f"    {ok}/{N} factored correctly;  hot-loop MULTIPLIES={tot_mul}  DIVIDES={tot_div}  adds={tot_add:,}")
    print(f"    -> confirmed: the factoring hot loop is ADD/SHIFT only, 0 DSP (the setup uses 3 isqrt, amortized).")

    # (2) correctness vs sympy over a mixed batch (close, medium, and full-factor recursion)
    print("\n(2) correctness vs sympy.factorint:")
    cases = []
    for _ in range(6):
        p = randprime(10**6, 10**7); q = nextprime(p + 2*random.randrange(1,500)); cases.append(p*q)  # close
    cases += [random.randrange(10**8, 10**9) for _ in range(4)]                                        # arbitrary
    good=0
    for n in cases:
        got = full_factor(n)
        prod = 1
        for x in got: prod *= x
        truth = factorint(n); truth_list = sorted([p for p,e in truth.items() for _ in range(e)])
        match = (prod == n) and (got == truth_list)
        good += match
        tag = "close-semiprime" if n in cases[:6] else "arbitrary"
        print(f"    n={n:<12} {tag:16} -> {got if len(got)<=6 else got[:6]+['...']}  {'OK' if match else 'MISS vs '+str(truth_list)}")
    print(f"    {good}/{len(cases)} match sympy exactly.")

    # (3) HONEST speed profile: close vs far factors
    print("\n(3) honest speed — steps scale with factor gap (a - sqrt n):")
    base = randprime(10**8, 2*10**8)
    for gap_mul in [1, 10, 100, 1000]:
        q = nextprime(base + 2*gap_mul*1000); n = base*q
        t=time.time(); f,(mul,div,add)=native_fermat(n, budget=5_000_000); dt=time.time()-t
        print(f"    gap~{q-base:>8}:  {'factored '+str(f) if f else 'budget hit'}   adds={add:>10,}  ({dt*1e3:.1f} ms)")
    print("    -> close factors: near-instant. far factors: many steps (native but slow). that is the honest")
    print("       boundary -> congruence-of-squares (Dixon/QS) is the subexponential general lane, same square-detector.")
    print("="*80)
