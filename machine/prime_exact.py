"""
PRIME — exact root recovery in Z[phi] via the Galois conjugate.

THE PROBLEM
-----------
`relax()` in PRIME_interpreter.py starts from a rational injection and iterates
with rational coefficients, so every iterate stays in Q. When the true root is
irrational-but-in-ring (phi itself, say) the iteration converges toward it and
never arrives; `relax` then reports success from a floating-point tolerance
rather than an exact zero. The rational iterates are ratios of Fibonacci
numbers — correct convergents, wrong ring.

THE FIX — and why it is the framework's own mechanism
-----------------------------------------------------
The inter-scale map (edge <-> centre, 2/phi <-> 2phi, ratio phi^2) is scale-by-
phi^2 composed with Galois conjugation of Q(sqrt5): phi <-> 1 - phi. That
conjugation is exactly what makes exact recovery possible, because for
x = a + b*phi with rational a, b:

    conj(x) = a + b(1 - phi) = (a + b) - b*phi
    x + conj(x) = 2a + b                    <- rational (the trace)
    x - conj(x) = b(2phi - 1) = b*sqrt5     <- b is rational
    x * conj(x) = a^2 + ab - b^2            <- rational (the norm)

So a and b are recoverable in closed form from a root and its conjugate. And
the conjugate is not something extra to compute: for a ledger with rational
coefficients it is ANOTHER ROOT of the same ledger — the second foot that
multi-injection already finds, the fold-image the corpus describes.

The fold hands you the conjugate; the conjugate hands you exactness.

Every candidate produced here is confirmed by exact substitution in Z[phi]
before being reported. Nothing is accepted on a tolerance.

NOT EVERY LEDGER HAS AN ANSWER HERE
-----------------------------------
Q(phi) = Q(sqrt5) is one specific quadratic field. `x^2 = 2` has no solution in
it — sqrt2 generates a different field. Such a ledger is reported honestly as
having no exact representation rather than being handed back a rational
approximant labelled 'balanced'.
"""
from __future__ import annotations

import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

# Import the language runtime without triggering its __main__ demos.
_src = (_HERE / "PRIME_interpreter.py").read_text().split("if __name__")[0]
_ns: dict = {}
exec(compile(_src, str(_HERE / "PRIME_interpreter.py"), "exec"), _ns)

Golden = _ns["Golden"]
Ledger = _ns["Ledger"]
make_expr = _ns["make_expr"]
relax = _ns["relax"]
asg = _ns["asg"]

PHI = (1.0 + math.sqrt(5.0)) / 2.0
SQRT5 = math.sqrt(5.0)
DEFAULT_MAX_DEN = 10 ** 6


# --------------------------- the Galois structure --------------------------- #

def conjugate(x: Golden) -> Golden:
    """phi -> 1 - phi. The Galois automorphism of Q(sqrt5)."""
    return Golden(x.a + x.b, -x.b)


def trace(x: Golden) -> Fr:
    """x + conj(x) = 2a + b. Always rational."""
    return 2 * x.a + x.b


def norm(x: Golden) -> Fr:
    """x * conj(x) = a^2 + ab - b^2. Always rational."""
    return x.a * x.a + x.a * x.b - x.b * x.b


def is_rational(x: Golden) -> bool:
    return x.b == 0


# ------------------------------- recovery ----------------------------------- #

def from_conjugate_pair(r1: float, r2: float,
                        max_den: int = DEFAULT_MAX_DEN) -> Golden | None:
    """
    Recover a + b*phi from a numeric root and its numeric Galois conjugate.

        b = (r1 - r2) / sqrt5          a = ((r1 + r2) - b) / 2

    Returns None if either component fails to rationalise cleanly.
    """
    b = Fr(float(r1 - r2) / SQRT5).limit_denominator(max_den)
    a = Fr(float(r1 + r2) - float(b)).limit_denominator(max_den) / 2
    cand = Golden(a, b)
    # cheap sanity check before the caller does the exact one
    if abs(cand.val() - float(r1)) > 1e-6:
        return None
    return cand


def from_single_value(r: float, max_b: int = 64,
                      max_den: int = DEFAULT_MAX_DEN) -> list[Golden]:
    """
    Candidates for a lone numeric root, when no conjugate partner is available.

    Sweeps small integer b and rationalises a = r - b*phi. Bounded and cheap;
    the caller still verifies exactly, so a wrong guess costs nothing.
    """
    out = []
    for b_int in range(-max_b, max_b + 1):
        a = Fr(float(r) - b_int * PHI).limit_denominator(max_den)
        out.append(Golden(a, Fr(b_int)))
    # smallest height first: the intended answer is almost always small
    out.sort(key=lambda g: (abs(g.b), abs(g.a.denominator), abs(g.a.numerator)))
    return out


def verify(ledger: Ledger, x: Golden) -> bool:
    """Exact substitution in Z[phi]. No tolerance anywhere."""
    try:
        return ledger.imbalance(x).is_zero()
    except Exception:
        return False


# ------------------------------ the solver ---------------------------------- #

class ExactResult:
    """
    Outcome of an exact solve.

    status is one of:
        'exact'        - an element of Q(phi) that satisfies the ledger exactly
        'approximate'  - converged numerically; no exact element found
        'unbalanced'   - did not converge
    """

    def __init__(self, status: str, value, ticks: int, approx: float | None = None):
        self.status = status
        self.value = value
        self.ticks = ticks
        self.approx = approx

    @property
    def exact(self) -> bool:
        return self.status == "exact"

    def __repr__(self) -> str:
        if self.exact:
            return f"<exact {self.value!r} = {self.value.val():.12f}>"
        return f"<{self.status} ~{self.approx:.12f}>"


def solve(ledger: Ledger, injections, dL=None, max_ticks: int = 300,
          max_den: int = DEFAULT_MAX_DEN) -> list[ExactResult]:
    """
    Relax from each injection, then recover exact roots where they exist.

    Numeric relaxation locates the roots; the Galois structure converts them to
    exact ring elements; exact substitution confirms them.
    """
    numeric = []
    for x0 in injections:
        x, ticks, _trace, converged = relax(ledger, x0, dL, max_ticks)
        numeric.append((x, ticks, converged))

    values = [float(x.val()) for x, _t, ok in numeric if ok]
    results: list[ExactResult] = []

    for x, ticks, converged in numeric:
        if not converged:
            results.append(ExactResult("unbalanced", x, ticks, float(x.val())))
            continue

        r = float(x.val())

        # 1. already exact (rational roots land here immediately)
        if verify(ledger, x):
            results.append(ExactResult("exact", x, ticks, r))
            continue

        # 2. a clean rational the iteration merely approached
        rational = Golden(Fr(r).limit_denominator(max_den), Fr(0))
        if verify(ledger, rational):
            results.append(ExactResult("exact", rational, ticks, r))
            continue

        # 3. the Galois conjugate — another root of the same ledger.
        found = None
        for other in values:
            if abs(other - r) < 1e-12:
                continue
            cand = from_conjugate_pair(r, other, max_den)
            if cand is not None and verify(ledger, cand):
                found = cand
                break
        if found is not None:
            results.append(ExactResult("exact", found, ticks, r))
            continue

        # 4. no partner available: bounded sweep, still exactly verified
        for cand in from_single_value(r, max_den=max_den):
            if verify(ledger, cand):
                found = cand
                break
        if found is not None:
            results.append(ExactResult("exact", found, ticks, r))
        else:
            results.append(ExactResult("approximate", x, ticks, r))

    return results


def solve_source(text: str) -> list[ExactResult]:
    """Run a PRIME program and return exact results."""
    import re
    ledger = dL = None
    injections: list = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("ledger"):
            m = re.match(r"ledger\s+(\w+)\s*:\s*(.+?)\s*=\s*(.+)", line)
            ledger = Ledger(make_expr(m.group(2)), make_expr(m.group(3)), m.group(1))
        elif line.startswith("deriv"):
            dL = make_expr(line.split(":", 1)[1])
        elif line.startswith("inject"):
            injections = [Fr(v.strip()) for v in line[6:].split(",")]
    if ledger is None:
        raise ValueError("program defines no ledger")
    return solve(ledger, injections or [Fr(0)], dL)


if __name__ == "__main__":
    print("=" * 72)
    print("PRIME exact solve — recovery in Z[phi] via the Galois conjugate")
    print("=" * 72)

    cases = [
        ("linear      3*x = 12", """
            ledger lin : 3*x = 12
            deriv : 3
            inject 0
        """),
        ("golden      x^2 = 1 + x", """
            ledger gold : x^2 = 1 + x
            deriv : 2*x - 1
            inject 1, -1
        """),
        ("quadratic   x^2 + 6 = 5*x", """
            ledger quad : x^2 + 6 = 5*x
            deriv : 2*x - 5
            inject 0, 1, 4, 10
        """),
        ("outside     x^2 = 2", """
            ledger sqrt : x^2 = 2
            deriv : 2*x
            inject 1, -1
        """),
    ]

    for label, src in cases:
        print(f"\n{label}")
        for res in solve_source(src):
            if res.exact:
                print(f"   EXACT        x = {res.value!r:<24} = {res.value.val():.12f}"
                      f"   ({res.ticks} ticks)")
            else:
                print(f"   {res.status.upper():<12} x ~ {res.approx:.12f}"
                      f"   no element of Q(phi) satisfies this ledger")

    print("\nEvery 'EXACT' above was confirmed by substitution in Z[phi],")
    print("not by a tolerance. 'x^2 = 2' is reported honestly: sqrt2 lies in")
    print("Q(sqrt2), a different quadratic field, so the ring cannot hold it.")
