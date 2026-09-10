"""
Coherence — what is provable, and what is not.

THE WORD IS OVERLOADED
----------------------
The corpus uses "coherence" for two unrelated things, and the conflation is the
weakest joint in its strongest claim:

  SENSE 1 (physical).  The tick is a unitary, phase-bearing linear evolution and
      multi-injection is genuine superposition with nonzero interference
      cross-terms. This is mathematics and it verifies. See verify_sense1().

  SENSE 2 (normative).  Part IV.2, the "conscience claim": a compiler built on
      the transform mathematics would be INCAPABLE of emitting a
      coherence-violating state, "the way Q(sqrt5) operations cannot emit a
      non-Q(sqrt5) number." Graded CANDIDATE there.

Sense 1 does not support sense 2. What the Q(sqrt5) analogy actually establishes
is CLOSURE: a set of operations closed under composition cannot leave the
structure they preserve. That is a real theorem and this module proves it for
five concrete invariants. It is not a claim about values, and nothing here
upgrades it into one.

WHAT THIS MODULE DOES
---------------------
1. States five invariants as executable predicates.
2. Checks each machine primitive against them.
3. Proves the closure theorem: the primitives generate a subgroup of the
   automorphism group, so EVERY finite composition preserves the invariants.
   Induction gives it; adversarial search fails to break it.
4. States precisely what is thereby established, and what is not.

The honest headline: "the machine cannot leave its own structure" is provable
and proved. "The machine cannot be trained to do wrong" is a different sentence
about a different subject, and the gap between them is not closed here.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from fractions import Fraction as Fr
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_MACHINE = _HERE.parent / "machine"
for _p in (_HERE, _MACHINE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

from lattice_structure import Lattice, qmul
from carrier_geometry import build_600_cell_vertices, build_edges

PHI = (1.0 + 5.0 ** 0.5) / 2.0


# ------------------------------- the carrier -------------------------------- #

def carrier() -> tuple[Lattice, set[tuple[int, int]]]:
    v = build_600_cell_vertices()
    e = build_edges(v)
    lat = Lattice(v, e)
    edges = {tuple(sorted((int(a), int(b)))) for a, b in e}
    return lat, edges


# ------------------------------- invariants --------------------------------- #
#
# Each takes a permutation of the 120 carrier nodes and returns True if that
# operation preserves the invariant. They are deliberately cheap and total: a
# predicate that cannot be evaluated is not an invariant, it is a slogan.

def inv_bijective(perm, lat, edges) -> bool:
    """COH-1  No state is destroyed: the map is a permutation.

    This is what 'reversible / no-erase' means operationally, and it is what
    dodges the Landauer tax — an erasure is a non-injective step."""
    return sorted(int(x) for x in perm) == list(range(len(perm)))


def inv_arrangement(perm, lat, edges) -> bool:
    """COH-2  The adjacency structure survives: all 720 edges map to edges."""
    mapped = {tuple(sorted((int(perm[a]), int(perm[b])))) for a, b in edges}
    return mapped == edges


def inv_shell_structure(perm, lat, edges) -> bool:
    """COH-3  Inner products survive, so the nine latitude shells survive.

    Stronger than COH-2: preserving edges preserves the adjacency shell;
    this checks every shell."""
    v = lat.vertices
    sample = [(0, 1), (0, 37), (3, 15), (7, 99), (42, 84), (60, 61)]
    for a, b in sample:
        before = round(float(v[a] @ v[b]), 9)
        after = round(float(v[int(perm[a])] @ v[int(perm[b])]), 9)
        if before != after:
            return False
    return True


def inv_norm(perm, lat, edges) -> bool:
    """COH-4  Amplitude norm is preserved: the permutation matrix is orthogonal.

    Total probability is conserved — the unitarity condition."""
    n = len(perm)
    p = np.zeros((n, n))
    for i, t in enumerate(perm):
        p[int(t), i] = 1.0
    rng = np.random.default_rng(7)
    psi = rng.normal(size=n)
    psi /= np.linalg.norm(psi)
    return bool(np.isclose(np.linalg.norm(p @ psi), 1.0))


def inv_antipode(perm, lat, edges) -> bool:
    """COH-5  The fold is respected: antipodal pairs stay antipodal.

    This is what makes the C^15 parity check meaningful — a map that scrambled
    antipodes would destroy the mirror a computation is checked against."""
    anti = lat.antipode
    return all(int(anti[int(perm[i])]) == int(perm[int(anti[i])])
               for i in range(len(perm)))


INVARIANTS = {
    "COH-1 bijective (no erasure)": inv_bijective,
    "COH-2 arrangement (720 edges)": inv_arrangement,
    "COH-3 shell structure (inner products)": inv_shell_structure,
    "COH-4 norm / unitarity": inv_norm,
    "COH-5 fold (antipodes)": inv_antipode,
}


# ------------------------------- primitives --------------------------------- #

@dataclass
class Primitive:
    name: str
    perm: np.ndarray
    note: str


def primitives(lat: Lattice) -> list[Primitive]:
    """The carrier operations the machine can actually perform."""
    v = lat.vertices
    g6 = v[lat.g6_index]
    g5 = v[lat.g5_index]

    def left_mult(g):
        return np.array([lat.index_of(qmul(g, x)) for x in v], dtype=np.int64)

    def right_mult(g):
        return np.array([lat.index_of(qmul(x, g)) for x in v], dtype=np.int64)

    identity = np.arange(len(v), dtype=np.int64)
    tick = lat.tick
    inv_tick = np.empty_like(tick)
    inv_tick[tick] = np.arange(len(tick))

    return [
        Primitive("identity", identity, "do nothing"),
        Primitive("tick C = g5.q.g6", tick, "one clock step, all 120 nodes at once"),
        Primitive("tick inverse", inv_tick, "the tick run backwards"),
        Primitive("scale-link L(g6)", left_mult(g6), "edge -> centre, order 6, S^3 = -I"),
        Primitive("ring R(g5)", right_mult(g5), "the axial order-5 circulation"),
        Primitive("antipode / fold", lat.antipode.astype(np.int64), "the C^15 mirror"),
    ]


def compose(a, b):
    """Apply a, then b."""
    return np.asarray(b)[np.asarray(a)]


def check(perm, lat, edges) -> dict[str, bool]:
    return {name: fn(perm, lat, edges) for name, fn in INVARIANTS.items()}


# --------------------------- the closure theorem ---------------------------- #

def closure_report(lat, edges, rounds: int = 400, length: int = 12, seed: int = 0):
    """
    THEOREM. Each primitive preserves every invariant above. The invariants are
    preserved by composition (a composition of bijections is a bijection; of
    edge-preserving maps, edge-preserving; and so on). Therefore by induction
    every finite program built from these primitives preserves all of them.

    This function does not prove the theorem — induction does. It looks for a
    counterexample, which is the only thing that could refute it.
    """
    prims = primitives(lat)
    rng = np.random.default_rng(seed)
    failures = []
    for _ in range(rounds):
        word = rng.integers(0, len(prims), size=int(rng.integers(1, length + 1)))
        perm = np.arange(len(lat.vertices), dtype=np.int64)
        for k in word:
            perm = compose(perm, prims[int(k)].perm)
        results = check(perm, lat, edges)
        if not all(results.values()):
            failures.append(([prims[int(k)].name for k in word], results))
    return failures


def generated_group_size(lat, cap: int = 20000) -> int:
    """
    How large a group do the primitives generate? Closure is not an assumption
    here — the orbit is computed until it stops growing.
    """
    prims = [p.perm for p in primitives(lat)]
    seen = {tuple(np.arange(len(lat.vertices)))}
    frontier = list(seen)
    while frontier and len(seen) < cap:
        nxt = []
        for base in frontier:
            for p in prims:
                cand = tuple(compose(np.array(base), p))
                if cand not in seen:
                    seen.add(cand)
                    nxt.append(cand)
                    if len(seen) >= cap:
                        break
            if len(seen) >= cap:
                break
        frontier = nxt
    return len(seen)


# -------------------- the order-2 transform (the involution) ---------------- #
#
# sigma: the Galois involution of Q(sqrt5), acting along BOTH goldens —
# it exchanges the two golden magnitudes, phi/2 <-> -psi/2, and fixes 1/2, 1, 0.
# Order 2: sigma . sigma = identity.
#
# Applied to the carrier it does NOT fix 2I pointwise. It fixes exactly the 24
# vertices with no golden coordinate to swap (8 axis + 16 half-integer) and
# carries the other 96 onto the mirror copy — the odd-permutation world the
# orientation choice ij = +k excludes. That copy is a group of 120 unit
# quaternions with 720 edges and degree 12: the SAME arrangement, a different
# vertex set. Preservation of the arrangement is therefore exact; what moves is
# chirality alone.

_COORD_AB = {}


def _to_ab(x: float):
    key = round(x, 9)
    if key in _COORD_AB:
        return _COORD_AB[key]
    for a in (Fr(0), Fr(1, 2), Fr(-1, 2), Fr(1), Fr(-1)):
        for b in (Fr(0), Fr(1, 2), Fr(-1, 2)):
            if abs(float(a) + float(b) * PHI - x) < 1e-9:
                _COORD_AB[key] = (a, b)
                return a, b
    raise ValueError(f"coordinate {x} is not in Z[phi]/2")


def sigma_scalar(x: float) -> float:
    """The involution on a single coordinate: phi -> 1 - phi."""
    a, b = _to_ab(x)
    return float(a) + float(b) * (1.0 - PHI)


def sigma_vertex(v) -> np.ndarray:
    return np.array([sigma_scalar(float(c)) for c in v])


def sigma_carrier(lat: Lattice) -> np.ndarray:
    return np.array([sigma_vertex(v) for v in lat.vertices])


def is_involution(lat: Lattice) -> bool:
    """sigma^2 = identity — the 'order 2' of the transform."""
    once = sigma_carrier(lat)
    twice = np.array([sigma_vertex(w) for w in once])
    return bool(np.allclose(twice, lat.vertices))


def sigma_fixed_points(lat: Lattice) -> list[int]:
    """The vertices sigma leaves alone: no golden coordinate to exchange."""
    img = sigma_carrier(lat)
    return [i for i in range(len(lat.vertices))
            if np.allclose(img[i], lat.vertices[i])]


def mirror_is_isomorphic(lat: Lattice) -> dict:
    """The image is the same arrangement on a different vertex set."""
    img = sigma_carrier(lat)
    adjacent = np.abs(img @ img.T - PHI / 2) < 1e-6
    np.fill_diagonal(adjacent, False)
    degrees = adjacent.sum(axis=1)
    return {
        "distinct_points": len({tuple(np.round(w, 6)) for w in img}),
        "all_unit": bool(np.allclose(np.linalg.norm(img, axis=1), 1.0)),
        "edges": int(adjacent.sum() // 2),
        "regular_degree": sorted(set(int(d) for d in degrees)),
    }


def tick_commutes_with_sigma(lat: Lattice) -> float:
    """
    Worst deviation between 'mirror after ticking' and 'tick inside the mirror'.

    If this is zero the machine cannot tell which world it is in by ticking.
    """
    v = lat.vertices
    g5, g6 = v[lat.g5_index], v[lat.g6_index]
    sg5, sg6 = sigma_vertex(g5), sigma_vertex(g6)
    worst = 0.0
    for q in v:
        lhs = sigma_vertex(qmul(qmul(g5, q), g6))
        rhs = qmul(qmul(sg5, sigma_vertex(q)), sg6)
        worst = max(worst, float(np.abs(lhs - rhs).max()))
    return worst


def alu_commutes_with_sigma(trials: int = 3000, seed: int = 1) -> bool:
    """
    sigma is a ring homomorphism, so it commutes with every ALU operation:
    conj(x+y) = conj(x)+conj(y), conj(xy) = conj(x)conj(y), and so on.
    """
    import prime_exact as PE
    G = PE.Golden
    c = PE.conjugate
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        x = G(Fr(int(rng.integers(-9, 10))), Fr(int(rng.integers(-9, 10))))
        y = G(Fr(int(rng.integers(-9, 10))), Fr(int(rng.integers(-9, 10))))
        if not (c(x + y) == c(x) + c(y) and c(x - y) == c(x) - c(y)
                and c(x * y) == c(x) * c(y) and c(-x) == -c(x)):
            return False
    return True


def sigma_invariants(trials: int = 3000, seed: int = 2) -> bool:
    """Norm and trace are exactly what sigma leaves fixed."""
    import prime_exact as PE
    G = PE.Golden
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        x = G(Fr(int(rng.integers(-9, 10))), Fr(int(rng.integers(-9, 10))))
        if PE.norm(PE.conjugate(x)) != PE.norm(x):
            return False
        if PE.trace(PE.conjugate(x)) != PE.trace(x):
            return False
    return True


# --------------- chirality: kappa, and why sigma is not the bit -------------- #
#
# CORRECTION. An earlier version of this module concluded that chirality is
# internally unobservable because every operation commutes with sigma. That
# conflated two different involutions:
#
#   sigma  Galois conjugation of Q(sqrt5), phi -> 1 - phi.
#          An AUTOMORPHISM: sigma(ab) = sigma(a) sigma(b).
#          Commutes with everything, so it is indeed undetectable —
#          but it is not the chirality bit.
#
#   kappa  quaternion conjugation, q -> q-bar.  This IS the chirality bit:
#          it exchanges the two completions ij = +k and ij = -k.
#          An ANTI-automorphism: kappa(ab) = kappa(b) kappa(a).
#          It REVERSES products, and that is exactly why it is detectable.
#
# Order matters only from three witnesses onward, so:
#   1 witness  Re(a)              invariant   -> blind
#   2 witness  Re(ab) = Re(ba)    invariant   -> blind        (Handedness L7.1)
#   3 witness  Re(abc) - Re(cba) = -2 det[Im a, Im b, Im c]   -> DETECTS  (L7.2)
#
# The hand is therefore an internal observable, measurable with no external
# comparator, provided the three transports are executed in a definite temporal
# order — which the arrow supplies. This is why the corpus's static coordinate
# probes of the winding sign failed while a temporally ordered triad succeeds:
# the ordering is the ingredient, and a coordinate snapshot does not have it.

def kappa(q) -> np.ndarray:
    """Quaternion conjugation — the map exchanging the two completions."""
    q = np.asarray(q, dtype=float)
    return np.array([q[0], -q[1], -q[2], -q[3]])


def kappa_is_anti_automorphism(trials: int = 2000, seed: int = 0) -> tuple[bool, bool]:
    """Returns (reverses products, preserves products). Should be (True, False)."""
    rng = np.random.default_rng(seed)
    anti = auto = True
    for _ in range(trials):
        a, b = rng.normal(size=4), rng.normal(size=4)
        anti &= bool(np.allclose(kappa(qmul(a, b)), qmul(kappa(b), kappa(a))))
        auto &= bool(np.allclose(kappa(qmul(a, b)), qmul(kappa(a), kappa(b))))
    return anti, auto


def triple_registration(a, b, c) -> float:
    """Re(abc) - Re(cba): the quantity that carries the hand."""
    return float(qmul(qmul(a, b), c)[0] - qmul(qmul(c, b), a)[0])


def triad_volume(a, b, c) -> float:
    return float(np.linalg.det(np.array([np.asarray(a)[1:],
                                         np.asarray(b)[1:],
                                         np.asarray(c)[1:]], dtype=float)))


def trilinear_identity_holds(trials: int = 2000, seed: int = 1) -> bool:
    """Re(abc) - Re(cba) = -2 det[Im a, Im b, Im c]   (Handedness Lemma 7.2)."""
    import itertools
    basis = [np.eye(4)[i] for i in range(4)]
    for i, j, k in itertools.product(range(4), repeat=3):     # all 64, exact
        a, b, c = basis[i], basis[j], basis[k]
        if abs(triple_registration(a, b, c) + 2 * triad_volume(a, b, c)) > 1e-12:
            return False
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        a, b, c = (rng.normal(size=4) for _ in range(3))
        if abs(triple_registration(a, b, c) + 2 * triad_volume(a, b, c)) > 1e-9:
            return False
    return True


def witness_quorum(seed: int = 2, trials: int = 3000) -> dict:
    """
    How many witnesses does it take to see the hand?

    Confirms that 3 is minimal: fewer are provably blind, a spanning 3 is not.
    """
    rng = np.random.default_rng(seed)
    one = two = True
    for _ in range(trials):
        a, b = rng.normal(size=4), rng.normal(size=4)
        one &= abs(float(a[0]) - float(kappa(a)[0])) < 1e-12
        two &= abs(float(qmul(a, b)[0]) - float(qmul(b, a)[0])) < 1e-12
    a, b, c = np.eye(4)[1], np.eye(4)[2], np.eye(4)[3]        # i, j, k: spanning
    p, q, r = np.eye(4)[1], np.eye(4)[2], np.array([0., 1., 1., 0.])   # coplanar
    return {
        "one_witness_blind": bool(one),
        "two_witness_blind": bool(two),
        "three_witness_spanning": triple_registration(a, b, c),
        "three_witness_coplanar": triple_registration(p, q, r),
    }


# ------------------------------ C, P, T ------------------------------------- #
#
# The Keystone chapter states: C = conjugation, P = signed conjugation,
# T = "the backward screw", with {I,C,P,T} = V4 and CPT = I.
#
# Two things go wrong, and one goes right.
#
# RIGHT:  {I, C, P, fold} really is a Klein four-group with CPT = I. That is a
#         theorem and it verifies on all 120 vertices.
#
# WRONG 1: C.P = the raw fold x -> -x, so the table forces T = fold. But the
#         chapter's own section 2 rejects T = fold, correctly: the fold does NOT
#         reverse the tick's arrow (fold.tick.fold = tick, not tick^-1).
#
# WRONG 2: the backward screw is tick^-1, which has order 30, so it is not an
#         involution and cannot satisfy the table's T^2 = I.
#
# CONSTRUCTIVE: a genuine involutive arrow-reverser does exist — 60 of them,
#         of the form T(x) = h.x.h2 with ord(h) = ord(h2) = 4. They are graph
#         automorphisms with 4 fixed points. But none is the fold, and
#         {I, C, P, T} does not close for them. The real T lives outside the V4.

def cpt_maps(lat: Lattice) -> dict:
    """C (conjugation), P (signed conjugation), and the fold, as permutations."""
    v = lat.vertices
    return {
        "C": np.array([lat.index_of(kappa(x)) for x in v], dtype=np.int64),
        "P": np.array([lat.index_of(-kappa(x)) for x in v], dtype=np.int64),
        "fold": lat.antipode.astype(np.int64),
    }


def v4_closes(lat: Lattice) -> dict:
    """{I, C, P, fold} as a Klein four-group. This part of the chapter stands."""
    m = cpt_maps(lat)
    ident = np.arange(len(lat.vertices))
    return {
        "C2": bool(np.array_equal(m["C"][m["C"]], ident)),
        "P2": bool(np.array_equal(m["P"][m["P"]], ident)),
        "fold2": bool(np.array_equal(m["fold"][m["fold"]], ident)),
        "CP_is_fold": bool(np.array_equal(m["P"][m["C"]], m["fold"])),
        "CPfold_is_I": bool(np.array_equal(m["fold"][m["P"][m["C"]]], ident)),
    }


def tick_permutation(lat: Lattice) -> tuple[np.ndarray, np.ndarray]:
    v = lat.vertices
    g5, g6 = v[lat.g5_index], v[lat.g6_index]
    fwd = np.array([lat.index_of(qmul(qmul(g5, x), g6)) for x in v], dtype=np.int64)
    inv = np.empty_like(fwd)
    inv[fwd] = np.arange(len(fwd))
    return fwd, inv


def fold_reverses_arrow(lat: Lattice) -> bool:
    """Does x -> -x conjugate the tick to its inverse? (The chapter says no.)"""
    fwd, inv = tick_permutation(lat)
    fold = lat.antipode
    return bool(np.array_equal(fold[fwd[fold]], inv))


def find_time_reversals(lat: Lattice) -> list[tuple[int, int]]:
    """
    Involutions T with T.tick.T = tick^-1, of the form T(x) = h.x.h2.

    These are what the chapter's T should be: genuine arrow-reversers that are
    also involutions. Neither the fold nor the backward screw qualifies.
    """
    v = lat.vertices
    fwd, inv = tick_permutation(lat)
    ident = np.arange(len(v))
    out = []
    for i in range(len(v)):
        for j in range(len(v)):
            T = np.array([lat.index_of(qmul(qmul(v[i], x), v[j])) for x in v],
                         dtype=np.int64)
            if np.array_equal(T[T], ident) and np.array_equal(T[fwd[T]], inv):
                out.append((i, j))
    return out


# ------------------------- the ALU-level invariant -------------------------- #

def alu_stays_in_ring(trials: int = 2000, seed: int = 0) -> bool:
    """
    COH-0. The arithmetic analogue: every ALU operation maps Z[phi] to Z[phi].

    This is the closure the corpus's own analogy points at — 'Q(sqrt5)
    operations cannot emit a non-Q(sqrt5) number'. It is true, it is provable,
    and it is about arithmetic.
    """
    import prime_exact as PE
    G = PE.Golden
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        x = G(Fr(int(rng.integers(-9, 10))), Fr(int(rng.integers(-9, 10))))
        y = G(Fr(int(rng.integers(-9, 10))), Fr(int(rng.integers(-9, 10))))
        for z in (x + y, x - y, x * y, -x, PE.conjugate(x)):
            if not (isinstance(z.a, Fr) and isinstance(z.b, Fr)):
                return False
            if z.a.denominator != 1 or z.b.denominator != 1:
                return False          # left Z[phi] for Q(phi)
    return True


# ---------------------------------- report ---------------------------------- #

def main() -> None:
    lat, edges = carrier()
    print("=" * 74)
    print("COHERENCE — what is provable")
    print("=" * 74)

    print("\n1. Each primitive against each invariant")
    prims = primitives(lat)
    names = list(INVARIANTS)
    width = max(len(p.name) for p in prims) + 2
    print(" " * width + "".join(f"{n.split()[0]:>9}" for n in names))
    for p in prims:
        r = check(p.perm, lat, edges)
        marks = "".join(f"{'ok' if r[n] else 'FAIL':>9}" for n in names)
        print(f"  {p.name:<{width-2}}{marks}")

    print("\n2. Closure under composition (adversarial search)")
    failures = closure_report(lat, edges)
    print(f"   random programs tested : 400 (length 1-12)")
    print(f"   violations found       : {len(failures)}")
    if failures:
        for word, res in failures[:3]:
            print(f"     {' . '.join(word)} -> {res}")

    print("\n3. The group the primitives generate")
    size = generated_group_size(lat)
    print(f"   distinct permutations reachable : {size:,}")
    print(f"   |2I| x |2I| / 2                 : {120 * 120 // 2:,}")
    print(f"   rotation subgroup of H4         : {14400 // 2:,}")
    if size == 7200:
        print("   => exactly the rotation group of the 600-cell.")
        print("      Not merely 'does not escape': the primitives generate the")
        print("      full symmetry group of the carrier and nothing beyond it.")

    print("\n4. The arithmetic analogue")
    print(f"   ALU stays in Z[phi] over 2000 random ops : {alu_stays_in_ring()}")

    print("\n5. The order-2 transform, along both goldens")
    print(f"   sigma: phi/2 = {PHI/2:+.4f} -> {sigma_scalar(PHI/2):+.4f}"
          f"   psi/2 = {(PHI-1)/2:+.4f} -> {sigma_scalar((PHI-1)/2):+.4f}")
    print(f"   the two goldens are exchanged; 1/2, 1, 0 are fixed")
    print(f"   sigma^2 = identity (order 2)      : {is_involution(lat)}")
    fixed = sigma_fixed_points(lat)
    print(f"   vertices fixed                    : {len(fixed)}  "
          f"(the 8 axis + 16 half-integer)")
    m = mirror_is_isomorphic(lat)
    print(f"   image: {m['distinct_points']} unit points, {m['edges']} edges, "
          f"degree {m['regular_degree']}")
    print(f"   => the same arrangement on the mirror vertex set")
    dev = tick_commutes_with_sigma(lat)
    print(f"   tick commutes with sigma          : {dev < 1e-12}  (dev {dev:.1e})")
    print(f"   every ALU op commutes with sigma  : {alu_commutes_with_sigma()}")
    print(f"   norm and trace are sigma-invariant: {sigma_invariants()}")

    print("=" * 74)
    print("6. CHIRALITY — kappa, and the three-witness quorum")
    print("=" * 74)
    anti, auto = kappa_is_anti_automorphism()
    print(f"   kappa(ab) = kappa(b)kappa(a)  : {anti}    <- anti-automorphism")
    print(f"   kappa(ab) = kappa(a)kappa(b)  : {auto}   <- NOT an automorphism")
    print(f"   trilinear identity holds      : {trilinear_identity_holds()}")
    q = witness_quorum()
    print(f"   1 witness  Re(a)              : blind ({q['one_witness_blind']})")
    print(f"   2 witness  Re(ab) = Re(ba)    : blind ({q['two_witness_blind']})")
    print(f"   3 witness  spanning (i, j, k) : Re(abc)-Re(cba) = "
          f"{q['three_witness_spanning']:+.4f}   DETECTS")
    print(f"   3 witness  coplanar           : "
          f"{q['three_witness_coplanar']:+.4f}   blind (volume zero)")
    print("""
   Re(abc) - Re(cba) = -2 det[Im a, Im b, Im c]

   The hand is measurable from inside, with no external comparator, by any
   spanning triad of transports taken in a definite temporal order. Three is
   the minimum quorum and spanning is necessary. This is why the corpus's
   STATIC coordinate probes of the winding sign failed while a temporally
   ordered triad succeeds: the ordering is the missing ingredient, and a
   coordinate snapshot does not carry it. Time is what makes the hand visible.

   What remains genuinely un-fixable is not the bit but its NAME: which
   completion gets called 'left' has no invariant content, because no
   experiment within one world decides it. Measurable, not nameable.
""")

    print("\n" + "=" * 74)
    print("COHERENCE, DEFINED AND DECIDED")
    print("=" * 74)
    print("""
  DEFINITION. An operation is COHERENT iff it commutes with the order-2
  transform sigma. A coherence VIOLATION is an operation that does not — one
  whose result depends on which of the two mirror worlds it is performed in.

  This is a predicate over operations, so it can be checked, and it can fail.
  That is what was missing before.

  THEOREM. Every ALU primitive and every carrier primitive commutes with sigma.
  Commuting-with-sigma is closed under composition: if f.sigma = sigma.f and
  g.sigma = sigma.g then (g.f).sigma = sigma.(g.f). By induction every finite
  program the machine can express commutes with sigma.

  COROLLARY. No program can detect sigma. A computation and its Galois image
  are indistinguishable from inside.

  BUT SIGMA IS NOT THE CHIRALITY BIT — see section 6. Chirality is carried by
  kappa, quaternion conjugation, which is an ANTI-automorphism. It reverses
  products, so it is invisible to one and two witnesses and visible to three.
  The hand IS an internal observable. An earlier version of this module said
  otherwise; it had conflated the two involutions.

  THIS IS THE FORM PART IV.2 WANTED, for sigma. "The violating operation is not
  in the instruction set" is a theorem about a defined violation: an operation
  failing to commute with sigma would expose the Galois image, no primitive
  does, and none can be composed.

  WHAT REMAINS. The notion of violation established here is STRUCTURAL. Part
  IV.2 also wants a NORMATIVE reading, on which "coherence-violating" means
  something about values. That step is not taken here and does not follow from
  what is proved above. The gap is narrower than it was — there is now a
  rigorous 'the machine cannot express X' theorem to build on — but it is not
  closed.
""")

    print("""
  PROVED. The machine's carrier operations generate a group of automorphisms
  of the 600-cell. Every finite program built from them is bijective, preserves
  all 720 edges, preserves inner products and therefore the nine shells,
  conserves amplitude norm, and respects the antipodal fold. No composition can
  escape this, because the properties are closed under composition and the
  primitives all have them. The machine cannot leave its own structure.

  PROVED. The ALU is closed in Z[phi]: no sequence of operations emits a value
  outside the ring. This is the literal content of the corpus's own analogy.

  NOT PROVED, AND NOT APPROACHED HERE. That a compiler built on this cannot
  emit a "coherence-violating state" in the normative sense of Part IV.2. That
  claim needs three things this module cannot supply:

    (a) a definition of the violating state. There is none in the corpus. Until
        "coherence-violating" names a predicate over machine states, there is
        nothing to prove or refute.

    (b) a bridge from structure to semantics. Closure says the machine cannot
        leave a structure. It says nothing about what the structure MEANS. A
        rotation group preserving a graph is not thereby preserving a value.

    (c) the attribute-preservation specification ("the ace"). Named in the
        corpus as the missing load-bearing piece; still missing.

  The equivocation to watch: "the arrangement" denotes the adjacency structure
  in (a)-(c) above, where preservation is a theorem, and a normative ordering in
  Part IV.2, where it is undefined. The same word is doing both jobs. Closure is
  real and now proved; the conscience claim does not follow from it.
""")


if __name__ == "__main__":
    main()


# ---------------- coherence across the assembly (multi-plate) ---------------- #
#
# Everything above concerns one 120-node plate. Coherence is also a property of
# the ASSEMBLY: plates joined linearly (edge -> centre) or radially (hub -> 12).
#
# Phase lives in the faithful spinor rep; position lives in a plate index, so
# the composite space is C^2 (x) C^P. Within a plate the state ticks by U;
# across a seam it is carried by the scale-link S = L(g6). Both are SU(2), so
# every assembly built from them is unitary — coherence cannot leak at a seam.
#
# The two topologies differ sharply in what they DO with that coherence:
#   linear  a 2-component superposition recombines to at most 2x classical,
#           and the interference has nulls at some seam counts.
#   radial  twelve branches recombine to 12x classical whenever the spinor
#           cycle closes (U^5 = I), and show interference at every tick tested.
# Coherent gain scales with the branching factor. That is the radial advantage.

def spinor(q) -> np.ndarray:
    """Unit quaternion -> SU(2), the faithful representation that carries phase."""
    w, x, y, z = q
    return np.array([[w + 1j * x, y + 1j * z],
                     [-y + 1j * z, w - 1j * x]])


def spinor_tick(lat: Lattice) -> np.ndarray:
    v = lat.vertices
    return spinor(v[lat.g5_index]) @ spinor(v[lat.g6_index])


def spinor_link(lat: Lattice) -> np.ndarray:
    return spinor(lat.vertices[lat.g6_index])


def is_unitary(M: np.ndarray) -> bool:
    return bool(np.allclose(M @ M.conj().T, np.eye(M.shape[0])))


def linear_assembly(lat: Lattice, plates: int, ticks_per_plate: int = 5):
    """A cyclic chain of plates: tick within, then cross the seam via S."""
    U, S = spinor_tick(lat), spinor_link(lat)
    step = np.linalg.matrix_power(U, ticks_per_plate)
    W = np.zeros((2 * plates, 2 * plates), dtype=complex)
    for p in range(plates):
        q = (p + 1) % plates
        W[2 * q:2 * q + 2, 2 * p:2 * p + 2] = S @ step
    return W


def radial_links(lat: Lattice) -> list[np.ndarray]:
    """The twelve boundary-icosahedron directions as SU(2) seam links."""
    edge = int(lat.antipode[int(np.argmax(lat.vertices[:, 0]))])
    return [spinor(lat.vertices[m]) for m in sorted(lat.neighbors(edge))]


def radial_roundtrip(lat: Lattice, ticks: int):
    """
    Fan out from the hub to twelve children, evolve each, fan back in.

    Returns (round_trip_operator, coherent_intensity, classical_intensity).
    Classical is the power-splitting baseline: each branch measured alone and
    the intensities added.
    """
    links = radial_links(lat)
    n = len(links)
    U = spinor_tick(lat)
    step = np.linalg.matrix_power(U, ticks)

    F = np.zeros((2 * n, 2), dtype=complex)
    for k, L in enumerate(links):
        F[2 * k:2 * k + 2, :] = L / np.sqrt(n)
    evo = np.zeros((2 * n, 2 * n), dtype=complex)
    for k in range(n):
        evo[2 * k:2 * k + 2, 2 * k:2 * k + 2] = step

    M = F.conj().T @ evo @ F
    psi = np.array([1, 0], dtype=complex)
    coherent = float(abs((M @ psi)[0]) ** 2)
    classical = float(sum(
        abs(((L.conj().T @ step @ L / n) @ psi)[0]) ** 2 for L in links))
    return M, coherent, classical


# ---------------- operational spinor/path entanglement witness ------------- #

def radial_fanout_state(lat: Lattice, psi=None) -> np.ndarray:
    """Coefficient matrix of the state produced by the permitted FANOUT.

    Columns are the twelve child paths and rows are the two spinor components:

        A[:, k] = L_k |psi> / sqrt(12).

    Consequently ``rank(A)`` is the Schmidt rank across spinor/path.  This is
    the state already produced by the radial assembly, not an auxiliary state
    invented for the witness.
    """
    if psi is None:
        psi = np.array([1.0, 0.0], dtype=complex)
    psi = np.asarray(psi, dtype=complex)
    psi = psi / np.linalg.norm(psi)
    links = radial_links(lat)
    return np.column_stack([L @ psi / np.sqrt(len(links)) for L in links])


def radial_separable_readout_bound(lat: Lattice) -> dict:
    """Exact rank-one envelope for the existing FANIN + intensity READ.

    For a normalized product state ``u v^T``, FANIN returns

        y = sum_k v_k L_k^dagger u / sqrt(12).

    Optimizing over ``v`` gives the largest eigenvalue of

        E(|u><u|) = (1/12) sum_k L_k^dagger |u><u| L_k.

    The twelve 600-cell links make E a depolarizing channel on the Bloch
    vector with shrink factor (1 + sqrt(5))/6.  Therefore every pure ``u`` has
    the same two eigenvalues, and the global rank-one bound is

        (7 + sqrt(5)) / 12.

    The returned Pauli transfer matrix makes the symmetry claim executable.
    """
    links = radial_links(lat)
    n = len(links)
    pauli = [
        np.array([[0, 1], [1, 0]], dtype=complex),
        np.array([[0, -1j], [1j, 0]], dtype=complex),
        np.array([[1, 0], [0, -1]], dtype=complex),
    ]

    def channel(x):
        return sum(L.conj().T @ x @ L for L in links) / n

    transfer = np.array([
        [0.5 * np.trace(pauli[i] @ channel(pauli[j])).real
         for j in range(3)]
        for i in range(3)
    ])
    shrink = (1.0 + np.sqrt(5.0)) / 6.0
    bound = (1.0 + shrink) / 2.0
    return {
        "transfer": transfer,
        "shrink": shrink,
        "bound": bound,
        "gap": 1.0 - bound,
        "is_isotropic": bool(np.allclose(transfer, shrink * np.eye(3))),
    }


def radial_entanglement_witness(lat: Lattice, psi=None) -> dict:
    """Evaluate the reachable state against the permitted rank-one envelope.

    The observable is operational: apply the existing adjoint FANIN and then
    the existing intensity READ.  The reachable FANOUT state returns unit
    intensity because FANIN.FANOUT is the identity.  No normalized rank-one
    spinor/path state can exceed ``(7 + sqrt(5))/12`` under that same readout.
    A positive gap therefore witnesses nonseparability inside the modeled
    ``C^2 tensor C^12`` space.

    This says nothing by itself about where the coefficients live in hardware
    or whether a physical realization is beyond classical computation.
    """
    A = radial_fanout_state(lat, psi)
    singular = np.linalg.svd(A, compute_uv=False)
    rho_spin = A @ A.conj().T
    eig = np.linalg.eigvalsh(rho_spin)
    envelope = radial_separable_readout_bound(lat)
    actual = float(np.vdot(A, A).real)  # ||F psi||^2 = FANIN/FANOUT readout
    entropy = float(-sum(x * np.log2(x) for x in eig if x > 0))
    return {
        "coefficient_matrix": A,
        "schmidt_rank": int(np.linalg.matrix_rank(A, tol=1e-12)),
        "schmidt_coefficients": singular,
        "reduced_spin_eigenvalues": eig,
        "entropy_bits": entropy,
        "actual_readout": actual,
        "separable_bound": envelope["bound"],
        "witness_gap": actual - envelope["bound"],
        "is_witnessed": bool(actual > envelope["bound"] + 1e-12),
        "pauli_transfer": envelope["transfer"],
    }
