# v0.9.13-phase-proof — multi-phase recursive order certificates

Parent: KromeMint/icosian-lattice-computer commit 677109b5e8b04db55c2e450eddd57abef2b7e287, research/iam_factorization/v0.9.12-sewn. All earlier builds remain unchanged. This is a follow-on research checkpoint, not a proof of a new general factoring or primality-complexity bound.

## Sourced phase order constraints

For odd N, a sourced rational phase t=a/b with gcd(b(a²−4b²),N)=1
and E=N−1 or N+1, require T_E(t)=2 (mod N). For a **certified** prime q
with e=v_q(E), require gcd(T_(E/q)(t)−2,N)=1. For every prime p|N,
a root z of z²−tz+1 over a splitting field has order r dividing E;
the gcd forces q^e|r. As r divides p−1 or p+1, necessarily
p≡±1 (mod q^e).

Unlike v0.9.12, collect certified distinct q^e from multiple trace
sources and **both** neighbor integers. Different phases need not
have a common discriminant or split type: the signs are independently
enumerated, and no common-torus assumption is made. Let M be the
product of the retained pairwise coprime powers. CRT enumerates
every allowed residue class mod M. For each class, exhaust all
integers 2≤x≤floor(sqrt(N)) (subject to an explicit cap); if all
have gcd(x,N)=1, no smallest prime divisor can exist. Return PRIME.
If an allowed x gives a proper gcd, return FACTOR. If enumeration is
over budget, return UNRESOLVED. A certificate records each trace,
neighbor, prime power, recursively verified child prime proof, and
the exact exhaustive-exclusion counts. The verifier checks the entire
certificate, not merely the terminal trace or a probable-prime pass.

This is a conservative Lucas/Pocklington-like order-bound and
CRT-divisor-exclusion construction. It may use small candidate
divisor checks; these are explicit and never hidden as geometry.
The known phase catalogue is reused, not replaced by synthetic
quaternions. The native fold is called only on neighboring residuals
already established composite by the existing screen. Truth and
SymPy are confined to the benchmarks. A failed fold or incomplete
certificate never becomes PRIME.

Neighbor factors initially use the original bounded trial extraction.
A residual can be recursively certified or split by a proper factor.
When enabled, the frozen sewn solver factors composite residuals
using all its native channels and explicit W,L caps; recursive
certificates prove the resulting prime child values. The top-level
candidate is not granted primality by the small trial base, except
2,3,5. The verifier permits exact trial proofs for bounded child primes.
No modification to v0.9.12's factorization engine or screen.

## Run

From this directory, set PYTHONPATH to the sibling v0.9.12-sewn:

    PYTHONPATH=../v0.9.12-sewn python phase_proof.py 101
    PYTHONPATH=../v0.9.12-sewn python phase_proof.py 101 --fold 256 64
    PYTHONPATH=../v0.9.12-sewn python benchmark.py
    PYTHONPATH=../v0.9.12-sewn python fold_benchmark.py
    PYTHONPATH=../v0.9.12-sewn python fresh_benchmark.py
    PYTHONPATH=../v0.9.12-sewn python verify_all.py

Default bounds: neighbor trial B=10000, prime trial base (B+1)^2,
per-proof CRT residue-class cap 4096 and candidate count cap 4096,
recursive discovery node cap 128, optional at most 12 folded residuals
per top-level candidate. No wall-clock cutoff. Reproduction requires
the same original baseline and GMP for folded runs; SymPy for
generating benchmark inputs only.

## Results

Replay identical seed 20261208 and widths, 12 primes + 12 balanced
semiprime controls per width. The new CRT-only and recursive arms
both checked the full 144 inputs. The folded arm reran the 72 primes
with W=256,L=64.

| bits | old certified | CRT-only | recursive | recursive+fold |
|---|---:|---:|---:|---:|
|48|5|9|12|12|
|64|1|5|10|12|
|96|0|3|4|12|
|128|0|0|0|10|
|192|0|0|0|4|
|256|0|0|0|0|
|total|6|17|26|50|

Fresh deterministic holdout seed 2026120813, six primes and six
balanced semiprimes per width, W=1024,L=256. This is a separate
fresh set, not a matched budget comparison, nor a preregistered
blind experiment.

|bits|certified|unresolved|composites disproven|
|---|---:|---:|---:|
|128|6|0|6|
|192|4|2|6|
|256|2|4|6|

Exhaustive 2..10,000 with recursion disabled: 1229 prime proofs, 6974
proper factor verdicts, 1796 composite witnesses, no errors/unknowns.
Independent companion-matrix trace powering and direct CRT reconstruction
reverified all 17+26+50 replay certificates (overlapping arms) and
12 fresh certificates, plus the 1229 exhaustive primes. Corrupt
exclusion counts/modulus rejected. The stored ledgers contain full
certificate trees and concise neighbor fold outcomes (not full
per-coordinate fold ledgers). The frozen factor engine remains separately
auditable from v0.9.12.

The unresolved wide cases are preserved, not classified as prime.
The replay and fresh fold schedules are finite experiments, not an
asymptotic or universal speed/factorization claim. No hardware result.
