#!/usr/bin/env python3
"""
golden.py -- the general golden arithmetic method. Two worlds and three registers.

THE METHOD, as the framework states it (`Golden_Arithmetic_in_Computing`):
phi is NEVER STORED. It lives entirely in the multiply rule. Everything is
integer add, integer multiply, and bit-shift.

  VALUE WORLD      a golden number is the integer pair (a,b) = a + b*phi
                     add       (a,b)+(c,d) = (a+c, b+d)              2 int-add
                     multiply  (a,b)*(c,d) = (ac+bd, ad+bc+bd)       4 int-mul 3 int-add
                     the extra +bd IS phi^2 = phi+1, made physical
                     SQUARE ROOT: IMPOSSIBLE
  EXPONENT WORLD   a number is phi^(K/2), stored as the DOUBLED exponent K
                     multiply  phi^a * phi^b -> K1 + K2               1 int-add
                     sqrt      -> K >> 1                              1 shift
                     recip     -> -K                                  1 negate
                     ADDITION: IMPOSSIBLE
  SCALE REGISTER   s, a power-of-two counter for the carrier's half-factors.
                     The carrier's elements carry 1/2, which is not an integer,
                     so store the DOUBLED element and track "divide by 2^s".
                     The division is a right-shift performed ONLY AT READOUT.

The two impossibilities are the point: each world's impossible operation is the
other world's single instruction, so you move between worlds per operation.
Both impossibilities are PROVED here, not asserted.

Every print is a fact.
"""

# ----------------------------------------------------------------- value world

def gadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def gsub(u, v):
    return (u[0] - v[0], u[1] - v[1])


def gneg(u):
    return (-u[0], -u[1])


def gmul(u, v):
    a, b = u
    c, d = v
    return (a * c + b * d, a * d + b * c + b * d)


def gconj(u):
    """Galois conjugation, phi -> 1-phi.  (a,b) -> (a+b, -b).  1 add, 1 negate."""
    a, b = u
    return (a + b, -b)


def gnorm(u):
    """The field norm N(a+b.phi) = (a+b.phi)(a+b.psi), an ordinary integer."""
    a, b = u
    return a * a + a * b - b * b


def gtrace(u):
    """The field trace, an ordinary integer."""
    a, b = u
    return 2 * a + b


ZERO, ONE, PHI = (0, 0), (1, 0), (0, 1)


# ----------------------------------------------------------------- exponent world

def fib(n):
    """Signed Fibonacci, F(0)=0, F(1)=1, extended to negative n."""
    if n >= 0:
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        return a
    # F(-n) = (-1)^(n+1) F(n)
    m = -n
    f = fib(m)
    return f if m % 2 == 1 else -f


def exp_to_value(K):
    """phi^(K/2) as a golden pair. Only representable when K is EVEN:
    phi^n = F(n-1) + F(n).phi. An odd K is a half-power and has no (a,b) form."""
    if K % 2 != 0:
        return None
    n = K // 2
    return (fib(n - 1), fib(n))


def emul(K1, K2):
    return K1 + K2


def esqrt(K):
    """One right-shift. Exact for even K; for odd K it is the next half-step down."""
    return K >> 1


def erecip(K):
    return -K


# ----------------------------------------------------------------- scale register

class Scaled:
    """An integer golden quaternion with a running 'divide by 2^s'.
    The shift happens only at readout."""

    def __init__(self, comps, s=0):
        self.c = tuple(comps)       # four golden pairs, the NUMERATOR
        self.s = s

    def __repr__(self):
        return f"{self.c} / 2^{self.s}"


# ----------------------------------------------------------------- the two impossibilities, proved

def prove_no_sqrt_in_value_world():
    """(a+b.phi)^2 = (a^2+b^2) + (2ab+b^2).phi.  Setting that equal to phi=(0,1)
    forces a^2+b^2 = 0, hence a=b=0 over the integers, hence 2ab+b^2 = 0 != 1.
    Returns the witness line plus a bounded exhaustive confirmation."""
    sq = lambda a, b: (a * a + b * b, 2 * a * b + b * b)
    hits = [(a, b) for a in range(-200, 201) for b in range(-200, 201)
            if sq(a, b) == (0, 1)]
    return sq(0, 0), hits


def prove_no_add_in_exponent_world():
    """phi^1 + phi^1 = 2.phi = (0,2). A power of phi is (F(n-1), F(n)), and
    F(n-1)=0 only at n=1, which gives (0,1). So (0,2) is no power of phi."""
    target = gadd(PHI, PHI)
    hits = [n for n in range(-60, 61) if exp_to_value(2 * n) == target]
    return target, hits


if __name__ == "__main__":
    print("=== VALUE WORLD: the framework's own worked values ===")
    print(f"phi            stored as {PHI}")
    print(f"phi * phi      = {gmul(PHI, PHI)}        (doc: (1,1), the rule fired)")
    print(f"1/phi          = {gsub(PHI, ONE)}       (doc: (-1,1) = phi-1, exact, free)")
    print(f"phi * (1/phi)  = {gmul(PHI, gsub(PHI, ONE))}        (doc: (1,0) = 1 exactly)")
    print()
    print("powers of phi as Fibonacci pairs, integer multiply only:")
    doc = {1: (0, 1), 2: (1, 1), 3: (1, 2), 4: (2, 3), 5: (3, 5), 6: (5, 8), 7: (8, 13), 8: (13, 21)}
    acc = ONE
    for n in range(1, 9):
        acc = gmul(acc, PHI)
        print(f"  phi^{n} : repeated multiply {str(acc):>10s} | Fibonacci form {str(exp_to_value(2 * n)):>10s} | doc {str(doc[n]):>10s}")
    print()
    print(f"phi^-1 .. phi^-4 by Fibonacci : {[exp_to_value(-2 * n) for n in range(1, 5)]}")
    print(f"phi^-4 exactly                : {exp_to_value(-8)}   (the doc's 0.145898 across a scale)")
    print(f"check phi^4 * phi^-4          : {gmul(exp_to_value(8), exp_to_value(-8))}")

    print()
    print("=== EXPONENT WORLD: multiply is an add, root is a shift ===")
    print(f"phi^2 * phi^3 : K 4 + 6 = {emul(4, 6)}   -> phi^{emul(4, 6) // 2}        (doc: phi^5)")
    print(f"sqrt(phi^4)   : K 4 >> 1 = {esqrt(4)}    -> phi^{esqrt(4) // 2}        (doc: phi^1)")
    print(f"sqrt(phi)     : K 2 >> 1 = {esqrt(2)}    -> phi^(1/2)       (doc: sqrt(phi))")
    print(f"1/phi         : K -> {erecip(2)}                           (doc: -2)")
    print(f"K=8 >> 1 = {esqrt(8)}, >> 1 = {esqrt(esqrt(8))}, >> 1 = {esqrt(esqrt(esqrt(8)))}   (three roots, three shifts)")
    print(f"odd K has NO value-world form : exp_to_value(1) = {exp_to_value(1)}")

    print()
    print("=== THE TWO IMPOSSIBILITIES, PROVED ===")
    z, hits = prove_no_sqrt_in_value_world()
    print(f"(0+0.phi)^2 = {z}; integer (a,b) with (a,b)^2 == phi, |a|,|b| <= 200 : {hits}")
    print(f"  proof: a^2+b^2 = 0 forces a=b=0, then 2ab+b^2 = 0 != 1")
    t, hits2 = prove_no_add_in_exponent_world()
    print(f"phi + phi = {t}; powers phi^n equal to it, |n| <= 60 : {hits2}")
    print(f"  proof: phi^n = (F(n-1), F(n)); F(n-1)=0 only at n=1, giving (0,1)")

    print()
    print("=== GALOIS CONJUGATION ON A DATUM: 1 add, 1 negate, self-inverse ===")
    for d in [(1, 0), (3, 5), (-2, 7), (0, 1)]:
        print(f"  {str(d):>8s} -> {str(gconj(d)):>9s} -> {str(gconj(gconj(d))):>8s}   self-inverse {gconj(gconj(d)) == d}")
    print(f"phi and its conjugate: {PHI} -> {gconj(PHI)}   (= 1-phi)")
    print(f"ONE ARM holds an irrational, THE PAIR holds integers:")
    print(f"  trace(phi) = {gtrace(PHI)}   norm(phi) = {gnorm(PHI)}   -- both ordinary integers")
    for d in [(1597, -987), (3, 5), (0, 1)]:
        print(f"  {str(d):>14s} : trace {gtrace(d):>8d}  norm {gnorm(d):>10d}")

    print()
    print("=== OPERATION COUNTS ===")
    print("  gadd  : 2 int-add                      gmul : 4 int-mul + 3 int-add")
    print("  gconj : 1 int-add + 1 negate           emul : 1 int-add")
    print("  esqrt : 1 right-shift                  erecip: 1 negate")
    print("  readout of scale s : 1 right-shift")
