# IAM factorization v0.4 — interval support and native lane-coordinate folding

Checkpoint building directly on v0.3. All calculations are exact integers.
The complete v0.3 phase-projection code, native golden-pair carrier, and
earlier paired wheel are included unchanged. The two new methods are
`interval_join.py` (CRT meet-in-the-middle) and `lane_index.py` (quotient
coordinate, variable-period support with selective CRT refinement).

Research provenance: IAM Boolean v0.5 native carrier
https://github.com/KromeMint/icosian-lattice-computer/tree/main/research/iam_boolean/v0.5 .
The CRT meet-in-the-middle idea has clear prior art in Markus Hittmeir,
"Integer factorization as subset-sum problem", Section 6, Algorithm 6.1
(2022 preprint, later Journal of Number Theory),
https://arxiv.org/abs/2205.10074 .
Our range join is an independently derived implementation of this known
idea with arbitrary signed interval clipping, native phase filtering,
and matched checked-state traces. We do not claim priority for the CRT
range join, Fermat factorization, or modular sieving. The native
variable-period dyadic lane representation and its exact quotient
implementation are the IAM integration under test, not an assertion of
novel algebra. Extra prime masks are classical congruences, not
additional hardware clocks. No FPGA or quantum execution is claimed.

## 1. Domain and invariant (inherited)

The input is positive odd N, known common factor width k>=2. We seek
all p<=q with pq=N and p,q in [2^(k-1),2^k-1]. The method also accepts
non-prime odd factors. For a=(p+q)/2, b=(q-p)/2, we have

    D(a)=a^2-N=b^2; p=a-b; q=a+b.

Let L=2^(k-1), H=2^k-1, u=max(L,ceil(N/H)),
v=min(H,floor(sqrt(N))). If u>v the factor interval is empty.
Otherwise the exact necessary mean interval is

    [ceil(sqrt(N)), floor((u^2+N)/(2u))].

This follows from monotonicity of p+N/p on 0<p<=sqrt(N):
for x<=y<=sqrt(N), (x+N/x)-(y+N/y)=(y-x)(N/(xy)-1)>=0.
The partner bounds are checked at the end. The full signed gap
and its string recurrence are maintained between surviving means:

    D(a+d)=D(a)+d(2a+d).

For fixed d, the increment's next difference is 2d^2, so the
original square string and its first/second difference strings
remain exact. We never replace full signed D by a residue.

For e>=3, v0.3 represents the projected phase condition
D(a) square mod 30*2^e as disjoint lanes a=r mod h with
h=15*2^j, 3<=j<=e. The proof is summarized next so that the
present build can be audited independently.

## 2. Exact dyadic support lemma (v0.3)

For an integer x and precision E>=1, reduce x to d mod2^E.
If d=0 it is a square; otherwise write d=2^v u, u odd,
0<=v<E. The condition is exactly

    v even and u=1 mod 2^min(3,E-v).

Proof: a nonzero square has even valuation, and odd squares are
1 mod8. For the converse take out 2^(v/2). For an odd unit with
the indicated low bits, 1 is a root through precision min(3,E-v).
If odd r squares to u mod2^j for j>=3, try r+t*2^(j-1),
t=0 or 1. The difference of squares is t*r*2^j mod2^(j+1),
so one t corrects the next bit; induction yields a root.
This proves the finite modulus condition, not integer squarehood.

For projected precision E=e+1, a lane prefix a=r mod2^j
determines D(a) mod2^min(E,j+1) when j>=1, since
(a+2^j z)^2-a^2 is a multiple of 2^(j+1). Refine only
undecided prefixes. Nonzero valuation and observed unit bits
determine accept/reject when the above criterion is resolved.
At full depth e, all E bits are determined. Require output
j>=3. The binary children partition their parent, so accepted
classes are disjoint and exact. An unresolved prefix at depth
j>=3 must satisfy a^2=N mod2^(j-1). Odd N has at most four
roots mod2^m for m>=2: for a fixed odd root y and another x,
(x-y)(x+y)=0 mod2^m, one of the factors is 2 mod4 and
the other is divisible by 2^(m-1). Hence x=+-y mod2^(m-1),
at most four roots. Each root at precision j-1 lifts to at
most two prefixes of length j. Thus O(1) undecided prefixes
per depth, O(e) nodes and accepted classes. CRT with the at
most fifteen residues mod15 satisfying D(a) square mod15
gives a disjoint set of O(e) lanes with h=15*2^j.
For ordinary (nonprojected) precision choose E=e instead.
The projected condition equals the possible means of odd
product residue pairs modulo 30*2^e: (r,s) maps to
(a,b)=((r+s)/2,(s-r)/2) modulo 15*2^e, and the inverse
is (a-b,a+b). Division of the pair is well defined modulo
the half-modulus; changing a or b by the half-modulus
does not affect its square modulo the doubled modulus.
The condition a^2-b^2=N there is directly equivalent.

The requirement 120|h fixes the software H30 address
(clock,phase)=divmod(r mod120,30) over each lane.
Native golden quaternion clock operations are unchanged;
geometric antipode remains separate from arithmetic sign.

## 3. Exact signed CRT interval join theorem

Let m,n be coprime positive integers and let R and S be
sets of canonical residues modulo m,n. M=mn. Define

    X={r*n*(n^-1 mod m) mod M : r in R},
    Y={s*m*(m^-1 mod n) mod M : s in S}.

For modulus 1, use the sole residue 0 and lift 0.
By CRT, (x+y) mod M for (x,y) in X x Y is exactly the
joint support. The map from the pair to its residue is
one-to-one: reducing its sum mod m recovers r, mod n
recovers s. The lift maps themselves are injective for
the same reason.

For any integer interval [L,U], including negatives,
partition it into clipped cycle intervals
[bM+L_b,bM+U_b], with 0<=L_b<=U_b<M.
Extend sorted Y by Y+M; call this doubled sorted list Y2.
For each x in X, the exact compatible y' in Y2 are those in

    [L_b+M-x, U_b+M-x].

Every such y' gives a unique output a=bM+x+y'-M.
Proof: for any compatible y, x+y lies in [0,2M-2].
If its canonical residue is t, the required sum t+M has
exactly one representative x+y' with y'=y or y+M.
The chosen range is equivalent to t in [L_b,U_b].
Conversely the inequality on y' directly gives t in that
range and ensures both residue constraints. Its width
is less than M, so it cannot include both y and y+M.
CRT uniqueness and disjoint cycle intervals prove that
every supported a is emitted exactly once. QED.

Binary search lower and upper endpoints yields a range
query with O(|X| log(|Y|+1)+Z) comparisons/output
operations per clipped cycle, Z emitted outputs. A second
implementation traverses X in descending order, so the
two endpoints in Y2 are nondecreasing. Two forward
pointers then produce the same set in O(|X|+|Y|+Z)
comparison/output operations after sorting. These are
operation bounds, not unit-bit-cost complexity bounds.
Constructing and sorting the half lists requires at least
their cardinalities, and Z may be large: no polynomial
factorization conclusion. Generic membership below is
verified for negative, empty, singleton, multi-cycle and
wrap-crossing intervals.

In the factorization implementation the selected support
consists of the projected base modulus 120 and a prefix of
the 16 extra prime tests. The halves are greedily balanced
by their actual residue counts. The selected prefix is
chosen by a deterministic approximate work score based on
span, half-list counts, and average emission count over
cyclic translations; this estimate is not a worst-case
bound. We do not use the unknown factors to choose the
plan. Unselected primes and the full high-depth dyadic
criterion are tested on the emitted a. Since the low
base support contains every high-depth projected phase,
no true high-depth survivor is lost. All survivors are
sorted before exact D checks, reproducing the previous
ascending mean order. Memory and emitted-candidate
budgets explicitly give UNKNOWN, not a false negative.

## 4. Exact quotient lane-refinement theorem

Let a native accepted lane be a=r+h*j, with 120|h.
The intersection with integer interval [L,U] is exactly

    j_min=ceil((L-r)/h), j_max=floor((U-r)/h).

The interval is empty iff j_min>j_max. In that case no
candidate from that lane can occur. This uses precise
integer division for both positive and negative endpoints.

For a new prime ell coprime to h, define the accepted
residue set S_ell={s mod ell : s^2-N square mod ell}.
For each s in S_ell define

    j0=(s-r)*h^-1 mod ell
    r'=r+h*j0; h'=h*ell.

Then a=r+h*j meets the new condition iff it lies in
exactly one child a=r' mod h'. Proof: reduce
a=r+h*j mod ell, solve the unique j residue via the
inverse, then substitute j=j0+ell*t; conversely every
child obeys both parent and new constraint. Distinct s
are disjoint, so the children partition the compatible
parent support. A child with empty quotient bounds may
be deleted without loss. Induction proves exactness
for any finite sequence, including an adaptive number
of folds on different lanes. Every child has 120|h',
and r' mod120=r mod120, retaining its clock address.

We do not fold all extra primes into a massive expanded
wheel. The implementation folds only the first 0, 1, 2
or 3 primes on lanes whose clipped index count exceeds a
fixed threshold (default 100000); deeper or sparse lanes
may stop early. Each leaf remembers how many prime masks
were consumed. The remaining masks are applied to the
leaf's quotient index, not to the original mean coordinate.

### Quotient mask

For an unfurled prime ell, its condition in j is

    (j+h^-1*r) mod ell in {h^-1*s mod ell : s in S_ell}.

A single template word per (h,ell) may therefore be reused
by all equal-period lanes: encode the set on the right,
repeat the word, shift by (j_start+h^-1*r) mod ell, intersect
the index mask, and clip to the local index block width.
The identity follows by multiplication by h modulo ell,
which is invertible. Thus the masked index block has
ones exactly at compatible j. Different periods can use
different templates. Sparse intervals are checked directly
in j rather than allocate a mask. For every bit index i
the emitted mean is r+h*(j_start+i). This map is injective
inside a lane, and different lanes are disjoint by refinement.
After each interval query, sort survivors in mean coordinates.

For a lane of clipped length Q the method materializes
at most Q index positions across its blocks, not U-L+1 raw
positions. For disjoint leaf lanes exact total indexed support is

    sum_leaf max(0, floor((U-r)/h)-ceil((L-r)/h)+1).

This is an exact count computable without visiting j.
Although the index masks operate on packed words, the count
is useful for measuring the support eliminated before packing.
If many leaves exist, iteration, preprocessing, big-integer
operations and candidate sorting can dominate; a reduction
in indexed positions is not on its own a runtime claim.

## 5. Factor correctness and budgets

Let a true factor pair p<=q in the given bounds have mean a.
It lies in the necessary interval and has D(a)=b^2.
Therefore all native and additional prime constraints hold.
The range join emits a, or the disjoint quotient refinement
retains a in exactly one leaf. Every subsequent mask
preserves it. If no budget intervenes, it is reached in
ascending a. Conversely, when isqrt(D)^2=D, a-b and a+b
have product N; positivity/width and exact multiplication
are checked. The interval is finite and covered by disjoint
windows, so complete enumeration is exact.

Status semantics:
* FOUND: a checked factor pair (first-factor mode). Does not
  assert full enumeration or provide a general primality test.
* EXACT: all factor pairs within stated widths enumerated.
* UNKNOWN_SPAN_BUDGET / UNKNOWN_CHECK_BUDGET:
  incomplete due to the specified numeric span or exact checks.
* UNKNOWN_EMIT_BUDGET / UNKNOWN_MEMORY_BUDGET:
  CRT output or half-list cap encountered.
* UNKNOWN_INDEX_BUDGET / UNKNOWN_CANDIDATE_BUDGET / UNKNOWN_FOLD_BUDGET:
  quotient indexed support, window survivor buffer, or fold node cap
  encountered. A partial window may not be fully examined.

The numeric span logically covered is not the physical
support count; an early first-factor result can cover extra
positions because the last selected window is filtered before
testing its sorted candidates. Report both metrics. The raw
v0.3 span, join emitted candidates, and quotient indexed
positions measure different representations; the latter two
are not direct operation/time units. This remains
difference-of-squares factoring with known width. Worst-case
span is exponential in input bit length; for a fixed prime
set the surviving density does not generally vanish. No
polynomial-time factorization, RSA-scale result, P=NP,
or hardware acceleration has been proved.

## 6. Exact regression

The following all PASS independently:
- 1000 interval join controls (binary-search and sweep, including
  negative, wrapping, empty, multi-cycle and singleton intervals)
- 800 disjoint adaptive lane-fold controls
- 372 complete integer factor-set controls vs direct division
- 300 matched checked-state traces and capped searches vs v0.3
- explicit resource-budget checks
- 43562 folded leaves checked against actual golden-pair carrier vertices;
  100 randomized independent Brent factor checks
- unchanged v0.3 8190 dyadic square criteria, 1920 expanded wheel
  comparisons, 26400 high-scale membership tests, 350 segmented
  masks, 788 factor sets, 558 prime density cases, 400 optimized
  block controls, and the earlier native 120 tick/antipode,
  20,000 signed-lift and 514 factor-set tests.

The 34 previous seeded semiprimes were reused without altering
their known factors or manually optimizing by case. All 28
original cases also undergo complete factor-set enumeration.
Same 16 extra primes, same e=64, same max_span=2^35 and
500000 exact-square budget. Four methods are run sequentially:
original v0.3 packed raw mean masks; bounded CRT join;
quotient lane coordinates without extra folds; quotient with
up to two extra folds. All 34 first-factor results, all 28
complete results, exact square-check counts and initial traces (up to 64 recorded entries)
agree. Benchmark records include original factors for
independent validation (not passed to the solvers).

| First factor, 34 cases | Total time (s) | Exact checks | Positions in representation |
|---|---:|---:|---:|
| v0.3 raw mean masks | 26.2057 | 27620 | 43180859184 raw |
| CRT join | 3.4096 | 27620 | 5384242 emitted, plus half lists and range queries |
| quotient, no extra folds | 2.5316 | 27620 | 2213934870 indexed |
| quotient, 2 folds | 1.1256 | 27620 | 449621878 indexed |

23.3x on total measured first-factor wall time over v0.3;
96.0x fewer represented positions, not 96x runtime speedup.
For complete enumeration of the 28 original cases:
v0.3 0.1690 s, join 0.0632 s, quotient without extra folds
0.0292 s, quotient with two folds 0.0261 s; all use exactly
113 final checks in total.
These are single-run sequential Python measurements with
cache reuse, not controlled statistical speed claims.

Largest prior case N=727594782512644031649067:
v0.3 17.2754 s, 27480883200 raw positions; native quotient
with two folds 0.5339 s, 358908408 index positions; both
exactly 23948 square checks and verified factors
662213486579 * 1098731447273. The new last window covers
27635947610 mean positions; this is not materialized.
Other two 40-bit-factor cases also recovered in 0.0823 s
and 0.2420 s by the two-fold variant.

## 7. New blinded random trials

Three 44-bit-factor semiprimes generated by seeded independent
sampling and exact trial-division primality tests (the same
generation routine as earlier). No smoothing or factor
closeness chosen and solver receives only N and k.
All three recover under the same fixed 2^38 span limit,
16 primes, up to 2 folds, 500000 square checks.

| N | p | q | Checks | Lane time (s) | Simple rho time (s) |
|---|---:|---:|---:|---:|---:|
| 149694955512972683795103641 | 10982578873927 | 13630219025183 | 9299 | 0.715 | 2.658 |
| 184022773470475250526226079 | 11975233930789 | 15366946026611 | 67445 | 1.676 | 1.880 |
| 202749223293498124038376247 | 12670939977893 | 16001119383979 | 54098 | 1.526 | 3.103 |

This is a small sample, and the simple Floyd rho control is
not a strong modern factorization baseline. The batched-GCD
Pollard-Brent control (no width input) is included with a
separate matched run, along with two larger 48-bit-factor
trials using 20 extra primes and up to three folds.

The separate batched-GCD Pollard-Brent comparison includes
26 inputs with factor width 20 through 44. All 26 are solved
by both methods, with identical product certificates. The
native lane configuration is faster in 18 individual trials,
but the total times are 5.110 s for lane2 and 3.064 s for
Brent. At 44 bits, Brent wins all three trials. The baseline
does not receive the known-width hint. This is an honest
control rather than a claim to beat fast general factoring.

### Expanded 48-bit-factor trials

Two additional independently seeded pairs; exact trial division
verifies primality. A fixed 20-prime configuration uses the 16
earlier primes plus 71,73,79,83, up to 3 folds, 500000 final
checks, numeric span cap 2^41, quotient index cap 2^36.
Brent receives a separate 20-million-evaluation cap.

| N | p | q | Initial lane result | Initial checks | Time (s) |
|---|---:|---:|---|---:|---:|
| 46643866084187483071018522043 (96 bits) | 192394747078459 | 242438355477377 | FOUND | 30792 | 6.775 |
| 38817131738591566251460724341 (95 bits) | 157517198518781 | 246431069772761 | UNKNOWN_SPAN_BUDGET | 133926 | 17.908 |

Both initial Brent trials exhaust the 20-million-evaluation cap.
Do not count a resource exhaustion as primality or as proof
of a general advantage. We run a separate recovery with the
same lane parameters except a 2^43 raw-span cap; for Brent
the enlarged cap is 80 million evaluations. The second lane
trial recovers the precise factor pair after 301745
exact square checks and indexed support is 61511125349
positions. The recovery time is 64.004 s, showing that interval
size remains the limiting factor at this scale. The first
Brent recovery finds its pair in 26707070 evaluations (8.392 s).
The original failed runs are retained alongside the recoveries.

The second Brent recovery also succeeds: 52376702 evaluations,
13.155 s. Across the two 48-bit-factor inputs, one lane
trial finishes faster than this Brent control and one is
substantially slower. Across the whole carried-forward and
fresh corpus, all 39 semiprimes have verified factors
(34 old + 3 new 44-bit-factor + 2 new 48-bit-factor).
The last one required the enlarged span cap. Only the 28
original inputs were fully enumerated in this checkpoint;
the others are first-factor results.

## 8. Reproduction

Standard Python 3.10+, no external libraries or hardware required.
Run from this directory:

    python -B verify_wheel.py
    python -B verify_compression.py
    python -B verify_interval.py
    python -B verify_native_address.py
    python -B verify_brent.py
    python -B benchmark_interval.py
    python -B benchmark_interval.py --fresh
    python -B benchmark_extended.py
    python -B benchmark_extended.py --matched
    python -B recovery_extended.py
    python -B lane_index.py 727594782512644031649067 40 --first --trace

Large recovery can take over a minute in Python. Archive includes
all generated JSON/CSV/logs, exact product certificates,
the same original test inputs, native trace with golden-pair
quaternion vertices, and unchanged lower-level scripts.

## 9. Next target: reduce the mean interval itself

The largest remaining cost is not the exact check but even
the reduced indexed support, when the factor separation is
large. A signed weighted product identity offers a path:

    (mp+nq)^2 - (mp-nq)^2 = 4mnN.

Select weights without knowledge of p or q and partition
the admissible factor-ratio interval. The goal is to prove
a deterministic coverage bound on the weighted mean ranges
and to check that gcd recovery yields a proper factor,
including parity and small-prime conditions. Generalized
Fermat/Lawrence and Lehman methods are prior art (see Hittmeir,
Section 4); the intended IAM integration is a native phase
fold with exact signed string support and honest matched
performance comparisons. This is a future target, not a
proved improvement in the present archive.
