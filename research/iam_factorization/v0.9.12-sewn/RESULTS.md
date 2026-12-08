# Results (2026-12-08)
## Factor benchmark: identical caps W=256, L=64
All batches have 64 rough semiprimes. W is the smooth envelope cap
and L is the rectangle axis cap; each single scans L². First 21
native pairs provide a matched-channel-count comparison; 35 provides
a larger native atlas. These are finite recovery counts, not asymptotics.

| Batch | Old single | Native single | Old 21 pairs | Native first 21 | Native all 35 |
|---|---:|---:|---:|---:|---:|
| replay | 34 | 35 | 45 | 50 | 54 |
| replay2 | 46 | 45 | 45 | 58 | 59 |
| fresh blind | 36 | 36 | 43 | 56 | 60 |

Fresh paired all-35 recovery 93.75%; 17 native-only, zero old-only.
Matched 21: 15 native-only, 2 old-only, 41 shared successes.
All 173 native pair successes off diagonal, 91 orientation twins.
289 successful native factor witnesses independently verified against
actual source Hamilton words and modular arithmetic, not just the
rational folded implementation. See witness_audit, audit_log.
All preregistration hashes still match. The atlas checks 86,400
Hamilton products, 5,663 rational row identities, 450 rectangle
comparisons, 64 full aliases refined, 265 single fold comparisons.

## Wide factor benchmark
All four rows finished their schedules without proper factor or time cutoffs.

| Input bits | W | L | seconds | result |
|---:|---:|---:|---:|---|
| 143 replay | 65,536 | 16,384 | 63.085 | UNKNOWN |
| 191 replay | 65,536 | 16,384 | 80.644 | UNKNOWN |
| 144 fresh | 65,536 | 16,384 | 66.914 | UNKNOWN |
| 144 fresh extension | 262,144 | 65,536 | 273.818 | UNKNOWN |

Each completed 28 singles and 33 independent pair rectangles,
two dependent pairs covered by single scan proof. Initial each:
7,516,192,768 single gaps, 8,858,370,048 pair coordinates.
Extension: 120,259,084,288 single gaps, 141,733,920,768 pair
coordinates. These are logical covered coordinates, not separate
scalar computations. Extension tested 16x the terminal coordinates
per phase vs initial. No alias and no factor. Seed and witness truth
were revealed only after extension finished. This is the observed
wall for these caps, not a proven bit-width limit.

## Post-benchmark prime kernel
Exhaustive 2..10,000: 9,999 inputs, 1,229 primes proven (3 base,
1,226 sewn certificates), 8,770 composites (6,974 proper factors,
1,796 composite witnesses), zero incorrect classifications or
unresolved. All 200 initial prime profiles independently checked by
explicit projective orbit enumeration.

Through 100,000, all 50 odd composite candidates coprime to 5
passing the Fibonacci rank test were rejected: 30 sewn strong
failures, 13 sewn strong gcds, 7 sewn singularities. All 195
rough inputs in the three manifest batches and wide controls are
rejected by golden rank failure (not factored by the screen).
 
Independent seeded wider test (12 primes + 12 balanced random
semiprimes per width, target prime width; products can be one bit
shorter). Default neighbor trial bound 10,000, golden fallback off.

| target bits | primes certified | primes unresolved | composites disproven |
|---:|---:|---:|---:|
| 48 | 5 | 7 | 12 |
| 64 | 1 | 11 | 12 |
| 96 | 0 | 12 | 12 |
| 128 | 0 | 12 | 12 |
| 192 | 0 | 12 | 12 |
| 256 | 0 | 12 | 12 |

No false verdicts; all 72 composites rejected, but 66 of 72
actual primes remained unresolved. These tests do not establish
that the screen catches every composite or that proof discovery is
efficient at arbitrary bit widths. The bounded trial factorization
of N±1 is the bottleneck for the prime certificates; larger primes
were not declared proven merely because 28 phases passed.
Independent certificate corruption, Jacobi checks, fallback and
factor mode passed. Full per-input output in prime_tests.json.
