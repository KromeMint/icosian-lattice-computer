# v0.9.9-twin — results, including negative findings

Frozen prior wall: 8ca3a3b4d42dc1d459d8c472176abc04fa2e93db.
Preregistered engine, catalogue, 65 random samples, two known controls,
and benchmark protocol: 3465aed6a304907f4bbe717f5778f4f3a071892e.
All preregistered SHA-256 checks passed.
The clock ordering is carrier.py's deterministic four h30 enumeration,
not a claim that its labels match the external viewer's named clock IDs.

## Geometry and exact tests

1800 ordered twin words; 972 excluded finite/degenerate words; 828
nonfinite words, 34 unique trace classes modulo conjugation.
8 rational; 26 non-rational golden. The norm of D has nonsquare
rational squareclass in 23 classes.
20 paired query groups, 14 with both distinct orientation states.
800 direct full quaternion power comparisons and 1143 exact folded
norm-closure tests all passed. The atlas retains actual coordinates,
clock/phase/step and orientation. No witness-driven class selection.

## 64 fresh random balanced 24-bit-prime products

Five quantities p-1,p+1,q-1,q+1,q-p all have prime factors >512.
W=256; fold width=64; cap B=4096 per arm. Original eight use same
per-arm cap; scalar comparison gets 34B=139264. Numeric gap budgets,
not equal CPU time. Fresh random seed committed before runs.

| Solver | FACTOR | UNKNOWN | Summed engine seconds |
|---|---:|---:|---:|
| Twin 34 | 34 | 30 | 4.867944 |
| Original 8 | 34 | 30 | 0.268719 |
| Stream scalar 34B | 48 | 16 | 0.306976 |

The twin and original recovery sets were exactly identical.
Twin vs scalar: 29 both, 5 twin only, 19 scalar only, 11 neither.
14 twin successes from non-rational trace classes; not exclusive
new coverage. All 6392 small embedding orders exact (798 p²+1
embedding orders). Every twin factor witness independently
checked against full quaternion powers. Original/scalar factor
products verified. All twin UNKNOWN first closure opportunities
checked, with full aliases explicitly considered.

## Wide trial (all 34 queries)

W=65536, fold width=16384, cap B=268435456. Independent parallel
processes, 3 GiB address space and 180 s wall guard. This is a
smaller per-arm cap than the prior rational wall tests; not a
matched-time comparison. All 34 queries completed on each, exit 0.

| Input | Status | Engine seconds | Exact rank / total embeddings | p²+1 embeddings |
|---|---|---:|---:|---:|
| Known 135-bit | UNKNOWN | 62.969023 | 79/102 | 11 |
| Fresh 144-bit | UNKNOWN | 66.554234 | 34/68 | 16 |
| Known 192-bit | UNKNOWN | 81.833643 | 81/102 | 13 |

The rank audit used bounded factorization of p²±1, not an
unbounded order-factorization oracle. For 192, 32/34 folded prefixes
independently excluded by rank bounds; 2 indeterminate from incomplete
order factorization. For 135, 11/34; 144, 0/34. All exact fold logs
still certify their tested prefixes. Partial lower bound 1 does NOT
mean actual gap 1: it means the independent lower-bound test is
inconclusive. Upper bounds on minimum gap are 40218393373957607
(135), 3163659040910495513 (144), 1450519068324935347369 (192).
These are not exact minimum ranks for the full new catalogue.
No new wide factor.

## Synchronous twin displacement — post-run exploratory replay

21 actual orientation pairs after simultaneous conjugation/swap
compression. Exact displacement determinant identity in PROOFS.md;
600 literal quaternion matrix comparisons passed.
Direct batched GCD trace scan, not folded, on same public inputs:
25/64 recoveries in 6.787179 s. All 25 also recovered by original
eight. Every proper factor and full-quaternion relative-trace witness
independently verified. Known192 W=65536, gap cap=65536 for each pair,
all 21 complete or safely identical; UNKNOWN in 14.956807 s.
This is not a new randomized trial or an accelerated folded benchmark.

## Conclusion

The carrier does generate two distinct new mathematical mechanisms:
(1) ordered twin-product planes with non-rational golden traces and
p²+1 embedding orders, (2) synchronous left/right displacement with
relative eigenphase closure, even absent individual return.
Neither has increased coverage on this batch or resolved the known
wall. Rational queries were far faster here. These are tested
research primitives, not a demonstrated runtime or factoring advantage.
Next: use native subgroups/clock relations to seek structured relative
phase cancellations and test new independent instances. A folded
cross-displacement kernel remains to be developed, not claimed here.
