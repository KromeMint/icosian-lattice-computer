"""Exact bridge from a PRIME ledger to the holonomic carrier operator.

This module deliberately implements the smallest contract that the current
machine can honestly satisfy:

    ledger + candidate -> exact imbalance -> carrier datum -> C^t -> read zero

``C(q) = g5*q*g6`` is invertible.  It transports an already computed ledger
imbalance; it does not relax a non-zero imbalance to zero.  Keeping that fact
in the API prevents the compiler from silently substituting adjacency flow or
host Newton iteration for the carrier tick.

All arithmetic is exact in Q(phi).  A balanced ledger is the additive zero of
that field, and the carrier readout tests that zero without a tolerance.
"""
from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from fractions import Fraction as Fr
from pathlib import Path


_HERE = Path(__file__).resolve().parent
_MACHINE = _HERE.parent / "machine"
if str(_MACHINE) not in sys.path:
    sys.path.insert(0, str(_MACHINE))

import prime_exact as PE
import Lattice_Machine_emulator as LM


Golden = PE.Golden
Ledger = PE.Ledger
Quaternion = tuple[Golden, Golden, Golden, Golden]

ZERO = Golden(0)
ONE = Golden(1)


def _g(a=0, b=0, denominator=1) -> Golden:
    """Construct ``(a + b*phi) / denominator`` exactly."""
    return Golden(Fr(a, denominator), Fr(b, denominator))


# The exact pair used by golden_tick.sv and Lattice_geometry_generator.py.
# These are not the convenient Hurwitz generator used by the old v6 note.
G5: Quaternion = (_g(0, -1, 2), _g(-1, 0, 2),
                  _g(1, -1, 2), ZERO)
G6: Quaternion = (_g(1, 0, 2), _g(0, -1, 2),
                  ZERO, _g(1, -1, 2))


def qadd(p: Quaternion, q: Quaternion) -> Quaternion:
    return tuple(a + b for a, b in zip(p, q))  # type: ignore[return-value]


def qmul(p: Quaternion, q: Quaternion) -> Quaternion:
    """Hamilton product over Q(phi)."""
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return (
        pw * qw - px * qx - py * qy - pz * qz,
        pw * qx + px * qw + py * qz - pz * qy,
        pw * qy - px * qz + py * qw + pz * qx,
        pw * qz + px * qy - py * qx + pz * qw,
    )


def qconjugate(q: Quaternion) -> Quaternion:
    w, x, y, z = q
    return w, -x, -y, -z


def qis_zero(q: Quaternion) -> bool:
    return all(x.is_zero() for x in q)


def carrier_tick(q: Quaternion) -> Quaternion:
    """The actual chip operator C(q)=g5*q*g6, not adjacency transport."""
    return qmul(qmul(G5, q), G6)


def carrier_evolve(q: Quaternion, ticks: int) -> Quaternion:
    if ticks < 0:
        raise ValueError("ticks must be non-negative")
    for _ in range(ticks):
        q = carrier_tick(q)
    return q


def seam_value(x: Golden) -> Golden:
    """Exact plate seam f(a,b)=(a,a-b): sigma followed by phi^2."""
    return Golden(x.a, x.a - x.b)


def seam(q: Quaternion) -> Quaternion:
    return tuple(seam_value(x) for x in q)  # type: ignore[return-value]


def encode_imbalance(value: Golden) -> Quaternion:
    """Put a ledger imbalance in the scalar carrier lane."""
    return value, ZERO, ZERO, ZERO


@dataclass(frozen=True)
class BridgeResult:
    candidate: Golden
    imbalance: Golden
    encoded: Quaternion
    carried: Quaternion
    ticks: int
    seams: int

    @property
    def balanced(self) -> bool:
        """Exact carrier-side halt predicate; no float and no tolerance."""
        return qis_zero(self.carried)


@dataclass(frozen=True)
class ALUBridgePlan:
    """A polynomial ledger lowered to the arithmetic subset of the golden ISA."""
    left_source: str
    right_source: str
    instructions: tuple[tuple, ...]
    imbalance_register: int


class _Lowering:
    """Small, auditable expression-to-golden-ISA lowering pass."""

    def __init__(self):
        self.instructions: list[tuple] = []
        self.next_register = 1  # r0 is the candidate x

    def register(self) -> int:
        if self.next_register >= LM.Lattice.N_REGS:
            raise ValueError("ledger expression exceeds the 32-register ISA")
        out = self.next_register
        self.next_register += 1
        return out

    def constant(self, a, b=0) -> int:
        out = self.register()
        self.instructions.append(("LOADI", out, Fr(a), Fr(b)))
        return out

    def expression(self, node: ast.AST) -> int:
        if isinstance(node, ast.Name):
            if node.id == "x":
                return 0
            if node.id == "phi":
                return self.constant(0, 1)
            raise ValueError(f"unsupported name {node.id!r}")
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return self.constant(Fr(str(node.value)))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            src = self.expression(node.operand)
            out = self.register()
            self.instructions.append(("GNEG", out, src))
            return out
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
            left = self.expression(node.left)
            right = self.expression(node.right)
            out = self.register()
            opcode = {ast.Add: "GADD", ast.Sub: "GSUB", ast.Mult: "GMUL"}[type(node.op)]
            self.instructions.append((opcode, out, left, right))
            return out
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if (isinstance(node.right, ast.UnaryOp)
                    and isinstance(node.right.op, ast.USub)
                    and isinstance(node.right.operand, ast.Constant)
                    and isinstance(node.right.operand.value, int)):
                raise ValueError("negative powers require a reciprocal opcode")
            if not isinstance(node.right, ast.Constant) or not isinstance(node.right.value, int):
                raise ValueError("power must be a non-negative integer literal")
            exponent = node.right.value
            if exponent < 0:
                raise ValueError("negative powers require a reciprocal opcode")
            if exponent == 0:
                return self.constant(1)
            base = self.expression(node.left)
            out = base
            for _ in range(1, exponent):
                product = self.register()
                self.instructions.append(("GMUL", product, out, base))
                out = product
            return out
        raise ValueError(f"unsupported ledger syntax: {ast.dump(node, include_attributes=False)}")


def _parse_expression(source: str) -> ast.AST:
    # PRIME writes exponentiation as ^; Python's AST uses **.
    return ast.parse(source.replace("^", "**"), mode="eval").body


def compile_ledger(left_source: str, right_source: str) -> ALUBridgePlan:
    """Lower a polynomial PRIME ledger to exact golden-ALU instructions."""
    lowering = _Lowering()
    left = lowering.expression(_parse_expression(left_source))
    right = lowering.expression(_parse_expression(right_source))
    imbalance = lowering.register()
    lowering.instructions += [("GSUB", imbalance, left, right), ("HALT",)]
    return ALUBridgePlan(left_source, right_source,
                         tuple(lowering.instructions), imbalance)


def execute_plan(plan: ALUBridgePlan, candidate: Golden, *, ticks: int = 1,
                 seams: int = 0) -> BridgeResult:
    """Execute the ALU lowering, then cross the actual holonomic carrier."""
    machine = LM.Lattice()
    machine.reg[0] = (candidate.a, candidate.b)
    LM.run(list(plan.instructions), machine)
    a, b = machine.reg[plan.imbalance_register]
    imbalance = Golden(a, b)
    encoded = encode_imbalance(imbalance)
    carried = carrier_evolve(encoded, ticks)
    for _ in range(seams):
        carried = seam(carried)
    return BridgeResult(candidate, imbalance, encoded, carried, ticks, seams)


def run_candidate(ledger: Ledger, candidate: Golden, *, ticks: int = 1,
                  seams: int = 0) -> BridgeResult:
    """Compile and execute one exact candidate through the carrier contract."""
    if seams < 0:
        raise ValueError("seams must be non-negative")
    imbalance = ledger.imbalance(candidate)
    encoded = encode_imbalance(imbalance)
    carried = carrier_evolve(encoded, ticks)
    for _ in range(seams):
        carried = seam(carried)
    return BridgeResult(candidate, imbalance, encoded, carried, ticks, seams)


def run_candidates(ledger: Ledger, candidates, *, ticks: int = 1,
                   seams: int = 0) -> list[BridgeResult]:
    return [run_candidate(ledger, PE.asg(x), ticks=ticks, seams=seams)
            for x in candidates]


def bridge_scope() -> str:
    """Machine-readable/plain statement of what this bridge establishes."""
    return (
        "exact ledger evaluation -> Q(phi) carrier encoding -> "
        "C=g5*q*g6 transport -> exact zero readout; C transports balance "
        "but does not solve a nonzero ledger"
    )
