# Experimental benchmark and negative results

Host reports AMD EPYC 9V74, nine available CPUs, approximately 10 GiB
memory; GMP C++17 reference. Times are observed wall/engine seconds
under changing concurrent load, not controlled hardware-normalized
speed comparisons. The reference source v0.9.12-sewn's published
historical runs were 63.085 s UNKNOWN (143-bit replay), 80.644 s
UNKNOWN (191-bit replay), 66.914 s UNKNOWN (144-bit fresh), and
273.818 s UNKNOWN (144-bit extended). The new method recovers those
same three exact N values; it does not improve those older orbital
prefix certificates themselves.

## Initial square-A control

| Batch | k=1 (v1) | k=5 (v1) |
|---|---:|---:|
| 15 inputs through 192 bits | 9/15 | 10/15 |
| 4 inputs 224–256 bits (k=1 only) | 0/4 | not run |

All four wide square-A runs ended at the polynomial cap, not a
crash; the 256-bit rows accumulated only 145 and 139 closed rows.
Retuned 191-bit replay: all four trial schedules factored, 12.37,
12.73, 15.15 and 23.05 s. Three retuned 224-bit square-A trials
each timed out at 110 s. These are post-observation exploratory
trials, not independent random successes.

## Smooth-A, h30 lift selector, lower interval and residual caps

| Input | Recovered / total | Wall seconds |
|---|---:|---:|
| 96-bit fresh (v1, k=1) | 3/3 | 0.041, 0.039, 0.048 |
| 128-bit fresh (v1, k=1) | 3/3 | 0.255, 0.296, 0.248 |
| 143/144-bit replays (v2) | 2/2 | 0.544, 0.477 |
| 160-bit fresh (v2) | 3/3 | 1.177, 1.207, 1.533 |
| 191/192-bit replay + fresh (v2) | 4/4 | 10.236, 7.965, 7.775, 9.453 |
| 224-bit fresh (v2) | 2/2 | 80.325, 77.147 |
| 256-bit fresh (v2) | 0/2 | 120 each, TIMEOUT |

The v2 improvement changes multiple variables at once; it does not
isolate a performance benefit from restricting k to h30 divisors.
A selector-control study with identical other settings remains open.
The 256-bit v2 runs finished their last logged steps with 1,203 and
1,514 closed rows out of ~28,300 factor-base columns. This shows
relation collection and combination, not number representation,
limits the current mesh.

## Optimizations

At the same first 192-bit fresh input and basic budget, v3 one
worker recovered in 4.8771 engine seconds (v2 7.965 wall);
v4 six workers did so in 1.04 engine seconds. These are one
replay each, not median times. The full witness is retained in
optimization_replays.jsonl.

The first eight-worker 256-bit v4 run (N=fresh256_0, k=2, B=800000,
M=65536, LPscale=24, cap=600000 polynomials, wall cap=180 seconds)
timed out. Last logged: 247,000 initiated polynomials, 258,448 raw
relations, 31,173 closed rows, 32,111 initial columns, no factor.
The dense matrix slowed sharply near the end. v5 reverses pivot
order to handle the sparse high-prime columns first. This changes
elimination order only; the resulting parity dependency remains
verified by exact multiplication.

## External target

Contemporary published solver performance varies by hardware,
threads and input. Example: the msiqs project reports median
23 s single-thread and 3.7 s eight-thread for balanced 80-decimal-
digit semiprimes on an Apple M5 Max (December 2026 build);
yamaquasi reports about a minute for 256 bits single-core.
These are external source-reported examples, not local executions
or hardware-matched controls. See:
https://github.com/danaj/msiqs
https://github.com/remyoudompheng/yamaquasi

Few-second balanced 256-bit recovery is the target, not an achieved
general speed claim. Prospective production improvements include
block-sparse elimination, cache-blocked/vector root sieving, cheaper
residual split routing, and a controlled native-lift ablation.

## Completed balanced 256-bit recovery (v5)

At the same k=2, B=800000, M=65536, LPscale=24 and eight workers,
v5 recovered fresh256_0 in 136.366 engine seconds (136.510 s host
wall). This is a single tuned successful replay of a fresh
deterministic manifest product, not a repeated independent
benchmark or a 256-bit general guarantee.

    N = 62409780991321853977127489867352404474217642279864106323321612139865459528663
    p = 330726085284264285620467757573458240367
    q = 188705347924641816676079136303699608089

Both factors are exactly 128 bits. The emitted witness is

    X = 9423574799626351312351752785839961150062625007084292009419773824288127376189
    Y = 11741041739471402049823068601112931067401110880473017841016467778494021126930

The standalone verifier checks N=pq, X²=Y² modulo N, proper gcd,
and exact recursive primality certificates for both factors.
249858 initiated polynomials; 261446 raw relations, 9443 fully
smooth, 70770 single-residual, 181233 double-residual; 22605 cycles,
32048 closed rows, 2704202 candidates; one dependency. The v4
timeout and v5 recovery use the same bounds but parallel scheduling
is nondeterministic. The earlier second 256-bit case remains
unfactored at its tested v1/v2 caps; it was not retried with v5.

The final audited 39 successful outputs across the revisions
contain 36 distinct prime factors; all 36 have independently checked
exact certificates. The 39 outputs include replays of the same
inputs. Neither this solver nor its adapter is a universal prime
proof search or a few-second balanced 256-bit factorizer.

The current experimental hybrid adapter was smoke-tested at
N=101 (PRIME via unchanged sewn kernel) and two odd composite
inputs (48 and 96 bits; both FACTOR via companion route).
No pre-existing committed factor source was modified.
