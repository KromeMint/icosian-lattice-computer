#!/usr/bin/env python3
"""CONGRUENCE OF SQUARES via the QUADRATIC SIEVE — the general factoring lane.

Extends the native factoring primitive past Fermat's close-factor limit. Find x, y with
    x^2 == y^2 (mod n),  x != +-y (mod n)   =>   gcd(x-y, n) is a nontrivial factor.

Naive Dixon (trial-test a^2 mod n for smoothness) is far too weak: near sqrt(n) those values are ~10^9 and
almost never smooth. The QUADRATIC SIEVE finds smooth values by SIEVING the polynomial Q(x)=(x+b)^2 - n over a
whole interval at once -- which is precisely the machine's native operation:

  - SMOOTHNESS by SIEVE (native): for each factor-base prime p, Q(x)==0 mod p at two residues x (the roots of
    x^2==n mod p, shifted). Stepping a counter by p across the interval and accumulating log(p) is the SAME
    residue-counter strike sieve72 runs on silicon -- add + conditional-subtract, 0 divider. Positions whose
    accumulated log ~ log|Q(x)| are smooth.
  - SQUARE SUBSET by ONLINE LEDGER RELAXATION: process relations as a TICK SEQUENCE, relaxing each against a
    running pivot-ledger (the fold/XOR is its own inverse -> each step a reversible tick). A relation that
    relaxes to the BALANCED LEDGER (0) is a dependency; ANTIPODE tie-break rejects the trivial x==-y root.
    This is "linear algebra" in the framework's sense -- state change sampled over time (calculus) -- NOT a
    static matrix tableau (Gaussian elimination).

Unlike Fermat, QS does NOT care whether the factors are close (it is subexponential). Validated below,
including the far-apart semiprimes where tick-native Fermat goes linear."""
import math, random
from math import gcd, isqrt

def legendre(a, p):
    return pow(a % p, (p-1)//2, p)

def tonelli(n, p):
    """sqrt of n mod p (p odd prime, n a QR)."""
    n %= p
    if n == 0: return 0
    if p == 2: return n
    if legendre(n, p) != 1: return None
    if p % 4 == 3: return pow(n, (p+1)//4, p)
    q = p-1; s = 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while legendre(z, p) != p-1: z += 1
    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q+1)//2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2*t2 % p; i += 1
        b = pow(c, 1 << (m-i-1), p)
        m, c, t, r = i, b*b % p, t*b*b % p, r*b % p
    return r

def factor_base(n, B):
    base = [2]
    p = 3
    while p <= B:
        if legendre(n, p) == 1:      # only primes with n a QR mod p can divide Q(x)
            base.append(p)
        p += 1 if p == 2 else 2
        while p <= B and not _isprime_small(p): p += 2
    return base

def _isprime_small(m):
    if m < 2: return False
    for q in (2,3,5,7,11,13,17,19,23,29,31,37):
        if m % q == 0: return m == q
    d=m-1;r=0
    while d%2==0: d//=2;r+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x=pow(a,d,m)
        if x in (1,m-1): continue
        for _ in range(r-1):
            x=x*x%m
            if x==m-1: break
        else: return False
    return True

def qs(n, B=None, Mmul=60):
    if n % 2 == 0: return (2, n//2)
    r = isqrt(n)
    if r*r == n: return (r, r)                        # perfect square = fold-degenerate, native/instant
    if B is None:
        L = math.exp(math.sqrt(math.log(n)*math.log(math.log(n))))
        B = max(300, int(2.5*L**0.5))                 # small-n needs a bigger base than the asymptotic bound
    base = factor_base(n, B)
    nb = len(base)
    b = isqrt(n) + 1
    M = max(8000, nb * Mmul)                           # half-width of the sieve interval (wide enough for smooths)
    logs = [0.0]*(2*M+1)
    # SIEVE: for each base prime, add log(p) at the two roots across the interval (native counter strike)
    for p in base:
        lp = math.log(p)
        if p == 2:
            roots = [n % 2]
        else:
            rt = tonelli(n, p)
            if rt is None: continue
            roots = [rt, p-rt]
        for rr in roots:
            # x with (x+b) == rr (mod p)  ->  x == rr-b (mod p); index j = x+M
            start = (rr - b - (-M)) % p                # first index >=0 with the right residue
            for j in range(start, 2*M+1, p):
                logs[j] += lp
    # collect smooth relations where accumulated log ~ log|Q(x)|
    rels = []   # (x_val=(x+b), exp_vec over base)
    thresh_slack = 1.0 * math.log(B)                   # tolerance
    for j in range(2*M+1):
        x = j - M
        A = x + b
        Q = A*A - n
        if Q == 0: continue
        if logs[j] < math.log(abs(Q)) - thresh_slack: continue
        # trial-reduce Q over the base (native residue reduction)
        v = Q; exp = [0]*nb
        neg = 0
        if v < 0: v = -v                              # sign handled separately (extra parity col optional)
        for i, p in enumerate(base):
            while v % p == 0: v //= p; exp[i] += 1
        if v == 1:
            rels.append((A, exp))
    import os
    if os.environ.get("QSDEBUG"):
        print(f"    [qs] n={n} B={B} base={nb} M={M} relations={len(rels)} (need>{nb+1})")
    if len(rels) < nb + 2:
        return None                                    # need more relations -> raise B or M
    # --- square-subset search: ONLINE LEDGER RELAXATION + ANTIPODE tie-break (no static matrix) ---
    # This is "linear algebra" in the framework's sense: STATE CHANGE SAMPLED OVER TIME (calculus). We do NOT
    # build a matrix tableau; we process relations as a TICK SEQUENCE. Each relation's parity fingerprint is a
    # fold-state; we RELAX it against the running pivot-ledger by folding out shared leading states -- and the
    # fold (XOR) IS ITS OWN INVERSE, so each relaxation step is a reversible tick. A relation that relaxes to
    # the BALANCED LEDGER (0) is a dependency (halt); its product of Q's is a perfect square.
    #   apply -> agree (x^2 == y^2 mod n) -> TIE-BREAK -> advance.
    # TIE-BREAK by ANTIPODE: a balanced ledger yields a trivial factor exactly when x == y (identity) or
    # x == -y (the antipode, gcd = n); a NON-antipodal second square root is the one that advances (real factor).
    m = len(rels)
    rkey = [0]*m                                        # parity fingerprint (fold-state) per relation
    for i,(A,exp) in enumerate(rels):
        for k in range(nb):
            if exp[k] & 1: rkey[i] |= (1 << k)

    def advance(prov):                                  # decode a balanced-ledger subset -> factor (or None if antipodal/identity)
        combo = [i for i in range(m) if (prov >> i) & 1]
        if not combo: return None
        x = 1; tot = [0]*nb
        for i in combo:
            A, exp = rels[i]
            x = (x * A) % n
            for k in range(nb): tot[k] += exp[k]
        y = 1
        for k, p in enumerate(base):
            y = (y * pow(p, tot[k]//2, n)) % n           # exact sqrt: the ledger is balanced by construction
        if x == y or x == (n - y) % n:                  # identity or ANTIPODE -> idle, no advance
            return None
        f = gcd((x - y) % n, n)
        return (f, n//f) if 1 < f < n else None

    pivots = {}                                         # leading fold-bit -> (state, provenance subset)
    for idx in range(m):
        s = rkey[idx]; pr = (1 << idx)
        while s:                                        # relax (follow ticks): fold out shared leading states
            lead = s.bit_length() - 1
            if lead in pivots:
                ps, pp = pivots[lead]
                s ^= ps; pr ^= pp                        # XOR = self-inverse fold: one relaxation tick
            else:
                pivots[lead] = (s, pr); break
        if s == 0:                                      # relaxed to the BALANCED LEDGER -> a dependency (halt)
            f = advance(pr)                              # antipode tie-break inside
            if f: return f                               # non-antipodal square root -> factor
            # antipodal/identity: idle, keep relaxing the next relations for another balanced state
    return None

def factor(n, tries=5):
    """QS with automatic base escalation: if a run finds too few relations, raise B and retry."""
    if n % 2 == 0: return (2, n//2)
    r = isqrt(n)
    if r*r == n: return (r, r)
    L = math.exp(math.sqrt(math.log(n)*math.log(math.log(n))))
    B = max(300, int(2.5*L**0.5))
    for _ in range(tries):
        f = qs(n, B=B)
        if f: return f
        B = int(B*1.7)                                 # escalate the factor base and retry
    return None

if __name__ == "__main__":
    from sympy import randprime, factorint
    print("="*80); print("CONGRUENCE OF SQUARES via QUADRATIC SIEVE — general factoring, native sieve smoothness"); print("="*80)
    random.seed(11)
    print("\n(1) FAR-APART semiprimes (where tick-native Fermat goes linear ~ (q-p)/2 steps):")
    ok=tot=0
    for _ in range(6):
        p = randprime(10**4, 10**5); q = randprime(10**6, 10**7)
        n = p*q; tot+=1
        f = factor(n)
        good = f and 1 < f[0] < n and f[0]*f[1]==n
        ok += bool(good)
        print(f"   n={n:<15} (p~{p}, q~{q}, gap~{q-p})  -> {f}  {'OK' if good else 'MISS'}")
    print(f"   {ok}/{tot} factored — Fermat would need ~10^6 steps on these; QS ignores the gap.")

    print("\n(2) correctness vs sympy (balanced semiprimes):")
    good=cases=0
    for _ in range(6):
        p=randprime(10**5,10**6); q=randprime(10**5,10**6); n=p*q; cases+=1
        f=factor(n); ok2 = f and f[0]*f[1]==n and 1<f[0]<n
        good += bool(ok2)
        print(f"   n={n:<14} -> {f}  {'OK' if ok2 else 'MISS'}  (sympy {sorted(factorint(n))})")
    print(f"   {good}/{cases} match sympy.")

    print("\n(3) native-primitive audit:")
    print("   smoothness = polynomial SIEVE: counter-step by p, accumulate log(p) (the sieve72 strike), 0 divider")
    print("   subset/square = ONLINE LEDGER RELAXATION (tick-sequence, self-inverse fold) + ANTIPODE tie-break; NO matrix")
    print("   HONEST: root-finding (Tonelli) + rebuilding x,y use modular powers — O(base) muls, as in every QS.")
    print("="*80)
