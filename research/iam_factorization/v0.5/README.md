# IAM factorization v0.5 — exact signed weighted ratio atlas

This builds on the v0.4 native interval/quotient fold preserved in
https://github.com/KromeMint/icosian-lattice-computer/tree/main/research/iam_factorization/v0.4 .
The unchanged v0.4 reference implementation and data are included for
reproducibility. New files: ratio_atlas.py, weighted_scan.py,
weighted_factor.py, progressive.py and verification/benchmark scripts.

Prior art: the weighted difference of squares (Lawrence/Lehman),
Farey/Stern-Brocot rational approximation, and CRT sieves are established
mathematical methods. See R. Sherman Lehman, "Factoring Large Integers",
Math. Comp. 28 (1974), 637–646, DOI 10.1090/S0025-5718-1974-0340163-2;
and Markus Hittmeir, "Integer factorization as subset-sum problem",
https://arxiv.org/abs/2205.10074 , especially Sec. 4 and 6.
The contribution tested here is exact ratio-cell bounds, mixed-parity
native phase projection, signed finite-difference support, and progressive
scheduling integrated with the prior IAM software. No priority claim
for rational approximation or weighted Fermat, no polynomial-time
factorization or hardware/quantum speedup claim.

## 1. Exact known-width ratio enclosure

Input N positive odd, k>=2 known, with sought positive factors p<=q,
both k bits. Let L=2^(k-1), H=2^k-1,

    Plo=max(L,ceil(N/H)), Phi=min(H,floor(sqrt(N))).

Reject an empty interval. For every actual balanced pair,
Plo<=p<=Phi and q=N/p. Thus the exact necessary ratio enclosure is

    R=[max(1,N/Phi^2), min(2,N/Plo^2)].

These are rational endpoints, no floating point. Since q<=H<2L<=2p,
every true ratio t=q/p is in [1,2). The enclosure may contain real
ratios that are not integer factor pairs, which is harmless.
Even N can be handled by a separate factor-2 test; this build only
accepts odd N. The equal-width input is supplied to all IAM variants
and is not provided to Pollard-Brent.

## 2. Addition-only mediant atlas

For Q>=1, start interval endpoints 1/1 and 2/1. For ordered adjacent
fractions a/b<c/d, keep the exact signed determinant bc-ad=1.
Their mediant (a+c)/(b+d) has denominator b+d, is strictly interior,
and is reduced (any common divisor divides bc-ad). Both children
[a/b,(a+c)/(b+d)] and [(a+c)/(b+d),c/d] have determinant 1.
Expand iff b+d<=Q. Otherwise terminate that interval. The tree is
finite because child denominator sums strictly increase.

For any reduced u/v strictly between a/b and c/d,
bu-av>0 and cv-du>0 are positive integers, and the determinant
identity gives

    v=d*(bu-av)+b*(cv-du)>=b+d.

So no reduced fraction of denominator<=Q is hidden in a terminal
interval. Conversely each inserted mediant is reduced and qualifies.
Inorder traversal of the leaves emits the exact sorted list
of reduced fractions in [1,2] of denominator <=Q. Adjacent final
centers satisfy determinant 1 and denominator sum >Q. This independently
matches the usual Farey successor algorithm in ratio_atlas.py.
The generation is addition-only (plus comparisons) in the tree;
the subsequent interval computations use rational multiplication/division.

The alternating child branch yields exactly Fibonacci ratios:
3/2, 5/3, 8/5, 13/8, ... = F_(j+1)/F_j. For phi^2=phi+1,
E_j=F_(j+1)-phi*F_j satisfies E_(j+1)=-E_j/phi and E_1=-1/phi.
Thus E_j=(-1)^j phi^(-j). This is an exact golden signed relation
of the alternating branch; it is not a claim that all ratios
are golden or that the golden branch alone covers all factors.

## 3. Ratio coverage and bounded weighted mean theorem

For adjacent final centers m/n and c/d choose the mediant
(m+c)/(n+d) as their common cell boundary. First/last boundaries
are 1 and 2. Intersect each closed cell with R. Every t in R is in
at least one remaining cell (boundary collisions are allowed;
factor certificates deduplicated).

At the boundary the signed linear error of either center equals
1/(n+d) by determinant 1. On a cell between its two boundaries,
the absolute error |m-nt| is maximized at an endpoint, and vanishes
at its center. Therefore on every cell,

    |m-nt| <= 1/(Q+1).

This remains true after clipping. Define
s=2 when m,n both odd, else s=1. Reduced weights cannot both be even.
Since p,q odd, the weighted coordinates

    x=(mp+nq)/s, y=(mp-nq)/s, C=4mnN/s^2

are integers, and x^2-y^2=C. In the mixed-parity branch x,y odd.
The sign of y can be negative; exact square recovery uses |y| and
tests both weighted-factor orientations. For true p,q,

    |mp-nq|=p*|m-nt|<=p/(Q+1).

Since x>=sqrt(C), rationalizing the signed gap gives

    x-sqrt(C) = y^2/(x+sqrt(C))
              <= p^2/[4s sqrt(mnN)(Q+1)^2]
              <= sqrt(N)/[4s sqrt(mn)(Q+1)^2].

The final inequality uses p<=sqrt(N). This is an exact guaranteed
bound on the weighted search radius, without knowing the factors.

### Exact clipped endpoint bound

For any real t>0 with pq=N, the squared coordinate is

    g(t)=N(m+nt)^2/(s^2 t)
        =N(m^2/t+2mn+n^2 t)/s^2.

On an interval [l,u] the function is convex because the second
derivative of m^2/t is 2m^2/t^3>0. Its unique minimum is at m/n,
as also follows from g(t)-C=N(m-nt)^2/(s^2 t).
The maximum is at an endpoint; the minimum is C if the center
lies inside, otherwise the smaller endpoint. If vmin,vmax are
these exact rational values, the necessary integer support is

    lo=ceil_sqrt(vmin), hi=floor_sqrt(vmax).

For nonnegative rational v=A/B, floor_sqrt(v)=isqrt(A//B).
Ceiling adds one iff the floor's square times B is less than A.
No floating-point boundary or missed off-by-one. Drop empty ranges.
The code computes both endpoints rather than using an approximate
universal radius. Native square-string recurrence is unchanged:
D(x+d)=D(x)+d(2x+d), and for fixed d its difference increment is
2d^2.

### Total raw support bound

Each cell span (number of integer positions) is at most

    1+sqrt(N)/(4 n (Q+1)^2),

since m>=n>=1, s>=1 and the preceding radius bound holds over its
whole cell. At denominator n there are at most n+1 centers.
Thus the total support count over all cells is at most

    Q(Q+3)/2 + sqrt(N)*2Q/[4(Q+1)^2].

The second term uses (n+1)/n<=2. This is O(Q^2+sqrt(N)/Q).
It bounds raw positions across all weights, not only the winning
cell, without assuming independence or uniform prime residues.
Choosing Q near N^(1/6) balances these terms at the classical
N^(1/3) scale; this does not improve the general factoring exponent
by itself and is exponential in input bit length. The implemented
denominator cutoff (<=1000), native sieve costs, scheduling and
preprocessing are separate. In practice small Q can be preferable,
and a smaller total atlas span does not imply a lower first-factor time.

## 4. Mixed parity and native phase projection

If s=2, C=mnN is odd and the v0.3 exact high-depth dyadic phase
classes apply unchanged. The projected condition is x^2-C square
mod 30*2^e and lanes have periods divisible by 120. See v0.4 proof.

If s=1, m,n have opposite parity, C=4mnN is divisible by 8,
and x,y are odd. Every odd x satisfies x^2-C=1 mod8. For odd
units this is equivalent to squarehood modulo any power of 2:
the root-lifting proof in v0.3 applies. Thus the exact mixed-parity
phase support is all odd residues modulo 120 for which x^2-C is
square modulo 15; CRT supplies a square root modulo every projected
dyadic/odd modulus. We deliberately keep the odd-x restriction:
other even decompositions of C do not correspond to the targeted
weighted factors. This branch requires no claim about roots of
even N in the earlier odd-N compression theorem.
Every lane has period multiple 120, and every CRT refinement
preserves the original H30 address divmod(x mod120,30). The native
golden-pair vertices, H24 gates, antipodes and four H30 orbits
are retained as in the preserved v0.4 control. These are exact
software addresses, not a physical clock throughput measurement.

Each extra prime p>=7 supplies S_p={r mod p : r^2-C square mod p}.
All integer squares pass. Refine dense lanes by exact CRT and
apply remaining residue masks on quotient indices, as proved
in v0.4. Prime factors of m*n may weaken these tests; no unjustified
unit assumption is made. Hence the weighted square search visits
exactly those x in the clipped support compatible with the selected
modular masks (or reports UNKNOWN on budget exhaustion).

## 5. Exact inverse and factor certificates

For verified x^2-y^2=C, use (A,B)=(x-y,x+y) if s=2;
if s=1 require x,y odd and use ((x-y)/2,(x+y)/2).
Then A*B=mnN. Require positivity and test both orientations.
If A divisible by m and B by n, recover p=A/m, q=B/n,
then require known width, p<=q, p*q=N, and ratio in the assigned cell.
When gcd(mn,N)=1, gcd(A,N)=p, gcd(B,N)=q, by direct factorization;
the code checks this independently. Exact weight division works
even if a weight shares factors with N. A modular square alone
is never accepted. For true p,q the constructed cell has their
integer weighted x,y in range; exact square testing discovers
it and division returns p,q. Conversely certificates guarantee
a true factor. Thus full atlas enumeration gives every balanced
factor pair, deduplicating overlaps. First-factor mode returns
one verified pair. Unbalanced pairs are outside this test domain.

## 6. Progressive scheduling and limits

weighted_factor.py orders cells by an estimated index support
computed from actual native lane counts and initial prime-mask
densities. Auto mode compares a fixed list of Q values with an
estimate of per-cell setup cost. These are scheduling heuristics,
not correctness or average-case complexity assumptions.

progressive.py maintains a cursor for each clipped cell. Scan
a disjoint initial window sized by a base native index allowance,
then double the next window. A separate optional identity
weight stream scans the entire original bounded interval,
with an initial index allowance approximately equal to the
aggregate weighted streams. The identity stream is additional
work, not a free oracle. All work is accumulated. Both the atlas
and identity stream are complete individually when fully exhausted;
a first checked factor suffices. Each completed window advances
its cursor exactly to its inclusive upper endpoint +1. No interval
of an individual stream is rescanned. Any incomplete window returns
the corresponding UNKNOWN status. If identity is exhausted with
no factor, the whole bounded search is empty. If all weighted
cells exhaust, the same conclusion follows from coverage.
This is not a guarantee of being within a constant factor of
the faster solver's runtime, because setup and mask work vary.

Budgets separately track exact checks, covered raw coordinate
spans, quotient indexed positions, refinement nodes, candidate
buffers, cells and progressive windows. EXACT is complete in
the stated domain; FOUND is a checked factor pair; UNKNOWN_* is
incomplete and not a primality statement. Unknown results remain
in the benchmark files.

## 7. Exact verification

* 80 full denominator-bounded atlas comparisons against naive
  rational enumeration and independent Farey successor,
  all neighbor determinants and denominator sums checked.
* 24 alternating Fibonacci weight identities.
* 512 direct weighted coverage/product certificates from 500
  independent random odd-pair examples, including cell boundaries.
* 38,760 mixed-parity residue membership controls.
* 618 complete factor-set controls vs direct trial division,
  including prime/composite inputs, repeated factors and nonunits.
* 100 full weighted coordinate masks vs direct enumeration.
* 368 progressive support/first-factor controls with and without
  identity stream and exact disjoint interval checks.
* explicit span/index/cell/window resource-budget tests.
* inherited v0.4 tests remain reproducible unchanged.

All these verification suites PASS. The Python code and exact
proofs are included. Benchmark timings are single runs and may
overlap other research processes; compare counts and correctness
as well as elapsed time, not as controlled hardware speed.

## 8. Benchmark notes

The known 39-semiprime corpus from v0.4 is retained. New weighted
variants use the same known widths and the same prime families
(16 primes through 44-bit factors, 20 at 48 bits) and same exact
check budget as earlier. In the largest prior hard case
N=38817131738591566251460724341, a fixed Q=7 atlas contains 19
nonempty coordinate ranges, total raw span 1733812812249 instead
of an unweighted possible mean span 11254261227741. The proof
does not depend on the true factors, which are only stored for
benchmark validation. Preliminary fixed-Q timing: 0.3865 s,
122 checks, 15593760 quotient indices, one searched cell.
Q15 finds it in 0.9039 s after five cells; Q31 finds it in
10.7471 s after 142 cells. Larger Q is NOT monotonically faster.
The previous v0.4 recovery took 64.004 s and 301745 checks.
Other examples are less favorable: on one 44-bit-factor case
Q7 searches 15 cells and is slower than v0.4. On the first
48-bit-factor case Q7 is substantially slower. The progressive
schedule addresses the early-commitment problem, but may still
have overhead. No universal speedup claim.

## 9. Reproduction

Python 3.10+, standard library only. Run from directory:

    python -B verify_weighted.py
    python -B verify_progressive.py
    python -B benchmark_weighted.py
    python -B benchmark_weighted.py --all
    python -B benchmark_progressive.py
    python -B benchmark_fresh.py --generate
    python -B benchmark_fresh.py
    python -B weighted_factor.py 38817131738591566251460724341 48 --Q 7 --fold 3 --trace

Benchmarks can take minutes on the larger cases. The exact
mathematical results do not rely on timing.

## 10. Final measured checkpoint

Full matched first-factor benchmark: all 39 old semiprimes
solved by every variant, same masks and known widths; the 48-bit
cases use the previously enlarged span cap (2^43).
No tuning on hidden factors. Timings are individual sequential
rows, some overlapping other exploratory research processes;
they are not a statistically controlled comparison.

| Method | Solved | Total time s | Exact checks | Indexed positions |
|---|---:|---:|---:|---:|
| Unweighted v0.4 rerun | 39 | 86.2747 | 490999 | 71377712220 |
| Fixed Q7 | 39 | 74.0418 | 396051 | 24891029384 |
| Fixed Q15 | 39 | 129.2511 | 471058 | 23230529197 |
| Estimate-selected Q<=15 | 39 | 106.0823 | 470349 | 23216943556 |
| Progressive Q7 with identity stream | 39 | 20.6399 | 200671 | 14508600247 |

The progressive variant has lower aggregate measured wall time
(about 4.18x relative to the unweighted rerun), but wins only 9
of 39 individual trials; the result is dominated by a very hard
case. This is why the earlier solver remains a useful control
and the schedule is not claimed to be generally optimal.
Fixed Q15 and estimate-selected strategies are slower in aggregate.
The 28 original inputs also pass full factor-set enumeration
by Q7 (200 exact checks, about 0.348 s). Weighted coordinate
checks are distinct per cell, so the count need not equal
unweighted square checks. Extra clock labels are not physical
clock executions.

All 6,484 tested weighted folded leaves retain their exact
golden-pair vertex (5,381 mixed-parity, 1,103 odd-mean) and
all 120 clock ticks/antipodes passed. A signed trace with
actual quaternion coordinates is supplied.

### Fresh 52-bit-prime tests (104-bit products)

Two independently sampled pairs from seed 2026120752.
Both factors of each pair verified by exact trial division.
No supplied factor coordinates, deliberately close-factor or
smooth-product construction. Fixed progressive Q15, 24 prime
masks, up to 3 folds, initial native index allowance 2^12,
raw span cap 2^44, quotient index cap 2^36, square cap 500000.
Both initial Brent runs use 80 million modular evaluations
with no width supplied.

| N | p | q | Initial native result | Exact checks | Time s |
|---|---:|---:|---|---:|---:|
| 12465971043669442639598603874677 | 3008930678696311 | 4142990442395507 | FOUND | 18851 | 48.908 |
| 13645615981822957066290442171247 | 3143116078761731 | 4341429218611237 | UNKNOWN_INDEX_BUDGET | 28981 | 58.125 |

Both initial Brent controls return UNKNOWN_BUDGET (27.769 and
19.376 s respectively). These limits do not represent equivalent
work units, and no general superiority claim follows. The first
weighted success uses m:n=11:8, the mixed-parity coordinate.
For the second, a separate recovery chooses Q from the fixed
list (7,15,23,31,47,63) by least total estimated support using
only N,k and the four-fold mask estimate. This selects Q=63.
It removes the identity duplicate stream, uses up to four
folds, initial base index 2^10, same numeric span cap 2^44,
**smaller** index cap 2^35, and the same square-check cap.
This independent recovery returns FOUND after 5367 exact
square checks and 14140477709 indexed positions in 32.693 s.
All initial budget exhaustion records remain visible.
Across old and fresh cases, 41/41 semiprimes have verified
factors, including both 104-bit products. One required the
denser-atlas recovery. Full enumeration only for original 28
and small direct factor-set controls; the rest are first-factor
tests. No cryptographic-scale or asymptotic breakthrough claim.

Additional reproduction:

    python -B verify_weighted_carrier.py
    python -B recovery_fresh.py

## 11. Next target

Avoid the remaining wrong-cell exploration. Current atlas is
finite and exact, but its progressive windows still visit many
alternative rational cells. Investigate an interval-specific
native support certificate that rules out an entire ratio cell
from congruences on BOTH weighted cofactors, rather than just
a square mask on their sum. This is a future research target.
