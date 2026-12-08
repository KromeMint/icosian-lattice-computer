# v0.9.6 — native carrier geometry, verified results

## Provenance and scope

Frozen v0.9.5: 8265ed55a96d564823a8665d622216628b0e3066.
Plane experiment preregistration: c0289ab05fa53a86d1bdc6493ecf1a4c38bfb304.
Wide plane runs: 9f58cd7e9c23f2fd762c582a5883a6ddc4f170f4.
100-input preregistration: 259bb6e16f27e3bbbeb2147acdaa723a597ad636.
All tested solver code is preserved. No claim of novelty or general polynomial-time factoring.

## Geometry

Exact carrier enumeration (ordered triangles anchored at identity) found 2620 nondegenerate rational Gram planes,
412 within H24. Normalization gives 13 rational rotor classes (9 H24), 3 finite classes,
10 infinite-order classes. Deterministic representative selection gives (s,D)=(1,2),(1,5),(1,7),(1,11),(1,15).
All products checked: 14400 full-carrier, 576 H24. See PROOFS.md, geometry_atlas.json, geometry_census.json.
Of 664 admissible primes <=5000 in the census, 630 have both split signs among the five arms,
652 have an arm opposite the golden sign, and all 664 have distinct ranks among arms
(i.e. at least two different ranks). This is a finite census.
700 coefficient/early closure tests, 831 folded-prefix tests passed.

## Wide tests

W=2097152, tile width=524288, per-arm B=274877906944.
Two 127-bit inputs, a known unresolved control and a newly generated rough sample.
See blind_inputs.json, witnesses.json, benchmark_log.txt, scalar_control_log.txt and post_run_audit.json.
Exact factors and ranks checked after execution; the blind sample seed and acceptance conditions regenerate exactly.

| Input | Engine | Outcome | Engine seconds |
|---|---|---|---:|
| 108983444989636181744059615669136345819 | Five planes | Unknown (all five capped) | 81.792837 |
| 124271982641956500656423217838268338451 | Five planes | Factor (D=2) | 29.381105 |
| same fresh 127-bit input | Frozen scalar | Factor | 18.093765 |

Fresh factorization: 10541817305956948579 * 11788478118638343569.
First lifted gap 17826497291 for both engines. Peak RSS 1005908 KiB (planes), 1007052 KiB (scalar).
The wide success is **not a geometry-exclusive success**. The scalar was faster.
The known input remains unknown: even minimum lifted residual ranks for all five arms exceed B.
See raw JSON for wall-clock including process startup and exact peak RSS.

## Random balanced rough sweep

100 distinct balanced products of random 24-bit primes, conditioned on largest prime factor >512 for
all p-1,p+1,q-1,q+1,q-p. No rank-based selection. Random seed held back until all runs finished,
SHA-256 committed beforehand. Public inputs alone passed to both engines in separate processes.
Fixed W=256, tile-row width=64; five geometric arms independently capped at 4096,
scalar controls capped at 4096 and 20480 respectively. These are gap caps, not equal CPU budgets.
The sweep includes small N, not a wide-bit scalability demonstration.

| Engine | Proper factors | Unknown | Sum of engine seconds |
|---|---:|---:|---:|
| Geometry | 61 | 39 | 0.428312 |
| Scalar single cap | 37 | 63 | 0.116481 |
| Scalar total cap | 60 | 40 | 0.210481 |

Geometry vs scalar single: 37 both, 24 geometry only, 0 scalar only, 39 neither.
Geometry vs total cap: 46 both, 15 geometry only, 14 scalar only, 25 neither.
Retrospective union = 75, not an independently timed combined driver.
Successful geometric arms in deterministic schedule: D=2:42; D=5:10; D=7:4; D=11:5; D=15:0.
Scalar total was faster on this batch. No equal-time comparison or statistically established superiority.

Example #15:
N=142324516782247=9235529*15410543.
Golden exact ranks (2308882,5136848), residuals (1154441,321053).
Plane (s,D)=(1,11) exact ranks (1847106,7705271), residuals (1153,37957).
gcd(coefficient of sqrt(-11) in (1+sqrt(-11))^(M*1153),N)=9235529.
M=lcm(1,...,256). The golden scan cannot close within 20480 because its minimum residual is 321053.
This is a concrete different closure, not merely a wider budget.
Sweep audit regenerated all inputs and verified every factor, exact ranks, first collision and no-collision prefix.
See sweep_audit.txt and sweep_audit.json. All raw sweep outputs and revealed witnesses retained.

## Next experiment

Maintain separate exact plane seeds U_D(W)=(s+sqrt(-D))^M(W).
At width transition W->W', update each seed by raising it to M(W')/M(W).
The residual rank R_D(p,W)=r_D(p)/gcd(r_D(p),M(W)) can only decrease by divisibility.
Once a plane is excluded up to B at a particular W, reuse that verified prefix only at the same
seed: a change of W can introduce a smaller first collision, so a new prefix must be certified.
A deterministic scheduler should compare scalar and plane work using measured cost, retain
unresolved states, handle full aliases by exact stripping, and compare against equal-time controls.
This has not yet been implemented or tested as a scheduler.
