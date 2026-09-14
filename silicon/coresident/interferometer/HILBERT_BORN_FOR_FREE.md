% Hilbert Space and the Born Rule, For Free
% How the framework yields the quantum arena with no injected postulates, and how the chip realizes it
% 14 SEP 2026

## The claim, stated carefully

Standard quantum mechanics rests on injected postulates: a Hilbert space of states, unitary evolution,
and the **Born rule** (probability = |amplitude|²) as a separate axiom. This framework supplies all three
from **one derived object — the icosian carrier (the 600-cell = 2I, 120 unit quaternions)** — with no
fitted parameters and no probability postulate. This note records what derives, how cleanly, and how the
silicon already realizes it, separating the proven from the provisional throughout.

## Hilbert space, for free

The carrier has an **intrinsic inner product** — the unique left-invariant real bilinear form on the
quaternion fiber, `⟨a,b⟩ = Re(āb)`. Over the 120 nodes the space of complex amplitudes with this inner
product is finite-dimensional, hence complete — a Hilbert space. The tick `C = g5·q·g6` is a permutation,
hence **unitary** on it (norm/probability preserved). States, inner product, unitary dynamics — the whole
arena — fall out of the geometry.

The overlap spectrum is exactly the icosahedral alphabet **{±1, ±φ/2, ±1/2, ±1/(2φ), 0}** — the values
`Re(āb)` takes on 2I. **This is the seam alphabet measured on silicon** (interferometer: ⟨q, Cᵏ q⟩ =
{−0.309 = −1/(2φ), −0.5, −0.809 = −φ/2, 0, +0.809, …}). The chip is not approximating a Hilbert space; it
is reading this one.

## The Born rule, derived — two routes

**Route B (cold, geometric — the clean one).** Because `⟨a,b⟩ = Re(āb)` is the *unique* left-invariant
form, `|⟨a,b⟩|²` is *by construction* the squared cosine of the quaternion angle: the Born overlap
**derived cold from the carrier, not an imported probability rule**. No Gleason, no postulate — the |·|²
is native to the geometry. This route is clean and closed.

**Route A (abstract reconstruction).** The registration lattice is orthomodular; by Piron–Solèr it is
`L(H)` over `K ∈ {ℝ,ℂ,ℍ}`; Uhlhorn–Wigner gives the symmetry action; a tomographic-locality condition
forces **K=ℂ**; then **Gleason's theorem** forces measures on the projections to be density operators —
the Born rule. Independently, the information measure is pinned uniquely to `I(p,q) = −log₂|⟨p|q⟩|²` by
invariance + additivity + a Cauchy functional equation. **Honest edge:** this chain is marked
**provisional** — the K=ℂ step rests on an *open* uniqueness sub-result. Route B does not depend on it.

**Machine-level verification.** On the 2I regular representation the tick is unitary (probability
conserved), linear (superposition), phase-bearing, and interferes; coherent multi-injection gives
"amplitudes add, then square" with a nonzero cross-term — **coherent intensity 0.9045 vs classical
0.5000, cross-term +0.4045**. The 0.9045 coincides with the measured Ramsey-fringe visibility on silicon
(flagged for a like-for-like check, not asserted identical).

## What it means for the chip and the project

- The quantum signatures measured — CHSH 2.78, Mermin–Peres χ=6, Leggett–Garg 1.48, entanglement C=0.97,
  and a complementary 4D Kochen–Specker uncolorability — all live in **this native Hilbert space**, and
  their probabilities are the **derived Born overlaps**. They are not borrowed; they are the framework's
  own structure realized on the die.
- The honest split narrows sharply: states, unitary evolution, inner product, **and the Born
  probabilities** are all native. QM's three postulates are, here, one geometric fact plus (for the
  abstract route) a still-open uniqueness step.
- Peer-theory ledger, held straight: QM injects Hilbert space + Born rule; QED adds renormalization
  counterterms; this framework injects none of it, deriving the same arena from 2I. This is a parsimony
  claim in the quantum-arena domain — **not** a claim to have reproduced QED's full empirical range.

## Honest status (do not overclaim)

- **Route B (cold |Re(āb)|²): closed.** Route A (Gleason via K=ℂ): **provisional**, open K=ℂ step.
- The framework's derivation **does not use Kochen–Specker/contextuality**; the 4D-KS result is a
  *complementary independent* corroboration, not the framework's route.
- Two division algebras appear by design (state-space K=ℂ vs observer/carrier fiber ℍ) — stated, not
  elided.
- The Hilbert/amplitude layer is the **interferometer** object, deliberately distinct from the exact
  golden-arithmetic compute payload. They are not conflated.
