# v0.9.14 — coupled closure-sign certificate experiment

Parent: v0.9.13-phase-proof, commit 2cc07736cc8e131ab83e8e0c8a3855a28b7ef654.
This is a proof-discovery extension; the four-clock sewn phase sources, recursive
fold, and original composite screen are unchanged.

## Proof

For each witnessed phase t=a/b and certified prime power m=q^e, the v0.9.13
conditions force m to divide the order of a root z of z²−tz+1 over a splitting
field at every prime divisor p of N. Write D=a²−4b²; admissibility guarantees
that neither denominator nor discriminant vanishes at p. The root order
divides p−chi_D(p), with chi_D the quadratic character of D (Legendre
symbol). Thus p≡chi_D(p) (mod m).

When m>2, the sign is uniquely determined by p modulo m. All witnessed
powers of the same phase must share that sign. For D1D2 a positive integer
square, their nonzero residues have the same quadratic character; the
phases with these discriminants must share the sign too. If two phases
witness the same power (or different nontrivial powers of the same prime),
their signs agree because both reduce to ±1 mod a common modulus >2.
The modulus 2 alone does not transport a sign. These are exact local
implications at every possible prime divisor p, not assumptions inferred
from N's own split type.

Construct connected components of witnessed prime indices, linking any
two indices whose witnessed discriminants have equal square class and
whose individual prime powers exceed 2. The shared q index transports
the sign between phases. Keep only the maximum witnessed valuation of
each q and multiply the resulting coprime powers within each component.
Each component M_i imposes p≡±1 (mod M_i). Different components remain
independent. CRT enumerates the possible residues; check every allowed
integer 2..floor(sqrt(N)) with gcd, subject to the explicit class/candidate
cap. A correct exhaustive exclusion proves primality. If beyond cap,
return UNRESOLVED. No independence or common-torus assumptions between
unlinked components are made. The grouping does not add new order
factors; it removes provably impossible sign assignments.

The independent verifier uses companion-matrix powering, a separate
connected-component traversal, and direct CRT construction, and checks
all child certificates recursively. A malformed component list is
rejected. Trial proofs remain confined to the explicit small base.

## Reproduction

Run in this directory with sibling source paths:
```
export PYTHONPATH=../v0.9.12-sewn:../v0.9.13-phase-proof
python replay.py
python diagnose.py
python full_replay.py
python wide_target.py
```
The replay and full replay have the identical v0.9.13 fresh manifest, trial
bound 10000, CRT cap 4096, node cap 128, folded-residual cap 12, W=1024,
L=256. No wall-clock cutoff. The targeted 256-bit follow-up uses W=4096,
L=1024, same remaining caps; selected by largest existing witnessed
modulus among unresolved 256-bit cases, not by factor truth.
The solver is dependency-only (no external prime/factoring oracle);
truth used only in regression tests. Timing is host software time,
not silicon performance.

## Initial results

The six previous unresolved fresh primes were rerun. One 192-bit case
was recovered at the same fold budget: certified modulus width 87 bits,
256 signs -> 4 signs (64x fewer), 181104 -> 2829 potential small divisors
with the unchanged cap of 4096. Reported end-to-end time 2.285 s.
The other five remain unresolved at matched caps despite all six cases
reducing to two coupled sign components.

Cross-dependency audit: 12 distinct residuals, 16 distinct certified
prime factors above 10000; no nontrivial pairwise residual GCD and no
certified large prime from those dependencies divides another residual.
Thus simple shared-factor reuse does not resolve these remaining trees.

See diagnostics.json and failed_replay.json. Evidence is finite; no
claim of general primality complexity or factoring breakthrough.

Full 36-input matched replay (same caps): 128-bit 6/6, 192-bit 5/6,
256-bit 2/6, total 13/18 primes certified (previously 12/18).
All 18 composite controls rejected; exhaustive small-range regression
2..10000 had 1229 primes, 6974 proper-factor verdicts, 1796 composite
witnesses, no unresolved/incorrect verdicts. New solver-only batch
times including internal certificate verification, excluding external
regression checks: 6.122 s, 9.755 s, 17.977 s.

The closest remaining 256-bit root at larger W=4096,L=1024 certified
in 9.148 s. A 40-bit factor 896881816037 from the 250-bit neighbor
residual was recovered by the native single-phase fold in 0.198 s.
The resulting closure modulus is 140 bits (previously 102) and
the independent certificate checks four sign classes and zero
possible small divisors.

For the input-specific CLI:
```
python coupled.py 101 --fold 1024 256
```

## Wider sweep of all five remaining failures

At W=4096,L=1024 we completed the full finite schedules for all five
remaining failed roots (retaining the focused first run). No walls or
time cutoff added. For proper factors, channels stop at the checked
witness; unknown residuals exhaust the configured channels.

| root width | N prefix | solver seconds | witnessed modulus bits | result |
|---:|---|---:|---:|---|
|256|9218612986|9.1483|140|PRIME|
|192|3538498626|4.7827|189|PRIME|
|256|9856995000|9.5250|84|UNRESOLVED|
|256|1081615471|10.5821|51|UNRESOLVED|
|256|1041477248|10.4385|22|UNRESOLVED|

Summed solver time 44.477 seconds. Cumulative holdout prime proofs,
including the matched smaller schedule: 128-bit 6/6, 192-bit 6/6,
256-bit 3/6; 15/18. This is an adaptive replay of previously known
inputs, not a new blind benchmark; the 18 composite controls are from
the matched lower-budget replay. All three unresolved 256-bit cases
are archived.

The successful 256-bit run spent 8.120 s in two unsuccessful residual
folds (210 and 160 bits), nearly 89% of the solver time. Since a
certificate needs only sufficient witnessed order information, this
motivates an interleaved dependency schedule that tests certificate
closure as each child factor certifies instead of requiring both
neighbor trees to finish before testing. No such scheduling speedup
has been implemented or claimed in this checkpoint.
