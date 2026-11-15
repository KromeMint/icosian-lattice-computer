#!/usr/bin/env python3
"""
zphi.py -- exact arithmetic in Z[phi], and quaternions over it.

NOTHING HERE IS FLOATING POINT. phi is carried as a symbol with phi^2 = phi + 1,
so every statement the plate makes about itself is an integer statement.

An element of Z[phi] is a pair (a, b) meaning  a + b*phi.
    phi      = (0, 1)
    phi^-1   = (-1, 1)        because 1/phi = phi - 1
    phi^2    = (1, 1)         because phi^2 = phi + 1

The Galois conjugation of Q(sqrt 5) is  sigma: phi -> 1 - phi.  On a pair:
    sigma(a + b*phi) = a + b - b*phi = (a + b, -b)
This is the UP/DOWN map. The up arm carries phi; the down arm carries 1 - phi.
sigma is a ring automorphism, so anything it fixes is fixed for structural
reasons and not because of the data sitting there.

A vertex is stored as its NUMERATOR OVER 2: four Z[phi] components q such that
the real quaternion is q/2. The group is closed, so every product's numerator
is again divisible by 2 -- qmul asserts that rather than assuming it, which is
a free correctness check on every single multiplication the plate ever does.
"""

# ---------------------------------------------------------------- Z[phi]

def zadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def zsub(u, v):
    return (u[0] - v[0], u[1] - v[1])


def zneg(u):
    return (-u[0], -u[1])


def zmul(u, v):
    # (a+b.phi)(c+d.phi) = ac + (ad+bc).phi + bd.phi^2,  phi^2 = phi+1
    a, b = u
    c, d = v
    return (a * c + b * d, a * d + b * c + b * d)


def zsigma(u):
    # phi -> 1 - phi
    a, b = u
    return (a + b, -b)


def zhalf(u):
    a, b = u
    assert a % 2 == 0 and b % 2 == 0, f"not divisible by 2: {u}"
    return (a // 2, b // 2)


ZERO = (0, 0)
ONE = (1, 0)
PHI = (0, 1)
IPHI = (-1, 1)      # 1/phi
TWO = (2, 0)
FOUR = (4, 0)

# ---------------------------------------------------------------- quaternions over Z[phi]
# A quaternion is a 4-tuple of Z[phi] elements: (w, x, y, z) = w + x.i + y.j + z.k
# Stored as the numerator over 2 throughout.

QONE = (TWO, ZERO, ZERO, ZERO)      # the real 1, numerator over 2


def qmul(p, q):
    """Hamilton product of two numerators-over-2, returned as a numerator-over-2.
    (p/2)(q/2) = (p*q)/4 = ((p*q)/2)/2, so divide the raw product by 2 exactly."""
    w1, x1, y1, z1 = p
    w2, x2, y2, z2 = q
    w = zsub(zsub(zsub(zmul(w1, w2), zmul(x1, x2)), zmul(y1, y2)), zmul(z1, z2))
    x = zadd(zsub(zadd(zmul(w1, x2), zmul(x1, w2)), zmul(z1, y2)), zmul(y1, z2))
    y = zadd(zadd(zsub(zmul(w1, y2), zmul(x1, z2)), zmul(y1, w2)), zmul(z1, x2))
    z = zadd(zsub(zadd(zmul(w1, z2), zmul(x1, y2)), zmul(y1, x2)), zmul(z1, w2))
    return tuple(zhalf(c) for c in (w, x, y, z))


def qneg(q):
    return tuple(zneg(c) for c in q)


def qconj(q):
    w, x, y, z = q
    return (w, zneg(x), zneg(y), zneg(z))


def qnorm2(q):
    """|q/2|^2 * 4, i.e. the norm of the numerator. For a unit quaternion this is 4."""
    w, x, y, z = q
    return zadd(zadd(zadd(zmul(w, w), zmul(x, x)), zmul(y, y)), zmul(z, z))


def qsigma(q):
    """Apply the Galois map componentwise: the UP vertex's DOWN partner."""
    return tuple(zsigma(c) for c in q)


def qorder(q, limit=200):
    """Multiplicative order, by repeated multiplication. Returns None if it does
    not close inside `limit` -- a None is a measurement failure, not an order."""
    acc = q
    for n in range(1, limit + 1):
        if acc == QONE:
            return n
        acc = qmul(acc, q)
    return None


# ---------------------------------------------------------------- the 120 vertices of 2I

def even_perms():
    """The 12 even permutations of 4 coordinates, as index tuples."""
    out = []
    for p in _perms((0, 1, 2, 3)):
        if _parity(p) == 0:
            out.append(p)
    return out


def _perms(seq):
    if len(seq) <= 1:
        return [tuple(seq)]
    out = []
    for i in range(len(seq)):
        rest = seq[:i] + seq[i + 1:]
        for r in _perms(rest):
            out.append((seq[i],) + r)
    return out


def _parity(p):
    """Parity of a permutation given as a tuple of its images."""
    p = list(p)
    seen = [False] * len(p)
    swaps = 0
    for i in range(len(p)):
        if seen[i]:
            continue
        j, length = i, 0
        while not seen[j]:
            seen[j] = True
            j = p[j]
            length += 1
        swaps += length - 1
    return swaps % 2


def build_2I():
    """The 120 unit icosians, as numerators over 2. Three families:
         8   (+-1, 0, 0, 0) and coordinate positions        -> numerator (+-2,0,0,0)
        16   (+-1 +-i +-j +-k)/2                            -> numerator (+-1,+-1,+-1,+-1)
        96   (0, +-1, +-1/phi, +-phi)/2, EVEN permutations   -> numerator as written
    Returned in a FIXED canonical order so the node numbering is reproducible,
    and that numbering is MINE -- it is not the corpus's. Any index-level
    comparison against a document is void without an explicit map.
    """
    verts = []

    # family 1: the 8 Lipschitz units
    for pos in range(4):
        for s in (1, -1):
            v = [ZERO, ZERO, ZERO, ZERO]
            v[pos] = (2 * s, 0)
            verts.append(tuple(v))

    # family 2: the 16 Hurwitz half-units
    for sw in (1, -1):
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    verts.append(((sw, 0), (sx, 0), (sy, 0), (sz, 0)))

    # family 3: the 96 icosians
    # ⛔ BASE SLOT ORDER IS LOAD-BEARING AND I HAD IT WRONG, 041830Z NOV 26.
    #   `sim/generate_vertices.py` uses base = [0, 1/2, phi/2, (phi-1)/2].
    #   I had phi and phi-1 swapped, which is an ODD permutation, so sweeping
    #   the EVEN permutations generated HIS ODD ones -- the OTHER copy of 2I.
    #   Both are groups (14400/14400) and isomorphic, they share exactly the 24
    #   sigma-fixed nodes, and sigma maps one onto the other. But the 96
    #   phi-carrying vertices differ, so g5/g6 and the tick landed on the wrong
    #   copy: my tick agreed with his committed perm.hex on 6 of 120.
    #   ⇒ MATCH THE ARTIFACT, NOT MY OWN RE-DERIVATION.
    base = (ZERO, ONE, PHI, IPHI)
    for p in even_perms():
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    signs = (0, s1, s2, s3)
                    v = [None] * 4
                    for slot in range(4):
                        c = base[p[slot]]
                        sg = signs[p[slot]]
                        v[slot] = c if sg >= 0 else zneg(c)
                    verts.append(tuple(v))

    return verts
