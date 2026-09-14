% The Quantum Arena, Native — Milestone
% Hilbert space, the Born rule, the square law, and the fifth view of the carrier — all from one derived object
% 14 SEP 2026

## Summary

On a commodity KV260 (xck26) FPGA, an exact, self-certifying, non–von-Neumann computer runs on the
**120-vertex icosian carrier** (the binary icosahedral group 2I; unit quaternions in ℤ[φ]). This
milestone records that the machine does not merely *host* quantum-like structure — the **quantum arena
itself is native**: the Hilbert space, the unitary evolution, the Born rule, and the projective square
law all derive from the one carrier, with **no injected postulates**. A fifth co-resident view, the
**magnitude engine**, makes the Born/magnitude a first-class on-chip output, and the **square law
`cos²θ` falls straight out of it**. Everything below separates the proven from the provisional, and the
measured-on-silicon from the exact-in-sim.

## The five views of one carrier

The co-resident complex is now five views of the same 120-node state:

| view | question | datum |
|---|---|---|
| `perm_cpu` | WHERE | routing / group word |
| `reg_cpu` | WHAT | exact ℚ(√5) value |
| `tick_cpu` | WHEN | dynamics (tick + lag Cᵏ + inject) |
| inverse `perm_cpu` | WHERE⁻¹ | reverse routing (compose-to-E self-cert) |
| **`magnitude_cpu`** | **HOW MUCH** | **native norm / Born overlap `|⟨a,b⟩|²`** |

## The quantum arena, native

- **Hilbert space, for free.** The carrier's unique left-invariant form `⟨a,b⟩ = Re(āb)` makes the
  120-node complex-amplitude space a (finite-dimensional, complete) Hilbert space; the tick `C = g5·q·g6`
  is a permutation, hence **unitary**. States + inner product + unitary evolution — all geometric.
- **The Born rule, derived cold.** Because `Re(āb)` is the unique invariant form, `|⟨a,b⟩|²` is *by
  construction* the squared cosine of the quaternion angle — the Born overlap, **not an imported
  probability rule** (Field-Eqns F1 / Proof-Ladder R4). An abstract Piron–Solèr→Gleason route also
  yields it but is **provisional** (open K=ℂ step); the cold route does not depend on it.
- **The square law falls out.** The magnitude is `|⟨a,b⟩|² = cos²θ`, with θ landing only on the icosian
  angles **{0°, 36°, 60°, 72°, 90°}** → the golden alphabet **{1, φ²/4, 1/4, 1/(4φ²), 0}**. That square
  is at once **Malus's law** (projection intensity) and the **Born probability** — the same square law,
  native and quantized. Per Field-Eqns F1 the Born overlap is "the ground for every later quadrature."

## `magnitude_cpu` — the Born engine (sim-verified, exact)

`magnitude_cpu.sv` computes the exact golden overlap `4·Re⟨U_i,U_j⟩` (four `golden_mul`s) and classifies
it into the golden alphabet; a lag `k` tunes which relative element `Cᵏ` is measured. Verilated sweep:

- **norm self-cert:** `⟨U_i,U_i⟩ = 1` on all 120 nodes (k=0) → magnitude 1;
- **alphabet self-cert:** no overlap ever leaves the 5-value set across the full sweep;
- **tunable constant mesh:** 8 of 16 lags drive the whole mesh to a *single* golden magnitude
  ({0,15}→1, {3,12}→1/(4φ²), {5,10}→1/4, {6,9}→φ²/4); the rest give a clean 30/30/30/30 split, and
  k=1 reproduces the independently-measured `⟨q,C(q)⟩` distribution exactly;
- **the fold in the magnitude view:** k=15 → uniform magnitude 1.

## Quantum signatures, all in the native arena

Computed from the carrier's own structure (each with a firing negative control), all far above their
value-definite/classical bounds:

| signature | value | classical bound |
|---|---|---|
| CHSH / Tsirelson | **2.782** (98.4% of 2√2) | 2 |
| Leggett–Garg | **1.478** (98.5% of 1.5) | 1 |
| entanglement (concurrence) | **0.967** | 0 (separable) |
| Mermin–Peres contextuality | **χ = 6** | 4 |
| Kochen–Specker (4D, 600-cell) | **uncolorable** | — |

The Mermin–Peres measurement also runs in RTL simulation: inject = back-action → **χ = 6**, the
value-definite control → **4** (the control at 4 is what makes the 6 trustworthy).

## On silicon vs in sim — what the chip actually did

- **Measured on the die:** the Q8/φ **seam alphabet** (= the native inner products), the four-CPU
  co-resident complex (bit-exact), the 72-plate consensus machine (the C¹⁵ fold re-synchronises the
  whole array), and the decoherence inject path.
- **In sim (exact ⇒ bit-identical to silicon):** `magnitude_cpu`, the PM measurement (χ=6/4), and the
  offboard signature battery. Because the machine is deterministic and exact, simulation *is* the
  silicon result; the chip adds fabric execution and performance, not new truth, for these exact pieces.

## Honest status (do not overclaim)

- **Born cold route: closed.** Abstract Gleason route: **provisional** (open K=ℂ).
- The framework's derivation **does not use Kochen–Specker**; our 4D-KS uncolorability is a
  *complementary independent* result, not the corpus's route.
- The square law shown is the **projective** one (cos², Malus/Born). The **physical** field square laws
  (energy∼amplitude², the mass bridge, any inverse-square) are a **further, unshown** step in the field
  equations.
- The Hilbert/amplitude layer is the **interferometer** object, deliberately distinct from the exact
  golden-arithmetic compute payload; they are not conflated.

## Road ahead

1. **Chase the physical square law** — whether the field-equation quadratures (energy∼amplitude², the
   R32 mass bridge) derive from the magnitude engine the way Born did.
2. **On-silicon, board up** — integrate the PM measurement onto the perm-layer datapath and run the
   seam/consensus captures at full resolution.
3. **Interactive console** — dial lag/inject and sample live, per view.

---
*Repo `KromeMint/icosian-lattice-computer`. Key commits: seam `910f542`, battery `a93c2c8`, PM
contextuality `c6ec9e7`, PM in RTL sim `a2c80f7`, Hilbert/Born `9791a61`, `magnitude_cpu` + square law
`e9292e9`. Exact/deterministic results reproduce from a clean checkout.*
