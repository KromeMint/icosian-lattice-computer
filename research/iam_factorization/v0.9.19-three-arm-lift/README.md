# IAM v0.9.19 — Reapproach: ordered three-arm native lift

**December 8, 2026 — Research checkpoint.** Parent: v0.9.18,
`74da02e4a1bad66937eecec3dd0919a0ddc23a2c`. Preserve the existing
proofs and previous successful runs; no change to the production branch.

Aaron's correction was that either our order was wrong or the lift was
not carrying correctly with the three arms. The reapproach finds two
concrete structural omissions: we reduced ordered three-arm geometry
to independent pair traces, and filtered out a finite order-three
rotor that was actually the native transporter between cubic arms.
The earlier common power order was not simply an arithmetic error:
combining split embeddings by LCM hid their asymmetric arm orders.

**Result:** Both omissions are corrected and verified. All six outstanding
dependencies completed the new tests; no new proper factor was recovered.
This is a structural and computational correction, not a claim of
256-bit proof completion. Prior root proof counts remain 6/6 at 128 bits,
6/6 at 192 bits, and 3/6 at 256 bits.

## 1. Carry the complete ordered native triangle

Let the vertices be anchor (a), target (r), and orthogonal origin (u).
Set

```
e = u - a
f = r - u
d = r - a = e + f
A = d conj(e)      chord_leg
C = e conj(f)      branch_return
B = d conj(f)      chord_return
```

Quaternion associativity implies exactly

```
A C = d conj(e) e conj(f) = |e|² B.
```

These three words share a common quadratic plane. Their imaginary
parts satisfy Im(A) = -Im(C), Im(B) = Im(C). All three projective
phases η(Q) = Q / conj(Q) therefore commute in that common plane, and

```
η_A η_C = η_B.
```

This is not an assumption of commutativity for arbitrary quaternions.
It follows from these particular triangle words. Invertibility is
checked modulo the candidate before evaluating a projective phase.
In the golden algebra, with x = Tr(η_A), y = Tr(η_C), z = Tr(η_B),
the trace identity is

```
x² + y² + z² - xyz = 4.
```

Exact integer-pair arithmetic in Z[φ], φ² = φ + 1, checks all 2,640
orthogonal-origin triangle motifs. No violation of either the
quaternion relation or trace identity. There are 2,010 distinct
ordered raw triples and 34 distinct literal ordered trace triples.
The experiment deduplicates by ordered trace triple, retaining one
representative raw plane and sign convention per triple; it does not
claim to exhaust all distinct raw embedding geometries.

| Finite-arm flags (A,C,B) | Motifs |
|---|---:|
| false,false,false | 1920 |
| false,true,false | 120 |
| false,false,true | 360 |
| true,true,true | 120 |
| true,false,false | 120 |

720 motifs have at least one finite arm. Finite does **not** mean
irrelevant in a coupled geometry.

## 2. Find the native third arm, rather than inventing one

The original cubic pair (direct pair 199 in v0.9.17) came from
anchor 119, target 75, orthogonal origin 45. The three literal raw
quaternion words, written as pairs of coefficients in Z[φ], are:

```
A = ((3,-1), (-1,1), (1,-1), (1,-1))
C = ((-1,-1), (1,-1), (-1,1), (-1,1))
B = ((1,-1), (1,-1), (-1,1), (-1,1))
D = (6,-3)                  common imaginary squared length
Tr(η_A) = 1/2
Tr(η_C) = -1 + 3φ/2
Tr(η_B) = -1
```

The earlier finite filter omitted B. Yet its phase b = η_B has
norm 1 and trace -1, so b²+b+1=0 and b³=1. It is the genuine
order-three rotor, nonidentity away from characteristic three.
Write z=η_A, ω=b⁻¹. Then η_C⁻¹=zω and η_A η_B=zω²; the cycle is

```
z  --ω-->  zω  --ω-->  zω²  --ω-->  z
```

The corresponding three traces are
t=1/2, u=-1+3φ/2, v=1/2-3φ/2.
They share T₃(t)=T₃(u)=T₃(v)=-11/8,
where T₀=2, T₁=t, T_(k+1)=t T_k-T_(k-1).

A convenient exact model uses γ²=-15,

```
z=(1+γ)/4
ω=(-1-√5 γ/5)/2
√5=2φ-1.
```

The native map sends γ to four times the signed imaginary component
of η_A, hence γ²=-15. It sends the model's z to η_A, ω to η_B⁻¹,
and zω² to η_Aη_B. This is the same transporter from the original
triangle, not a new externally imposed root of unity.
The source mapping and literal cubic rotation are checked across
all 561 eligible calibration primes and all six large residuals
(567 moduli). The proof of the source relation itself is exact over
the golden algebra, independently of the modular samples.

## 3. Order must be carried per embedding

The trace-return rank is the least positive k with T_k(t)=2 in the
specified residue algebra. This is a spectral trace-return rank, not
an unconditional assertion about the companion matrix order at
repeated roots. For p>5, test all 561 primes through 4096, using
the split and inert field bounds and stripping prime divisors with
explicit minimality checks. At split primes retain both golden
embeddings, rather than only the joint LCM.

| Algebra | Rank ratio (t:u:v) | Count |
|---|---|---:|
| Split embeddings | 1:1:1 | 136 |
| Split embeddings | 1:3:3 | 128 |
| Split embeddings | 3:1:3 | 144 |
| Split embeddings | 3:3:1 | 144 |
| Inert primes | 1:3:3 | 285 |

276 split primes give 552 embeddings. In particular, 288 embeddings
(144 split primes) have one shorter golden arm. Combining split
embeddings by LCM makes the two golden arms' joint ranks identical,
concealing which arm is shorter. The previous joint calibration
yielded the correct joint rank, but was insufficient to carry arm
identity. Retain orientation, the field embedding, and the
finite transporter together.

## 4. Correct lift: separate carrier power from the cyclic label

The old shared exponent E has 18,906 bits, v₂(E)=12, v₃(E)=7.
If we act by plain powering on zωʰ, then

```
(zωʰ)^k = z^k ω^(hk mod 3).
```

For k divisible by 3, all three arms collapse. For k≡1 mod 3
their labels are preserved; for k≡2 mod 3 the nontrivial labels
are exchanged. Merely increasing the exponent cannot restore a
lost branch.

Set K=E/(2¹²3⁷). Retain the common carrier and the exact C₃ tag
as separate state, and examine two distinct operations:

```
ordinary lift:    (z, h) -> (z^k, h k mod 3)
transported lift:(z, h) -> (z^k, h)  -> z^k ω^h
```

The transported lift is a deliberately defined tagged construction;
it is not asserted to equal ordinary powering when k is divisible
by three. Its interpretation as a larger useful IAM computational
primitive still needs positive ablation evidence. It does preserve
the literal native transporter and all three cyclic arms; their
cubes remain equal.

Test all 13×8=104 simultaneous two-adic and three-adic stages,
k=K 2^i 3^j, 0≤i≤12, 0≤j≤7. For every representative triangle
keep signed phase vectors in a common plane and check closure
η_A^k η_C^k=η_B^k at every stage. Cross-check the trace recursion
at three boundary stages. Check each arm against ±1 and all
cyclic pairs against each other and inverse, keeping norm-GCD
and content-GCD. Independently check both ordinary and transported
cubic realization at every stage. The full-E collapse is a control.

## 5. Fold a closed triangle in the correct coordinates

Since B=AC for the phase vectors, the equation A^i C^j=B^k
reduces to A^(i-k)=C^(k-j). There are two independent signed
differences, not three freely independent arms. The third arm
must still be retained and checked as part of the relation.

The oriented fold uses exact four-coordinate phase differences,
not only projected scalar trace equalities. The ring norm and
coefficient-content GCD are both checked. A column polynomial
selects potentially nonunit rows, and literal oriented refinement
retains signs and distinguishes exact/full-modulus aliases from
proper factors. A small detected exact global period may compress
repeated power states. The bounded-rectangle experiment covers
the two signed signs of nonzero offsets from 1 through L=1024
(and separately the single-arm axes through L) at K and E/3⁷.
It does not cover every possible exponent, cube offset, or higher
holonomy.

There are 68 triangle rectangles per residual (34×2) and nine
cubic rectangles (three arm pairs at K, E/3⁷, E with retained
tags), 77 in total. The cubic tag portion is deliberately
also evaluated using an exact independent short-state map.

## 6. Exact C₃ compressed closure

For tagged lanes A=gωᵃ, B=gωᵇ, the signed comparison
A^i=B^(s j), with s=±1, is equivalent to

```
g^d=ω^h
d=i-sj
h=(s b j-a i) mod 3.
```

Both norm and content tests survive multiplication by a unit
norm phase (unit multiplication is invertible over the coefficient
algebra). A rectangular interval in j produces h linearly modulo 3;
three consecutive values suffice to exhaust the residues present
in each interval. The mapping was checked exhaustively against
the literal enumeration at widths 1,2,3,4,8,12,23.

At width 1024, three cyclic comparisons and two signs give
6,291,456 logical coordinates per exponent variant, reducing to
9,214 distinct signed-difference C₃ states (about 682.8× fewer
state evaluations than literal coordinates). This ratio is exact
coordinate compression, not measured wall-clock speedup over
the whole IAM solver.

Across six residuals and three variants, the short-state
experiment covers 113,246,208 logical coordinates in 165,852
distinct state evaluations. Every scan completed with no proper
factor. These are duplicate coverage of the cubic part of the
oriented fold, not additional independent search volume.

## 7. Completed tests and timings

Same six outstanding residuals as v0.9.16/v0.9.18; no
target-specific changes in E or L. All six completed.

| Residual bits | General three-arm worker | C₃ compressed scan | Result |
|---:|---:|---:|---|
| 181 | 243.066 s | 0.439 s | UNKNOWN |
| 200 | 251.308 s | 0.469 s | UNKNOWN |
| 219 | 274.894 s | 0.442 s | UNKNOWN |
| 243 | 306.605 s | 0.554 s | UNKNOWN |
| 247 | 300.816 s | 0.519 s | UNKNOWN |
| 253 | 297.346 s | 0.419 s | UNKNOWN |

General scan: six concurrent workers, 306.808 s elapsed wall.
Short-state timings are serial per residual, 2.842 s summed.
Triangle exact enumeration: 0.710 s. Cubic rank calibration:
0.645 s. These are timings from this host, not portable estimates.
The general path is intentionally exhaustive within its selected
bounded domain and currently slower than the earlier pair scan.

Each residual completed 3,536 ordered triangle stage records,
104 cubic stage records, and 77 rectangles. Across all six:
21,216 triangle stages, 624 cubic stages, 462 rectangles and
968,884,224 logical signed rectangle coordinates. The count
is coverage, not scalar operation count; aliases make many
logical coordinates equivalent, and other searches overlap.
All recorded seed GCD values were 1 or the full modulus;
all rectangle records finished without a proper factor.
No new root proof or dependency closure claimed.

## 8. What is established, and the next push

1. The triangle has an exact ordered native closure. It is wrong
   to discard a finite arm merely because it has finite order.
2. The missing cubic transporter is present in the original
   actual node/chord construction, with its sign and exact order.
3. The rank asymmetry is real at the split embedding level.
4. The usual shared exponent collapses C₃, whereas a carried tag
   preserves it by construction. This is a precise lift design
   issue, not evidence that the shared exponent alone was wrong.
5. The C₃ fold is an exact compression. But geometry preservation
   and more logical coverage do not in themselves establish a
   factorization gain. The six outstanding residuals remain open.

Next: make the ordered signed native word, embedding label,
and finite transporter part of the general carrier representation;
use the compressed C₃ fold directly rather than the expensive
literal cubic rectangles. Run a matched ablation on fixed
historical inputs, comparing full-E, ordinary deflated and
tagged three-arm lifts with fixed budgets. Then test other
native holonomies and genuine noncommuting ordered products
without assuming scalar trace equality represents the full
state. Avoid collapsing conjugate or orthogonal phases before
the native geometry determines the relation. A recovery must
produce a proper divisor of its residual and a verified proof
dependency, not merely a full-modulus alias. No claim that
this next experiment has already run.

## 9. Reproduce and audit

All programs and logs are included, with compressed JSON
ledgers. From this directory in the research tree:

```sh
sha256sum -c SHA256SUMS
for dir in . ../v0.9.15-holonomy-atlas ../v0.9.16-orthogonal-atlas ../v0.9.17-mixed-orthogonal-chords; do
  (cd "$dir"; for f in *.json.gz; do [ ! -f "$f" ] || gzip -dc "$f" > "${f%.gz}"; done)
done
export PYTHONPATH=../v0.9.12-sewn:../v0.9.15-holonomy-atlas
python verify_native_source.py
# Optional replay, general pass takes several minutes:
python triangle_closure.py
python cubic_audit.py
python cyclic_fold.py
python three_arm_lift.py
python verify_native_source.py
```

`verify_native_source.py` reconstructs the original raw source
triangle, checks the modular homomorphism and rotor at all
567 moduli, audits the completed GCD records and coverage counts.
It is not a separate replay of every modular rectangle or a
complete independent rank calculation. Use the full replay for
those checks. The report and raw results retain both the
positive structural findings and the negative factor result.
