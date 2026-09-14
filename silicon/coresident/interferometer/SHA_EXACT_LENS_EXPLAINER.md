% An Exact Icosian Lens on SHA-256 — Explainer
% A new golden-field cryptanalysis instrument: what it measured, and (honestly) what it did and did not find
% 14 SEP 2026

## What this is

We built a set of **exact cryptanalysis lenses** on the icosian carrier (the 120-vertex binary icosahedral
group, exact arithmetic over the golden field ℤ[φ]) and pointed them at **SHA-256**. The point was not to
"break" SHA — it was to ask a well-posed question: *does a hash, viewed in a genuinely different, exact
algebraic basis, reveal structure the usual bit-basis (linear/differential) cryptanalysis misses?*

Every number below is measured, controlled, and (for the headline claims) reproduced. The instrument's value
is its **rigor and its basis**, not a headline break — and the honest result is two-sided.

## The lenses (seven exact bases)

Each maps a hash output into the carrier geometry and measures a different exact quantity:

1. **bit-Hamming** — the conventional baseline.
2. **byte→node overlap** — each output byte to a carrier vertex; native golden inner product.
3. **non-abelian group walk** — the digest as an ordered product on the group (couples bytes by interaction).
4. **relative-lag cross-overlap** — overlap of one output against the other advanced by the tick `Cᵏ`, k=0..29.
5. **nesting cosets** — projection onto the subgroup chain 2I ⊃ 2T ⊃ Q8 (coarse-scale agreement).
6. **8-quaternion** — four bytes to one carrier quaternion (eight per digest).
7. **single-shot φ-quaternion** — the whole 256-bit digest to one golden-normalized carrier node.

## What it found — the negative (the load-bearing result)

**SHA-256 is indistinguishable from random in every one of the seven bases past round 9.** Using a 1-bit
input change and comparing to an independent-pair null:

- The **diffusion cliff is sharp and basis-robust**: at round 9 the correlation is loud (Hamming
  significance z ≈ −17 at N = 200,000); at round 10 it is a measured null (z ≈ −1.3 — a real residual would
  have grown with √N; it did not).
- Coarser lenses (nesting cosets) detect *less* than fine ones, exactly as the data-processing bound
  predicts; the lag lens is *sharper* but not *deeper*; none reach past the cliff.
- One lens (single-shot) showed a dramatic non-uniformity (χ² ≈ 4020). A control — the identical encoding on
  pure random input — gave χ² ≈ 3997. **The non-uniformity was the encoding, not SHA.** It was discarded.

So: a novel, exact, independent randomness/diffusion test that **SHA-256 passes** — the break door is shut,
measured, and controlled.

## What it found — the positive (bounded, reproduced)

In the **structured regime (rounds ≤ 6)**, the golden signature genuinely *relates output to input*:

- A which-of-128-input-bits-flipped classifier, built from the golden lag-signature of an output pair,
  reaches **3.5–5.6× chance** at rounds 2–6 (peak at round 4), on held-out data, hugely significant.
- It fades to baseline by round 8, and the **full-SHA (64-round) control lands at exactly 1.0× chance** —
  confirming the pipeline manufactures no accuracy on the secure function.
- Reproduced across independent random seeds (near-identical curves).

This is a real **reduced-round differential "relate" capability** — not an attack on secure SHA-256, but a
demonstrated exact-basis instrument that reads input-difference information in the under-diffused regime.

## The structural clue

Where the reduced-round signal lives is framework-coherent. The lag spectrum obeys an **exact fold
anti-symmetry** `z(k+15) = −z(k)` (from `C¹⁵ = −1`, the antipode), and the structure concentrates on lags
**{0, 6, 9, 15, 21, 24}** — the fold plus the carrier's own left/right "clock" periods (the tick factors as
a period-5 and period-6 rotation). The hash's reduced-round correlation, seen in this basis, aligns with the
carrier's intrinsic geometry.

## Honest scope

- **Not a break.** SHA-256 (full 64 rounds) is null in all seven bases; the positive result is confined to
  ≤ 6 rounds, is modest (a few-percent 128-way classifier), and relates a non-cryptographic reduced function.
- **Rigor is the point.** High-N significance, negative controls (random and full-round), an artifact caught
  and discarded, and reproduction across seeds — the discipline is what makes both the negative and the
  positive trustworthy.
- Exact ⇒ deterministic: no sampling noise on the structure itself; the instrument is bit-reproducible.

## Looking ahead

1. **The reduced-round relater as its own tool** — associative / similarity work on reduced-round or
   partial-state functions, where the R≤6 signal is strong.
2. **Internal-state analysis** — the only vector with theoretical teeth left: track the per-round *state*
   structure (exact differential characteristics), not the final output, where the exact machine's
   no-sampling-noise advantage bites hardest.
3. **On silicon** — the overlap/lag lenses are the carrier's native operations; they run on the fabric, not
   just in simulation.
