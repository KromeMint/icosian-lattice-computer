"""String Mathematics on the carrier clock loops.

The bridge is the operator identity

    h_r^(j) = M_(j+1) (E - rI) M_j

where the carrier permutation supplies the shift ``E`` and the exact golden
ALU supplies the relationship.  Values are placed in reverse tick order so
one forward carrier routing step brings each successor to the node holding its
current term.  A validity field shortens the finite string at every lineage
step and prevents the carrier's 30-cycle from wrapping the tail into the head.

This is intentionally distinct from ``C(q)=g5*q*g6`` acting on a value.  Here
the group action on carrier *positions* is used as the shift operator on a
field over those positions.  ``M_j`` is the validity mask at lineage depth j;
it is what makes this an open finite relation rather than a global eigenvector
of the closed 30-cycle.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_MACHINE = _ROOT / "machine"
_ORACLE = _ROOT / "sim" / "generated" / "carrier_oracle.json"
if str(_MACHINE) not in sys.path:
    sys.path.insert(0, str(_MACHINE))

import prime_exact as PE


Golden = PE.Golden
ZERO = Golden(0)
ONE = Golden(1)


class Relationship(str, Enum):
    DIFFERENCE = "difference"
    SUM = "sum"
    RATIO = "ratio"
    PRODUCT = "product"
    TUNED = "tuned"


@dataclass(frozen=True)
class CarrierField:
    values: tuple[Golden, ...]
    valid: tuple[bool, ...]
    lengths: tuple[int, int, int, int]


@dataclass(frozen=True)
class RowReading:
    values: tuple[Golden, ...]
    constant: bool
    identity: Golden
    equality_row: bool
    common_ratio: Golden | None
    equality_statement: str

    @property
    def identity_row(self) -> bool:
        """Compatibility spelling: an identity row is an equality certificate."""
        return self.equality_row


def _oracle() -> tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]:
    data = json.loads(_ORACLE.read_text())
    return (tuple(data["tick"]),
            tuple(tuple(loop) for loop in data["clock_loops"]))


TICK, LOOPS = _oracle()


def encode(strings) -> CarrierField:
    """Place up to four strings, one on each 30-cycle, in reverse tick order."""
    strings = [tuple(PE.asg(x) for x in row) for row in strings]
    if len(strings) > len(LOOPS):
        raise ValueError("the carrier has four independent clock loops")
    if any(len(row) > 30 for row in strings):
        raise ValueError("one carrier loop holds at most 30 values")

    values = [ZERO for _ in range(120)]
    valid = [False] * 120
    lengths = [0, 0, 0, 0]
    for lane, row in enumerate(strings):
        loop = LOOPS[lane]
        lengths[lane] = len(row)
        for index, value in enumerate(row):
            node = loop[(-index) % len(loop)]
            values[node] = value
            valid[node] = True
    return CarrierField(tuple(values), tuple(valid), tuple(lengths))


def route_tick(field: CarrierField) -> CarrierField:
    """Push a scalar field through the generated physical carrier permutation."""
    values = [ZERO for _ in range(120)]
    valid = [False] * 120
    for source, destination in enumerate(TICK):
        values[destination] = field.values[source]
        valid[destination] = field.valid[source]
    return CarrierField(tuple(values), tuple(valid), field.lengths)


def _relate(a: Golden, b: Golden, relationship: Relationship,
            tuning: Golden | None) -> Golden:
    if relationship is Relationship.DIFFERENCE:
        return b - a
    if relationship is Relationship.SUM:
        return a + b
    if relationship is Relationship.RATIO:
        if a.is_zero():
            raise ZeroDivisionError("ratio lineage is partial at a zero parent term")
        return b * a.recip()
    if relationship is Relationship.PRODUCT:
        return a * b
    if relationship is Relationship.TUNED:
        if tuning is None:
            raise ValueError("a tuned lineage requires its tuning")
        return b - tuning * a
    raise ValueError(relationship)


def step(field: CarrierField, relationship: Relationship,
         tuning: Golden | None = None) -> CarrierField:
    """One carrier shift plus one local relationship operation."""
    relationship = Relationship(relationship)
    shifted = route_tick(field)
    values = [ZERO for _ in range(120)]
    valid = [False] * 120
    lengths = []
    for lane, old_length in enumerate(field.lengths):
        new_length = max(0, old_length - 1)
        lengths.append(new_length)
        loop = LOOPS[lane]
        for index in range(new_length):
            node = loop[(-index) % len(loop)]
            if not (field.valid[node] and shifted.valid[node]):
                raise AssertionError("validity field broke finite-lineage adjacency")
            values[node] = _relate(field.values[node], shifted.values[node],
                                   relationship, tuning)
            valid[node] = True
    return CarrierField(tuple(values), tuple(valid), tuple(lengths))


def lineage(strings, relationship: Relationship, *, tuning=None,
            levels: int | None = None) -> list[CarrierField]:
    """Return base field followed by every requested carrier-derived level."""
    tuning = None if tuning is None else PE.asg(tuning)
    out = [encode(strings)]
    remaining = max(out[0].lengths) - 1 if levels is None else levels
    for _ in range(max(0, remaining)):
        out.append(step(out[-1], relationship, tuning))
    return out


def decode(field: CarrierField, lane: int = 0) -> tuple[Golden, ...]:
    if lane not in range(4):
        raise ValueError("lane must be 0..3")
    loop = LOOPS[lane]
    return tuple(field.values[loop[(-i) % len(loop)]]
                 for i in range(field.lengths[lane]))


def identity_for(relationship: Relationship) -> Golden:
    relationship = Relationship(relationship)
    return ONE if relationship in (Relationship.RATIO, Relationship.PRODUCT) else ZERO


def equality_statement(relationship: Relationship,
                       tuning: Golden | None = None) -> str:
    """The relation certified on the valid adjacent window."""
    relationship = Relationship(relationship)
    if relationship is Relationship.DIFFERENCE:
        return "E(W) = W on valid pairs"
    if relationship is Relationship.SUM:
        return "E(W) = -W on valid pairs"
    if relationship is Relationship.RATIO:
        return "E(W) = W on valid pairs"
    if relationship is Relationship.PRODUCT:
        return "E(W) = inverse(W) on valid pairs"
    if tuning is None:
        return "E(W) = r*W on valid pairs"
    return f"E(W) = ({tuning!r})*W on valid pairs"


def _common_ratio(row: tuple[Golden, ...]) -> Golden | None:
    """Return the exact adjacent ratio when the row carries one."""
    if len(row) < 2 or row[0].is_zero():
        return None
    ratio = row[1] * row[0].recip()
    for a, b in zip(row[1:], row[2:]):
        if a.is_zero() or b * a.recip() != ratio:
            return None
    return ratio


def read_row(field: CarrierField, relationship: Relationship,
             lane: int = 0, tuning=None) -> RowReading:
    """Read structure, not a universal halt condition.

    A singleton is never certified as constant or terminal: every finite
    sample bottoms out at one value, so it carries no evidence of either.
    """
    row = decode(field, lane)
    enough = len(row) >= 2
    constant = enough and all(x == row[0] for x in row[1:])
    identity = identity_for(relationship)
    equality_row = enough and all(x == identity for x in row)
    tuning = None if tuning is None else PE.asg(tuning)
    return RowReading(row, constant, identity, equality_row,
                      _common_ratio(row),
                      equality_statement(relationship, tuning))


def reconstruct_parent(child, anchor, relationship: Relationship):
    """Rebuild one parent row from one anchor for any of the four relations."""
    relationship = Relationship(relationship)
    parent = [PE.asg(anchor)]
    for term in (PE.asg(x) for x in child):
        a = parent[-1]
        if relationship is Relationship.DIFFERENCE:
            parent.append(term + a)
        elif relationship is Relationship.SUM:
            parent.append(term - a)
        elif relationship is Relationship.RATIO:
            parent.append(term * a)
        elif relationship is Relationship.PRODUCT:
            if a.is_zero():
                raise ZeroDivisionError("product reconstruction is partial at zero")
            parent.append(term * a.recip())
        else:
            raise ValueError("use a relationship-specific inverse for tuned comparison")
    return tuple(parent)
