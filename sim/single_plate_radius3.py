#!/usr/bin/env python3
"""Single-plate logical radius-3 folded proof.

This is deliberately an amplitude-preserving *fold model*, not a claim that
three physical registers can represent arbitrary independent descendants.  A
fold bucket represents four branch-equivalent children by their common value
and multiplicity.  The proof checks the exact symmetric case and exposes the
information-loss boundary for asymmetric phases.
"""
from __future__ import annotations

from dataclasses import dataclass
import cmath
import math

BRANCHING = 12
DEPTH = 3
FULL_SLOTS = 6
FOLDED_SLOTS = 3
FOLD_WIDTH = BRANCHING // FOLDED_SLOTS  # 4 children per folded bucket


@dataclass(frozen=True)
class FoldBucket:
    value: complex
    multiplicity: int


def full_radius3(value: complex) -> list[complex]:
    """Materialize the reference tree's leaf state (12^3 = 1728 leaves)."""
    leaves = [value]
    for _ in range(DEPTH):
        leaves = [x / math.sqrt(BRANCHING) for x in leaves for _ in range(BRANCHING)]
    return leaves


def folded_radius3(value: complex) -> list[FoldBucket]:
    """Three buckets carry the 12-way fanout when every branch is equivalent."""
    buckets = [FoldBucket(value / math.sqrt(BRANCHING), FOLD_WIDTH)
               for _ in range(FOLDED_SLOTS)]
    # Each subsequent generation preserves equivalence and only multiplies
    # represented multiplicity; no descendant list is allocated.
    for _ in range(DEPTH - 1):
        buckets = [FoldBucket(b.value / math.sqrt(BRANCHING),
                              b.multiplicity * BRANCHING)
                   for b in buckets]
    return buckets


def folded_readout(buckets: list[FoldBucket]) -> complex:
    """Coherent fan-in of folded buckets."""
    return sum(b.value * b.multiplicity for b in buckets)


def main() -> None:
    full = full_radius3(1 + 0j)
    folded = folded_radius3(1 + 0j)
    full_return = sum(full) / math.sqrt(len(full))
    folded_return = folded_readout(folded) / math.sqrt(len(full))

    assert len(full) == BRANCHING ** DEPTH == 1728
    assert len(folded) == FOLDED_SLOTS == 3
    assert sum(b.multiplicity for b in folded) == len(full)
    assert abs(full_return - folded_return) < 1e-12

    # Negative control for this *naive bucket encoding*: arbitrary per-branch
    # phase is not represented by a common bucket value. This says nothing yet
    # about Prime's full relational/holonomic fold encoding.
    asymmetric = [1 + 0j, -1 + 0j] + [1 + 0j] * (BRANCHING - 2)
    bucket_values = [sum(asymmetric[k:k + FOLD_WIDTH]) / FOLD_WIDTH
                     for k in range(0, BRANCHING, FOLD_WIDTH)]
    reconstructed = [v for v in bucket_values for _ in range(FOLD_WIDTH)]
    assert any(abs(a - b) > 1e-6 for a, b in zip(asymmetric, reconstructed))

    print("SINGLE-PLATE LOGICAL RADIUS-3 FOLD PROOF")
    print(f"full descendants: {len(full):,} (1 + 12 + 144 + 1,728 groups at the tree level)")
    print(f"fold representation: {FULL_SLOTS} full slots + {FOLDED_SLOTS} folded slots")
    print(f"fold multiplicity: {sum(b.multiplicity for b in folded):,} descendants")
    print(f"symmetric coherent readout: exact ({folded_return.real:.12f})")
    print("naive bucket negative control: independent phase is lossy (expected)")
    print("STATUS: symmetric folded proof passes; full Prime fold encoding remains to be wired")


if __name__ == "__main__":
    main()
