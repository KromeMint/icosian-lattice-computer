# v0.9.15 — native holonomy atlas and shared rank lift

Parent checkpoint: c7e1caab9eab115394f8eb21dcf1ce094a25f71b (v0.9.14 failure audit).
Research branch only; original solver, proof verifier and main remain unchanged.
Selected inputs are the six unresolved neighboring-order composite dependencies
from the prior fresh 256-bit prime proof sweep. No input-factor truth or external
factorization oracle is used.

## Sources and lift

- Enumerate the five conjugate H24 subgroups of the 120-vertex carrier,
  their ten H6 intersections, and ten H12 normalizers. Use incident,
  reversing and H5/H10 transport motifs. Pair phases only within the same
  source and actual sewing. Adds 13 rational trace classes and 51 pairs.
- H5-left/H6-right commuting diamonds through the four H30 clocks yield
  a further 49 rational classes and 165 source pairs. Together with the
  baseline: 90 rational singles and 251 rational pairs (sign deduplication).
- Preserve 29 nonrational golden trace classes directly, with their actual
  Galois-conjugate sewn phases. Test 26 nonredundant conjugate rectangles.
- Base lift M=lcm(1..4096), fixed fold width L=1024. At inert primes p,
  use the golden field F_(p^2) and its phase discriminant character chi.
  The trace root order r divides p^2-chi. Strip and check all prime
  divisors to find the exact order (trace of the power equals 2).
  Per-phase extra F_t=lcm_p(r/gcd(r,M)).
  At bounds 4096 and 16384 there are 285/959 inert primes, respectively,
  and 8265/27811 nonsingular rank checks (29 golden traces).
  Independently verify 2029/9714 rank records introducing extra factors
  by companion matrix powering. All ranks used are target-independent.
- The shared lift uses E=M*lcm_t(F_t) with the 16384-bound atlas.
  M is 5925 bits, the extra shared multiplier is 12981 bits, E is 18906
  bits. This changes the exponent, not the base smooth width, search-axis
  width, or CRT cap. No target modulus is used in atlas construction.

## Controlled experiments

All six residuals were exhausted without recovery by each matched-width
new rational source atlas, the raw golden folds, the two phase-specific
golden rank lifts, and direct golden/conjugate phase-specific rectangles.
The shared exponent across all sources recovered one proper factor.
The five other residuals completed UNKNOWN with the full ledger retained.
The positive case stopped at the first proper factor.

Recovered factor: 109355615939 (37 bits), from the 237-bit dependency of
the 256-bit parent beginning 1041477248. The 200-bit cofactor remains
unresolved by the baseline solver. Exact source: H24 transport H3 x H5,
subgroup pair (0,1), motors g=1,h=28, anchor 119, sewing (2,3,1),
transport permutation (1,2,3,4,0), origin-terminal-0. Combined pair ID 74,
trace pair (-86/45,-13/9), coordinates (348,781). GCD of
T_(348E)(-86/45) - T_(781E)(-13/9) with the residual is the proper factor.
T_k denotes the trace of the k-th power of a determinant-one companion
matrix (T_0=2). Independent rational companion matrix computation verifies
the exact gcd. The factor has a recursive independently verified
coupled-CRT prime certificate, retained in recovered_factor_proof.json.
Parent replay increases certified closure 22 -> 59 bits; 4 sign classes
remain, 3322580244294633908512 possible candidates versus cap 4096.
Parent remains UNRESOLVED, so overall fresh-prime results remain
6/6 at 128, 6/6 at 192, 3/6 at 256.

Host software timing (not hardware): shared atlas preparation 19.369s,
six parallel residual jobs 68.317s wall, successful worker 28.399s,
factor certificate 0.658s, baseline parent replay 9.444s. Compare
real per-stage logs; parallel and serial times are not interchangeable.

## Reproduce

In this directory, in a clone containing the parent source paths:
```sh
sha256sum -c SHA256SUMS
for f in *.json.gz; do gzip -dc "$f" > "${f%.gz}"; done
export PYTHONPATH=../v0.9.12-sewn:../v0.9.13-phase-proof:../v0.9.14-coupled-proof
python verify_sources.py
python parent_replay.py
# Optional full replay, in dependency order:
python test_residuals.py
python diamond_test.py
python golden_fold_test.py
python golden_rank_lift.py
python wide_rank_test.py
python conjugate_rect.py
python shared_lift.py
python parent_replay.py
```
Use the original Python/GMP backend dependencies. JSON files preserve all
recorded channels, provenance, exponent and observed statuses. The
phase-specific rank-lift experiment asserts its base seed gcd equals
one, because these particular residuals already exhausted that baseline;
it is not a standalone generic solver. Full aliases are not counted as
factors. The independent verifier checks newly introduced rank records,
not every non-contributing rank record. A finite selected-source test is
not a universal factorization result, proof of asymptotic efficiency,
or proof of a fixed 50% ceiling. The effect of the shared lift is
entangled with the additional source atlas; phase-specific rational
pair lifts were not tested in a full matched ablation.
