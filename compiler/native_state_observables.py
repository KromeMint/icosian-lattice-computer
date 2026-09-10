"""Ancillary exact observables of the native golden-quaternion carrier datum.

This module deliberately does *not* call a complex coefficient painted on a
node "amplitude".  The implemented holonomic machine stores four
``a+b*phi`` component numerators and a dyadic denominator exponent ``s``.
These routines expose quantities that are actually defined by that state. They
do not define or audit String value semantics; that earlier audit target was
misidentified and is disposed in ``NATIVE_AMPLITUDE_AUDIT.md``.

The full quaternion norm is a candidate magnitude observable, not yet a
probability rule.  Calling it amplitude would require a preparation and
readout contract that the integrated architecture does not presently contain.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path


_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_MACHINE = _ROOT / "machine"
_VERTICES = _ROOT / "sim" / "generated" / "vertices.hex"
if str(_MACHINE) not in sys.path:
    sys.path.insert(0, str(_MACHINE))

import prime_exact as PE


Golden = PE.Golden
ZERO = Golden(0)


@dataclass(frozen=True)
class NativeState:
    """Four golden quaternion numerators over the dyadic denominator 2**s."""

    q: tuple[Golden, Golden, Golden, Golden]
    s: int = 0


def _signed32(word: str) -> int:
    value = int(word, 16)
    return value - (1 << 32) if value & (1 << 31) else value


def carrier_states() -> tuple[NativeState, ...]:
    """Load the 120 generated carrier vertices in their exact machine encoding."""
    out = []
    for line in _VERTICES.read_text().splitlines():
        words = [_signed32(w) for w in line.split()]
        if len(words) != 8:
            raise ValueError("carrier vertex must contain four golden pairs")
        out.append(NativeState(tuple(Golden(words[k], words[k + 1])
                                           for k in range(0, 8, 2)), 1))
    if len(out) != 120:
        raise ValueError("carrier must contain 120 vertices")
    return tuple(out)


def numerator_norm(state: NativeState) -> Golden:
    """Sum q_i**2 before the state's dyadic denominator is applied."""
    total = ZERO
    for component in state.q:
        total = total + component * component
    return total


def physical_norm(state: NativeState) -> Golden:
    """Exact quaternion norm after interpreting q as q_num / 2**s."""
    scale = Golden(2 ** (2 * state.s))
    return numerator_norm(state) * scale.recip()


def phi_part(value: Golden):
    """Coefficient of phi in an exact golden value."""
    return value.b


def seam(state: NativeState) -> NativeState:
    """RTL seam pair map f(a,b)=(a,a-b), independently on four components."""
    return NativeState(tuple(Golden(x.a, x.a - x.b) for x in state.q), state.s)


def dyadic_normalize_once(state: NativeState) -> NativeState:
    """Mirror golden_norm: divide even numerators and decrement s."""
    lanes = [v for x in state.q for v in (x.a, x.b)]
    if all(v.denominator == 1 and int(v) % 2 == 0 for v in lanes) \
            and any(v != 0 for v in lanes):
        return NativeState(tuple(Golden(x.a / 2, x.b / 2) for x in state.q),
                           state.s - 1)
    return state
