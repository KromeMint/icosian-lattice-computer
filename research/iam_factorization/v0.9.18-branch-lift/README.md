# v0.9.18 — native phase-branch lift

Parent: be50beeb992380b09548f16432868ae086af774d
(v0.9.17 mixed orthogonal chords). The two exact common-power
relations and nine doubling relations are retained rather than
erased by the shared exponent. Research branch only.

## Exact rank calibration

For a literal trace t, T_0=2, T_1=t, T_(k+1)=t*T_k-T_(k-1).
Define rank r as the least positive k with T_k(t)=2 over the
golden quadratic algebra modulo a prime p (including split embeddings).
In the nondegenerate case this is the lcm of the spectral root orders;
at repeated roots it is trace-return rank, not a claim about the
unipotent companion matrix order. Split case bound p^2-1; inert case
bound p^2-chi, where chi is the discriminant character. Strip all
prime divisors from that bound to find the exact rank, independently
check minimality by companion-matrix powering.

Calibration: every eligible p<=4096, p>5 (561 primes) for all eleven
literal native pairs. 6171 rank pairs, zero violations of
r_t/gcd(r_t,m)=r_u/gcd(r_u,n) for T_m(t)=T_n(u); negative sign
uses 2m,2n instead. No target factor information used.

Common-power pair t=1/2, u=-1+3phi/2:
rank ratios 1:1 at 212 primes; 1:3 at 349 primes.

Pair t=-4/3, u=-2/3+4phi/3, with T_2(t)=-T_2(u):
rank ratios 1:1 (91), 1:2 (189), 1:4 (188), 2:1 (93).

## Lift test

The unchanged shared exponent E has 18906 bits, v2(E)=12,v3(E)=7.
The exact pair relations select the branch stages. Retain all values
E/2^j (j=0..12) and E/3^j (j=0..7). Full E occurs in both
labeled stage chains (21 logged rows, 20 unique exponents per pair).
At each record compute norm-gcd and coefficient-content-gcd of
T_K(t) +/-2, T_K(u) +/-2, T_K(t) +/-T_K(u).
For each of the eleven pairs, test the four target-independent
rectangular variants E/2^12, E/3^7, E/(2^12*3^7), E/2^11.
Existing fold kernels and L=1024 unchanged. Literal trace signs
retained, including on odd exponents. All folds compared with
matched previous full-E results; no new target-dependent width or
external factorizer. The content check is at the seed stage; the
existing rectangular kernels remain unmodified.

Six outstanding composite dependencies: no proper factor.
Per residual 231 logged seed rows and 41 complete pair rectangles,
3 identical lifted-trace exclusions, 42,991,616 logical coordinates.
Total 257,949,696 logical coordinates across the six (not scalar op
count). All 41 rectangles complete at L=1024.
Host worker times: 181-bit 37.615s; 200-bit 39.487s; 219-bit 44.180s;
243-bit 50.093s; 247-bit 49.457s; 253-bit 48.014s.
Parallel wall 50.150s. No new closure or root proof claimed.

## Matched historical composite benchmark

Use every sample in v0.9.12-sewn inputs.json plus all composite
controls in the already fixed fresh_manifest.json from v0.9.13
(83 inputs). Compare identical 11 literal pair seed expressions
at full E against all 19 proper 2/3-adic deflation stages, not
against the old whole IAM solver. No fold search in this secondary
seed replay and no truth-factor data provided to the solver.
All completed, 16.271s parallel wall.

| Inputs | Full E | Branch stages |
|---|---:|---:|
| 64 rough 47/48-bit composites | 48 | 49 |
| 1 rough 144-bit composite | 0 | 0 |
| 6 fresh 128-bit composite controls | 0 | 0 |
| 6 fresh 192-bit composite controls | 0 | 0 |
| 6 fresh 256-bit composite controls | 0 | 0 |

Differential recovery on rough48_36, N=153381417593141:
factor 11894651, cofactor 12894991. First witness from triangle
pair 7 (-1/5,-49/25), T_2(t)=u, with K=E/4096.
gcd(T_K(t)+2,N)=11894651. Full E had no proper seed witness across
the 11 pairs. This is a positive matched seed-only ablation, not a
claim that the original complete IAM fold could not factor this
historical sample. No new large-bit factor recovery.

All result ledgers and exact rank rows retained. Verify rank records,
representative proper-factor witnesses and the branch-only control
with independent companion matrices.

## Reproduce

From this directory with all sibling research sources, unpack the
JSON archives here and in v0.9.15/v0.9.16/v0.9.17 as needed:
```sh
sha256sum -c SHA256SUMS
for dir in . ../v0.9.15-holonomy-atlas ../v0.9.16-orthogonal-atlas ../v0.9.17-mixed-orthogonal-chords; do
  (cd "$dir"; for f in *.json.gz; do [ ! -f "$f" ] || gzip -dc "$f" > "${f%.gz}"; done)
done
export PYTHONPATH=../v0.9.12-sewn:../v0.9.15-holonomy-atlas
python verify_branch.py
# Optional full replay
python rank_branch_audit.py
python branch_lift.py
python branch_replay.py
python verify_branch.py
```
The finite selected tests establish the native rank relationships and
one new matched seed recovery, not a general asymptotic factoring gain
or a universal prime proving limit.
