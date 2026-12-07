# IAM factorization v0.3 — exact signed phase compression and segmented masks

Standalone Python 3.10+ research checkpoint, based on v0.2 (signed paired
wheel and mean projection) and the unchanged exact golden-pair carrier
from IAM Boolean v0.5:
https://github.com/KromeMint/icosian-lattice-computer/tree/main/research/iam_boolean/v0.5

The contribution of this build is a proved finite congruence-class
representation for the existing projected mean filter and a segmented
intersection of independent quadratic-residue masks. This is an
implementation and proof checkpoint, not a priority or novelty claim.
Difference-of-squares factoring is classical; for context see
R. Sherman Lehman, "Factoring Large Integers", Mathematics of
Computation 28 (1974), 637–646, and the later methodological literature.
The independent prime masks are ordinary modular arithmetic, not
additional physical H30 or H24 clocks. All performance measurements
are software only. No P=NP, polynomial-time factorization, quantum
speedup, or hardware throughput conclusion follows.

## 1. Domain and signed invariant

N is a positive odd integer; sought factors p<=q are positive k-bit
integers with known common width k>=2, L=2^(k-1), H=2^k-1.
Let p_min=max(L,ceil(N/H)), p_max=min(H,floor(sqrt(N))).
If p_min>p_max the factor set is empty. The partner hull is
[max(L,ceil(N/p_max)),min(H,floor(N/p_min))].
The method also handles odd N divisible by 3 or 5, unlike the original
unit-only paired lift. Even N is outside this routine; trial factor 2
first in a general factorizer. Primality of the input or returned
factors is not required by the search.

Let a=(p+q)/2, b=(q-p)/2. Then N=a^2-b^2, so D(a)=a^2-N=b^2.
The map from unordered factors to (a,b), b>=0, is injective with
inverse (a-b,a+b). As p increases from p_min to sqrt(N),
(p+N/p)/2 decreases: for 0<x<=y<=sqrt(N),
(x+N/x)-(y+N/y)=(y-x)(N/(xy)-1)>=0. Thus

    ceil(sqrt(N)) <= a <= floor((p_min^2+N)/(2*p_min)).

Keep the full signed integer D, not only a phase tag. For any step h,

    D(a+h)=D(a)+h(2a+h).

For a fixed progression h, define E(a)=h(2a+h); then
E(a+h)=E(a)+2h^2. This also gives the addition-only fixed-step
differential recurrence. The implementation uses the variable-gap
identity after merging surviving candidates in ascending a.

## 2. The exact dyadic square criterion

**Lemma.** For e>=1, an integer x is a square modulo 2^e iff
x=0 mod 2^e, or, writing its nonzero residue d=2^v u with u odd and
0<=v<e,

    v even, and u=1 mod 2^min(3,e-v).

Proof. If x=y^2 mod 2^e and x is nonzero, the valuation v<e
equals 2 v2(y); division by 2^v gives an odd square modulo 2^(e-v).
Every odd square is 1 mod8, hence the stated unit condition.
Conversely, x=0 is a square. If v=2t, it suffices that u
has an odd square root modulo 2^(e-v). For e-v<=3 the condition
makes 1 a root. For an exponent j>=3, if r is odd with
r^2=u mod2^j, try r'=r+s*2^(j-1), s in {0,1}.
Then r'^2-r^2=s*r*2^j+s^2*2^(2j-2), with the final term
divisible by 2^(j+1). The choice of s determines the next bit
because r is odd. Induction gives the required odd root.
Multiplying it by 2^t gives a square root of x modulo 2^e. QED.

Thus a full positive square necessarily has even v2 and odd unit
1 mod8, but this is not sufficient for an integer square. For example
17 and 1 both satisfy the unit condition, yet only 1 is a square.
D=0 is handled separately.

## 3. Exact finite compressed phase theorem

**Theorem.** For any positive odd N and e>=3, let M=15*2^e.
For either ordinary mean phase P={a mod M : a^2-N square mod M}
or doubled/projected phase P={a mod M : a^2-N square mod 2M},
there is a disjoint partition of P into congruence lanes

    a = r_i mod (15*2^j_i),   3<=j_i<=e,

with O(e) lanes, each retaining its full residue and period.
The projected form is exactly the v0.2 projection from odd
product pairs modulo 2M. Its number of represented phases is

    |P| = sum_i M/(15*2^j_i).

Proof of projection. For odd r,s with rs=N mod2M, set a=(r+s)/2,
b=(s-r)/2 mod M. Squaring is well-defined mod2M for residues mod M
because M even, and a^2-b^2=rs mod2M. Conversely any such a,b
yield r=a-b, s=a+b mod2M. Since N odd their product is odd and
both r,s are odd. Thus the means are exactly P. If gcd(N,2M)=1
these pairs are units, as in v0.2. If not, this projection still
works without assuming the existence of a modular inverse.

Proof of construction. Let E=e for P ordinary or e+1 for projected.
A node (r,j) denotes all a=r mod2^j. Children (r,j+1) and
(r+2^j,j+1) partition that node. For j>=1,

    (r+2^j z)^2-r^2=2^(j+1) r z+2^(2j) z^2

is divisible by 2^(j+1). Thus d=(r^2-N) mod2^min(E,j+1) is known
throughout the node. The root j=0 has no known bits. If d is nonzero
its valuation is fixed. Reject an odd valuation, or any known unit
bits incompatible with the lemma. Accept a nonzero even valuation
once the low min(3,E-v) unit bits are known and valid. If d is zero
and known precision equals E, accept. Otherwise refine. At j=e
all E bits are known, so no unresolved node remains. For an
accepted node with j<3 refine to depth 3 before output; any rejected
node is already excluded. The accepted dyadic classes are disjoint
and contain exactly the residues satisfying the dyadic square
condition, by induction through the partition.

For the odd part, let S={s mod15: s^2-N is a square mod15}.
Coprimality of 15 and 2^E means that square roots can be combined
by CRT. Each accepted (r,j) and s in S gives exactly one lane by

    h=2^j,
    r_i=r+h*((s-r)*h^(-1) mod15),
    h_i=15*h.

A is in P iff it is in one such lane: the CRT reproduces the
square condition modulo each coprime component and reconstructs
a root modulo their product. Lanes are disjoint because both
constituent tests partition residues. Each lane contains exactly
M/h_i phases per period M. QED for exactness and the count.

Proof of linear lane count. At any depth j>=3 before the final
decision, an unresolved prefix necessarily satisfies
a^2=N mod2^(j-1): either the known residue is zero, or its
valuation v is even and there are fewer than the three required
unit bits, giving v>=j-1. If N is odd, any root is odd.
For a fixed root y modulo 2^m, m>=3, any other root x has
(x-y)(x+y)=0 mod2^m. For two odd numbers x,y, one of x-y,x+y
is 2 mod4 and the other divisible by 4. Thus one factor has
valuation 1 and the other is zero mod2^(m-1). Hence
x=+y or -y mod2^(m-1), at most four roots mod2^m; if no root
exists the bound is trivial. For m=2 the bound also holds.
Each root modulo 2^(j-1) extends to only two prefixes at depth j.
Hence at most eight unresolved nodes per depth j>=3, and at most
sixteen visited children on the next layer. The forced first three
levels have constant size. There are O(e) visited nodes and
accepted classes. At most fifteen CRT residues for each node yield
O(e) lanes. Each stored integer has O(e) bits, so a direct
uncompressed binary representation uses O(e^2) total bits, rather
than O(M) phase entries; this is a bound on the representation and
node count, not a claim of linear bit-time arithmetic. QED.

### Native carrier connection

Every lane period is divisible by 120; therefore the native address
(clock,phase)=divmod(r_i mod120,30) is constant on a lane.
The exact golden-pair quaternion carrier remains unchanged.
The verification checks all 120 vertices in four 30-tick orbits,
geometric antipodes, H24 gate masks and the previous signed lift.
The signed integer D and the modulo address are different objects;
the native geometric half-turn is not arithmetic negation modulo30.
The conversion to a clock address is a software labeling; no
physical routing or quantum execution is claimed.

## 4. Segmented independent residue masks

A positive integer square is a square modulo every positive
integer. For each extra odd prime l>=7, form

    S_l = {r mod l : r^2-N square mod l}.

For l not dividing N, there are exactly (l+chi_l(N))/2 such
residues, with chi_l(N)=1 if N is a nonzero square modulo l and -1
otherwise. Proof: under the invertible change x=a-b,y=a+b in
the field F_l, a^2-b^2=N corresponds to xy=N. There are l-1
ordered solutions. Those with b=0 number 1+chi_l(N); each other
a has exactly two possible b. If C=|S_l|, then
l-1=2C-(1+chi_l(N)); rearrange. This density formula is not needed
for correctness. For l dividing N the actual mask is calculated
directly (all residues are compatible). No extra-prime factoring
shortcut is used in the benchmark.

The complete combined wheel period is M*product(l).
The class count of its expanded permitted residues is
|P|*product(|S_l|) by CRT. We never allocate that period or
enumerate the Cartesian product.

For a bounded segment [A,A+B), set bit i of a lane mask exactly
when A+i lies in the lane. Writing c=(r_i-A) mod h_i, this mask
has ones at c+j*h_i for 0<=c+j*h_i<B, and its integer representation
is the finite geometric sum

    2^c * (2^(n*h_i)-1)/(2^h_i-1),
    n=ceil((B-c)/h_i), if c<B; else zero.

The division is integral by the geometric sum identity. OR the
lane masks, obtaining exactly their union. For each prime l,
encode S_l as an l-bit word, repeat the word sufficiently many
times, then shift right by A mod l. The repetition is multiplication
by a finite geometric sum of powers of 2^l. The shift aligns bit i
with residue (A+i) mod l. Intersect it with the base mask via
bitwise AND. Clipping the final segment to B bits removes any
out-of-interval bit. By induction through masks, the surviving
bits are exactly the intersection of all modular square
conditions. No true integer square can be removed.

For successive full segments with fixed length B divisible
by a lane period, the lane's relative mask is identical in
each segment; compute it only once. Likewise the repeated
prime words are computed once and shifted per block. This
is the optimized path used in search(). Large periods beyond
a segment contribute at most one bit per lane. Set-bit scanning
is ordered, and the full signed D invariant is maintained by the
variable-gap recurrence of section 1.

## 5. Correctness and termination of the factor search

For any k-bit unordered factor pair, its a lies in the interval
of section 1 and D(a)=b^2. It passes every modular mask by
necessity; hence the exhaustive scan without budget truncation
visits its a. Conversely if an encountered D is a nonnegative
integer square, let b=isqrt(D) and require b*b=D. Then
(a-b)*(a+b)=N identically. The code checks the factor bounds
and exact product. Distinct means produce distinct unordered
pairs. The finite interval is partitioned into bounded disjoint
segments, thus a full search terminates and is complete.
EXACT denotes exhaustion (or an impossible factor interval);
FOUND is an exact checked factor for first-factor mode, not
exhaustion. UNKNOWN_CHECK_BUDGET and UNKNOWN_SPAN_BUDGET are
incomplete, with no implication of primality.

Complexity warning: interval length can grow exponentially in
input bit length; for fixed extra-prime filters the surviving
density is not zero. The representation theorem does not bound
the number of intervals to scan or imply any asymptotic advantage
over modern factorization methods. The compression of modular
states and exact square-check reduction are proved; fast
factorization of general semiprimes is not.

## 6. Tests and observations

All previous 28 semiprimes are carried over without choosing new
examples to favor the method. Six further independent seeded
random semiprimes (three each with 36- and 40-bit factors) were
generated by exact trial-division primality checks. All algorithms
receive the same known equal factor width. For previous corpus
the comparison uses projected modulus 1920, e=7, same first-factor
or exhaustive semantics, same 500,000 square-check budget. The
new code additionally has an explicit 2^30 numeric-span budget.

On the 28 previous cases, matched e=7 compressed filtering
exactly reproduces the original test count, factor set, status
and ordering in both first and full search. It is slower in this
Python implementation when used by itself. Increasing e to 64
slightly reduces checks but does not appreciably improve time
without additional filters. The 16-prime configuration uses
7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67.

| Full enumeration | Completed | Checks, common 24 | Checks all 28 |
|---|---:|---:|---:|
| Old projected 1920 | 24 | 531219 | 2531219 |
| Matched compressed e7 | 24 | 531219 | 2531219 |
| Compressed e64 | 24 | 509260 | 2509260 |
| e64 + 9 masks | 28 | 1256 | 12127 |
| e64 + 16 masks | 28 | 29 | 113 |

On the 24 common full completions, the square-test count reduction
is 99.9945%. The 16-prime mode has about 0.203 s total measured
time on all 28 vs 0.699 s for old projected 1920 (which does not
finish four cases). In common 24 cases the sums are 0.032 and
0.147 s, respectively. These are single-run software timings
with cache reuse and different operations, not statistically
controlled speed measurements. First-factor: 27/28 old versus
28/28 new, with 31 versus 463385 checks on the common 27.
The new method finds all 28 after 47 exact square checks total.

For N=9310009137096905801, e=64, M=276701161105643274240,
the 2,305,843,009,213,693,962 represented mean residues collapse
into 192 lanes constructed from 493 dyadic nodes. At e=256,
the same input N requires 768 lanes, not an expanded astronomical
wheel. For N=14042989124939798627, e=64, the
9,223,372,036,854,775,808 represented residues collapse into four
fixed lanes and seven dyadic nodes. The phase count is computed
analytically; we do not claim to have enumerated quintillions of
states. In first-factor mode these two N are found after one
and four exact square checks, respectively.

New 36-bit-factor cases: under the original 2^30 span cap,
two of three return FOUND; all three 40-bit cases exceed the
span cap. This is a key bottleneck. An independent Pollard-rho
control recovers all 23 tested first-factor cases (17 prior cases
with k>=20 and six new ones). In its separate run, the new
segmented method is faster on six of the 19 common completed
first-factor cases, and rho is faster overall. The two 36-bit
successes also take longer than rho. The observed benefit is
a drastic reduction in exact square checks and the compact
phase representation, not superiority over Pollard rho.

All four unresolved new cases were recovered with a separate,
uniformly increased 2^35 numeric-span cap, preserving the same
500,000-square-check cap. Thus all 34 semiprimes now have verified
factor pairs, but 4/34 needed the larger span budget. The new
recovery data are kept separate from the original runs:

| Factor bit width | N | Verified p * q | Square checks | Span scanned |
|---:|---:|---:|---:|---:|
| 36 | 2162402700194110435627 | 36728208667 * 58875800881 | 1035 | 1300561920 |
| 40 | 727594782512644031649067 | 662213486579 * 1098731447273 | 23948 | 27480883200 |
| 40 | 905949565034934310493177 | 840104596627 * 1078377107651 | 784 | 7427358720 |
| 40 | 493081986701617246626241 | 617749617619 * 798190678939 | 1190 | 5772410880 |

These are first-factor recoveries, not complete enumeration of
all pairs on the larger inputs, and no throughput claim is made.
For the largest scan case, the sieve processed over 27 billion
raw mean positions with 23,948 exact square tests in 18.64 s.
Pollard rho found that case much faster in the independent
comparison. This makes the remaining span bottleneck explicit.

## 7. Reproduction

    python -B verify_wheel.py
    python -B verify_compression.py
    python -B benchmark_compression.py
    python -B compare_rho.py
    python -B recovery_large.py
    python -B compressed_phase.py 9310009137096905801 32 --first --primes 7 11 13 17 19 23 29 31 37 41 43 47 53 59 61 67 --trace

Verification includes 8190 exact dyadic square criterion cases,
1920 exact expanded wheel-set comparisons, 26400 membership
checks at e up through 256, 350 independent segmented-mask
comparisons, 788 complete integer factor-set controls, 558 prime-density cases, 400 aligned/unaligned optimized-block search controls, separate
budget behavior, and the previous native carrier/lift checks.
Benchmark JSON/CSV and text contain all tests and failures,
limits, factors, modulus sizes, node counts, times and spans.
The old source files are kept as reproducible controls.

## 8. Next target

The bottleneck has moved to numeric interval traversal. For
example the large 40-bit-factor trials end under the initial cap
with only hundreds of square tests, but have already sieved over a
billion raw mean positions. The next proof target is exact CRT
interval intersection, or other rigorously bounded support
propagation, to jump over entire empty spans rather than scan
all packed bits. Any proposed improvement must compare against
the same blind random semiprime corpus and an independent fast
factorizer, report time and span separately from square-check
count, and preserve exact factor certificates.
