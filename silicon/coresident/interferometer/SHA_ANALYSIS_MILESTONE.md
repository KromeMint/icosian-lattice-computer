# Milestone — Exact Icosian Cryptanalysis Lens on SHA-256

**14 SEP 2026.** A novel exact-basis (golden-field ℤ[φ], 120-vertex icosian carrier) cryptanalysis /
randomness instrument, applied to SHA-256, with a rigorous two-sided result. All simulation, exact ⇒
bit-reproducible; controlled and (for headline claims) reproduced across seeds.

## Result (two-sided, honest)

**Negative (load-bearing): SHA-256 is null past round 9 in seven independent exact bases.**
- Lenses: bit-Hamming, byte→node overlap, non-abelian group walk, relative-lag cross-overlap (Cᵏ, k=0..29),
  nesting cosets (2I⊃2T⊃Q8), 8-quaternion, single-shot φ-quaternion.
- Diffusion cliff sharp + basis-robust: R9 loud (Hamming z ≈ −16.8 @ N=200k), **R10 measured null**
  (z ≈ −1.3 @ N=200k — a real residual grows with √N; it did not).
- Data-processing behavior confirmed: coarse lenses detect *less*; lag is sharper-not-deeper.
- Artifact caught + discarded: single-shot χ²≈4020 non-uniformity was the encoding (urandom control χ²≈3997),
  not SHA.

**Positive (bounded, reproduced): a reduced-round differential "relate" at rounds ≤ 6.**
- Which-of-128-input-bits-flipped classifier from the golden lag-signature: **3.5–5.6× chance** at R2–6
  (peak R4), held-out, highly significant; fades to baseline by R8.
- **Full-SHA (R64) control = exactly 1.0× chance** → no pipeline bias; the R≤6 signal is genuine.
- Reproduced across seeds 606 / 909 (near-identical).

**Structural clue:** exact fold anti-symmetry `z(k+15) = −z(k)` (from C¹⁵ = −1); reduced-round signal
concentrates on lags {0,6,9,15,21,24} = fold + the carrier's left(period-5)/right(period-6) clocks.

## Framing (kept strict)

Not a break of SHA-256 — the full function is null in every basis; the positive is confined to ≤6 rounds,
modest, and relates a non-cryptographic reduced function. The deliverable is (a) a novel exact independent
randomness/diffusion test SHA-256 **passes**, and (b) a demonstrated reduced-round exact relater. The value
is rigor: high-N significance, negative + full-round controls, an artifact caught, reproduction.

## Reproduce

In `silicon/coresident/interferometer/` (each self-contained, `python3 <file>`):
`sha_overlap_probe.py`, `sha_walk_probe.py`, `sha_walk_signif.py`, `sha_lag_probe.py`, `sha_lag_sweep.py`,
`sha_cliff.py` (N=2e5 cliff), `sha_lag_spectrum.py`, `sha_lag_cov.py`, `sha_nest_probe.py`,
`sha_quat_probe.py`, `sha_single_shot.py`, `sha_relate_probe.py` (the relater + R64 control).

## Next

Reduced-round relater as its own tool (associative/similarity on reduced/partial functions); internal-state
exact-differential analysis (the vector with theoretical teeth); the overlap/lag lenses on silicon (native
carrier ops). Explainer: `SHA_EXACT_LENS_EXPLAINER.md` (+ docx on Desktop).
