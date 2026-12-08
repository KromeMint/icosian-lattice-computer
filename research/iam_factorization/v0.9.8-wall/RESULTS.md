# Wall test results: 135–192 bits

Baseline frozen v0.9.7 commit 7dbc6094dd88e207cab63ad4c0b9d2c94ac1e074.
Preregistration 2265346e790317045afd945eefc4b6187b9a707f.
This is a verification/benchmark checkpoint, not a new solver.
All preregistered code and the entire invoked solver dependency set passed SHA-256 checks.

## Sample selection and certificates

Five independently accepted, distinct balanced products of equal-width
primes. Nominal factor widths 68,72,72,80,96. Actual product widths
135,144,144,159,192. Repeated exact GCD with the primorial through
4194304 strips all small prime factors from p-1,p+1,q-1,q+1,q-p.
All five residuals required >1. No rank-dependent rejection or selection.
The complete witness seed was committed before execution and regenerated
after the A/B runs. Initial probable primes were subsequently certified:
69/69 root primes (input factors and auxiliary factorization primes),
171 recursive Pocklington/trial-division certificates; no unproved roots.
See prime_certificates.json and independently checked modular witnesses.

## Fixed-cap tier A

W=524288, fold width=131072, per-arm cap B=17179869184.
Up to three independent subprocesses active. Times are wall seconds and
CPU seconds measured for each subprocess, not an equal-time comparison.
All exits were 0, with no timeouts, exceptions or address-space failures.

| Bits / input | Outcome | Wall s | CPU s | Peak RSS KiB | First closure across all arms (post-run) |
|---|---|---:|---:|---:|---:|
| 135 / rough136_0 | UNKNOWN | 32.430829 | 32.398800 | 275800 | 40218393373957607 |
| 144 / rough144_0 | UNKNOWN | 31.850661 | 31.810072 | 289272 | 137556775201423 |
| 144 / rough144_1 | FACTOR (D=5) | 12.534067 | 12.522597 | 289272 | 12321479 |
| 159 / rough160_0 | UNKNOWN | 35.923882 | 35.874931 | 319896 | 111671170301 |
| 192 / rough192_0 | UNKNOWN | 43.413664 | 43.328298 | 373252 | 1450519068324935347369 |

All UNKNOWN cases completed all eight folded query caps.
144-bit success:
11412509037742219785943424583459863489948653
=3723430908641324609851 * 3065051915225850234103.
D=5 closure gap 12321479; golden first closure 2741949930882083,
beyond the entire comparable gap cap. Geometry is strictly necessary
relative to the golden-only query at this cap, not a universal claim.

## Tier B, predetermined expansion

Earliest completed UNKNOWN in manifest order was the 135-bit input.
W doubled to 1048576, fold width doubled to 262144, per-arm cap
68719476736 (4x). Completed all eight arms, UNKNOWN. Wall 66.920312 s,
CPU 66.681301 s, peak RSS 587748 KiB. Exact minimum remaining rank unchanged:
40218393373957607, about 585255 times the new gap cap.
This is not a time or memory limit, nor a claim the integer is prime.

## Tier C: conditional diagnostic replay, NOT fresh blind recovery

After the A/B witnesses were revealed, audit showed the 159-bit
minimum residual =111671170301, within 2^37. Chose expanded cap 2^37
and fold-width ceiling 2^19, same W=2^19; unchanged solver receives
only N and these public settings. This replay's budget selection
was informed by the revealed rank, and must not count as a blind trial.

590433206786828235821619221273246266982820987379
=637979042845312166799103 * 925474297954310467303693.
FACTOR, golden scalar, gap 111671170301; wall 13.444321 s,
CPU 13.436417 s, peak RSS 874232 KiB.
This confirms the predicted closure, not a geometry-exclusive advantage.

## Exact wall and counterfactual diagnosis

For parent rank r at prime p, each query uses extra k (1 or 2).
The lifted closure order is R=r/gcd(r,k*M(W)), where
M(W)=lcm(1,...,W). The first possible nonunit is the minimum
of R over prime factors and query arms. If that minimum exceeds
a given cap, every overlap gcd along that entire prefix is one.
Changing scan order cannot remove this barrier; changing M or
the generator can, as can actually extending the gap cap.

All 80 parent ranks were independently exact, with the appropriate
p+1 or p-1 order bound, factor removal, and tests at r and r/l for
each prime l|r. The prime certificates separately establish primality
of input factors and auxiliary prime factors. All 44 folded prefixes
(43 A/B plus 1 C) and both factor witnesses were verified; no
indeterminate prefixes. See audit.json, audit_log.txt.

The following W=2^20 counterfactual is mathematical post-run
diagnosis, except the actual 135-bit B run. It is NOT a timed
benchmark for the other inputs.

| Input | Minimum lifted gap at W=2^20 |
|---|---:|
| 135 | 40218393373957607 |
| 144 (miss) | 137556775201423 |
| 144 (pass) | 12321479 |
| 159 | 111671170301 |
| 192 | 5702780075476307 |

At W=2^19 for 192 bits, one family has residuals
171422833 * 8461644478393 = 1450519068324935347369
and 734329 * 5702780075476307 = 4187716790044441043003.
Doubling W incorporates prime 734329, leaving residual 5702780075476307
on the second prime, now the minimum for all existing arms.
At W=2^21 and 2^22 this minimum remains unchanged.
Even the improved 192-bit closure is 82986x tier B's cap, and would
require ideal square fold width at least 75516754, versus 262144.
Tiling can use smaller memory but incurs many more rows/tiles.

The experimental wall is a distribution of residual ranks, not a
universal bit threshold. 135-bit miss is much harder by this measure
than the successful 144-bit case or diagnosed 159-bit case. One seed
per rung (two at 144) cannot establish a statistical scaling law.
Largest fresh blind proper factor recovery in this wall test: 144 bits.
Largest confirmed closure replay: 159 bits. 192-bit remains unresolved.
The limited rational-plane catalogue shares p±1 order restrictions;
future work must alter large residual factors or use additional
geometrically derived groups, rather than merely reorder queries.
No claim of practical large-key factorization or general asymptotic speedup.
