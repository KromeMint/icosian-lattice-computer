# v0.9.5-envelope: width-coupled cycle results

Both input integers, roughness conditions and witness commitment
inherited from v0.9.4. This second policy was preregistered at
bc31bd71c3b56aeaac1f14e01018501683976b02 before running and before
witness reveal. No rank-based choices, no new random samples.

| Case | Bits | Public N | Outcome | Factorization | Solver/elapsed s | Peak KiB |
|---|---:|---|---|---|---:|---:|
| same fresh111 | 111 | 2447088149828747643562623834901637 | FACTOR | 42109619780973973 × 58112330687307569 | 4.729 elapsed | 36972 |
| same fresh127 | 127 | 108983444989636181744059615669136345819 | UNKNOWN_LIFT_BUDGET | — | 50.051 solver | 3925208 |

Width cap 2097152, final gap cap 4398046511104 for both.
The 111-bit case needs no convolution: it has a unit seed
overlap at widths 262144,524288,1048576 and proper gcd at 2097152.
Exact final M=lcm(1..2097152) has 3025638 bits and is generated
by 155921 prime-power events. Independent gcd(F_M,N) verifies
58112330687307569. Raw witness is reproducible through
(period_envelope, extra_index=1, exponent SHA-256).
At the terminal scale the 127-bit folded scan covered the
entire 4398046511104 budget with no collision, using one tile.

## Independent rank analysis (post-run only)

| Case | Prime | Original rank | At final W: residual rank |
|---|---:|---:|---:|
| 111 | 42109619780973973 | 21054809890486987 | 61585560653 |
| 111 | 58112330687307569 | 29056165343653784 | 1 |
| 127 | 9311331886357174703 | 9311331886357174704 | 2085871838341661 |
| 127 | 11704388407561447573 | 5852194203780723787 | 269897809518089 |

The 111-bit recovered prime's rank factors are
2^3 * 7^2 * 1367 * 44383 * 1221707. At width 1048576 the
only remaining factor is 1221707; the next cycle absorbs it.
Its original orbit count is 2, and lifted count becomes
58112330687307568, with residual period 1. The original
non-smooth sample threshold was 1048576, NOT terminal
envelope width; the original condition passes, but this rank
is smooth relative to the final envelope. The 127-bit sample
has threshold 16777216 above the final envelope width. Its
first residual rank 269897809518089 is prime; it is about
61.37 times the actual terminal cap. Neither the envelope
nor the source atlas artificially prevents this negative result.

## Comparison / integrity

| Policy | 111 result / time | 127 result / time |
|---|---|---|
| v0.9.4 atlas ladder | UNKNOWN / 80.787 s | UNKNOWN / 94.625 s |
| v0.9.5 envelope | FACTOR / 4.729 s elapsed | UNKNOWN / 50.051 s |

Same inputs, same terminal width and gap caps, sequential single runs.
The policy changes both the exponent catalog and the placement of
convolutions; this is not an isolated microbenchmark of either change.
The envelope is more costly to construct than the 3200-prime atlas,
but it absorbs far more period factors. The failed 127-bit run
was faster because it used one terminal convolution rather than
five. Exact audit verified shared witness digest, prime factors,
rank decompositions, each shell seed gcd, terminal exponent digest,
first collision or certified no-collision prefix, and positive
witness gcd. 70 small exact LCM state transitions, 9999 complete
classifications, 1000 bounded variants including prefix checks passed.

The stronger envelope changes the cost of the lift itself; the
full guaranteed gap bound and bit complexity remain exponential.
No universal 111- or 127-bit recovery, conventional record, or
P=NP result is claimed.
