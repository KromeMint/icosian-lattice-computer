# IAM Boolean v0.3 — Native signed transports, orbit quotient, affine core

This is a continuation of the v0.1 native H24 compiler and v0.2 exact
signed-fold execution. It is executable Python research code, not a
proof of P=NP, a new complexity class, or a hardware/quantum advantage.
All claims are stated in terms of the implemented mathematical objects.
The earlier carrier convention is the same as in carrier.py and README.md.

## 1. Exact H24 truth-relabeling transport

Write the four truth coordinates in order 00,01,10,11, and define

    Q_f = ((-1)^f00 + (-1)^f01 i + (-1)^f10 j + (-1)^f11 k)/2.

Two input bit flips and interchange of the input bits generate the
eight signed input relabelings of the square (the dihedral group D8 of
order eight, also called D4 under another convention). Let p be the
permutation of the four coordinates that maps new input coordinates
to old ones. The reindexed truth function has vertex P_p Q_f, where
P_p permutes the coordinates by p. This is again a half-integral
H24 vertex.

**Full-carrier transport theorem.** Let sigma be golden conjugation
a+b phi -> (a+b)-b phi. Define U_p = P_p sigma^(parity(p)).
Then U_p permutes the 120 vertices in the declared 600-cell orientation,
and is an invertible action of the input-relabeling group (using the
specified pullback composition order).

Proof: the 8 coordinate unit vertices and 16 half-integral sign
vertices are preserved by every coordinate permutation; conjugation
fixes their rational entries. The other 96 vertices use the even
permutations of (0, ±1/2, ±phi/2, ±(phi-1)/2). Golden conjugation swaps
the absolute golden entries phi and phi-1, with sign changes permitted
because sigma(phi)=-(phi-1) and sigma(phi-1)=-phi. An odd permutation
therefore changes the permutation parity once, and sigma changes it
again; an even permutation already preserves the even family. The
maps are bijective since the permutations and sigma are invertible.
They compose according to permutation composition because sigma
commutes with coordinate permutations and parity adds mod two.
On the rational truth vertices the sigma factor is the identity.
This is an exact **set permutation**, not a claim that every lift is
a Euclidean isometry or a Hamilton quaternion group automorphism.

Let T(q)=g q h be the v0.1 native clock tick; T^15(q)=-q on all four
30-orbits. Under a coordinate transport U_p, define T_p=U_p T U_p^-1.
Then T_p^k U_p(q)=U_p T^k(q) for all k by induction. In particular
T_p^30=I and T_p^15=-I on the transported carrier. Each of the four
clock families has its 30 states and antipodal relation preserved.
A truth mask f shifts the old j-th clock by 15 f_j. If the new clock j
is U_p(old clock p[j]), its phase shift is 15 f_p[j]. This is equivariance
of the truth mask *with the frame and clock labels transported together*.

**Important negative result:** the test finds only one of the eight
maps (the identity) preserving the specific original four-clock
partition, and only one commuting with the original T. Do not treat
the seven remaining transports as relabelings of the same fixed
physical tick arrangement. Do not identify arbitrary output-phase
toggles with SAT invariance: toggling output bits can change the
number of satisfying assignments.

The 16 Boolean truth masks under the eight input relabelings fall
into six classes (mask bit j is truth entry j):

    {0}
    {1,2,4,8}
    {3,5,10,12}
    {6,9}
    {7,11,13,14}
    {15}

The second and fifth are single true/single false entries respectively,
the third projections and negated projections, the fourth XOR/XNOR,
and the first/sixth the constants. These six classes are not a quotient
of arbitrary gate composition; the actual wiring and labels are needed.

Verification checks the native set, 960 transported ticks, 15,360
mask transports, and all 8*8*120 lift compositions.

## 2. Residual falsifier strings (native clause representation)

A CNF clause on distinct variables is false at precisely one word
on its support. Encode it by disjoint bit masks (P,N), where P marks
positive literals and N marks negative ones. Its falsifier on P∪N
has ones exactly on N. For clauses of width at most 3 the v0.1 H24
factor is actually constructed and evaluated on all local supports;
the unique zero is recovered and checked, rather than inferred only
from a proposed mask. Wider disjunctions use direct literal encoding.
Duplicates and tautologies are removed and an empty clause is zero.

Given a simultaneous partial assignment with ones O, zeros Z,
a clause is satisfied if P∩O or N∩Z is nonempty. Otherwise the residual
word is (P\(O∪Z), N\(O∪Z)). Empty residual is contradiction. This is
the exact ordered branch (S+D,S-D) restriction, specialized to local
indicator factors. All clauses use the same assignment in each branch.

If a variable disappears without being assigned, sum over its two
possibilities using a factor of two, not one. If components have
disjoint supports, multiply their exact counts. Unit literals can be
restricted simultaneously because every surviving assignment must
have those values. This is cached recursive conditioning / #DPLL
with a carrier-verified compiler, not a polynomial algorithm.

## 3. Signed orbit keys

For n variables, let a signed permutation send x_i to
y_pi(i) xor e_i. This gives a bijection on all Boolean assignments
and reindexes literal occurrences consistently across all clauses.
It takes the CNF indicator to its pullback, and hence preserves the
satisfying count. It need not preserve a particular original witness;
witness reconstruction follows the original residual words.

The group has size 2^n n! (the wreath product C2 wr S_n).
The implementation refines literal colors by their clause incidences
and opposite-literal pairing, then orients variable pairs and orders
their signatures. Ties are resolved by original index. It **stores
a complete transported formula**, including the actual signed incidence
and variable labels, not merely a multiset of colors or a hash.

**Soundness theorem.** If two resulting keys agree, their explicit
signed permutations take both input formulas to the same residual
formula. Compose the first permutation with the inverse of the
second; this is a count-preserving signed isomorphism. Thus every
memo hit is sound. Even if refinement cannot distinguish all structural
symmetries, it can only miss a valid reuse, never create a false one.
The normalizer is not generally a complete canonical isomorphism
algorithm. The optional --orbit-exact-small k performs exhaustive
signed permutation minimization for k<=5. That cost is counted;
it is disabled by default. Default normalization applies only to
components of width <=24, for two refinement rounds.

### A genuine structural bound and a genuine obstruction

For connected residual supports of width at most w, after compact
relabeling there are at most

    L(w) = sum_(k=1..3) 2^k binomial(w,k)

different nonempty 3-CNF clauses (no repeated literals or tautology).
Consequently at most 2^L(w) distinct residual clause sets on at most
w labels, by padding the labels to w. This is a finite bound independent
of the total number of repeated components. It applies to compactly
normalized bounded-width component keys; it does not count large raw
root keys or claim arbitrary formulas have bounded components.

**Obstruction theorem.** Signed permutation quotient alone does
not give a polynomial bound on all residual Boolean functions.

For n>=6 take all monotone 3-CNFs with exactly n *distinct* clauses,
chosen from T=binomial(n,3) triples. Any two different clause sets
give different functions: choose a triple present only in the first
set; set just its three variables to zero and every other variable
to one. That assignment falsifies exactly that triple among all
possible monotone triples, distinguishing the two functions.
There are binomial(T,n) such functions. Each signed-permutation
orbit contains at most 2^n n! functions (even if the orbit also
contains nonmonotone functions). Hence there are at least

    binomial(T,n)/(2^n n!)

orbits intersecting this family. Since binomial(T,n)>=(T/n)^n,
n!<=n^n, and T>=n^3/12 for n>=6, this is at least (n/24)^n.
The family uses only n width-three clauses. The lower bound grows
superpolynomially in n and in its O(n log n)-bit input encoding
length, so it refutes a universal polynomial bound on the number of
*possible orbit classes*. This is not a lower bound on residuals
reachable in one execution, nor on complexity of computing a scalar
count; other representations or proofs could yield stronger reductions.
It does not imply P != NP.

## 4. Signed relation holonomy

For a binary support {i,j}, the two forbidden antipodal words
w and w xor (1<<i | 1<<j) have the same parity. Their complement
is exactly the relation x_i xor x_j = b, where b=1 xor parity(w).
Additional forbidden words remain as residual constraints.

The clock phase homomorphism embeds the sign group into the H30 tick:

    b -> T^(15 b)
    T^(15 a) T^(15 b) = T^(15(a xor b)).

For a relation path, its accumulated sign is the XOR of all edge
offsets. It can be represented as net clock displacement 0 or 15
modulo 30. A closed path is consistent precisely when its XOR is
zero; a residual 15 means contradictory sign assignments.

**Relation network theorem.** If some cycle has odd edge parity,
it implies x=x xor 1 and no assignment exists. Conversely if all
cycle parities are zero, choose a root per connected component.
For a vertex v set eta_v to the XOR along any path from its root.
Path independence follows because the difference of paths is
a union of closed walks with zero parity. Assign x_v=x_root xor eta_v.
Every edge relation holds. Each component has exactly one free
root bit and its two possible values give distinct assignments.
Thus c components (including isolated unconstrained variables)
give 2^c assignments if balanced, zero otherwise.

The engine implements this quotient with parity potentials and
union-find; it substitutes representatives in *all* remaining
clauses. An identified variable contributes no factor of two;
only representatives that subsequently disappear contribute free
bits. Lifting representatives reconstructs all original variables.
The 508 signed cycle cases exhaust all edge sign patterns for
lengths 2..8. For mixed equality+OR chains this reduces n variables
to one representative, then the OR forces that last bit.

## 5. Ternary affine groups and string rank

Group all residual clauses by the exact same variable support.
On k<=3 variables, the forbidden word set gives allowed set A.
If A is empty, this group is inconsistent. Otherwise choose o∈A
and translate D={a xor o : a∈A}. Let W be the GF(2)-span of D.
If |A|=2^dim(W), then D=W because D⊆W and sizes agree, so A=o+W
is an affine subspace. Every vector h orthogonal to W gives the
equation h·x=h·o (dot product mod 2). Conversely the common
solution set of all these equations is exactly o+W by dimension
and containment. This gives an exact row system for an affine
truth relation, not an approximate fit. The entire set of 256
possible ternary truth sets is verified against independent XOR
closure (the universal relation has no represented constraint).

If every grouped relation in a connected component is affine,
all its equations combine into a GF(2) system Mx=b. Row XOR
operations preserve its solution set. A contradictory zero row
has no solutions; otherwise rank r selects r pivot variables
determined uniquely by the n-r nonpivot variables. Exactly 2^(n-r)
assignments exist. The engine reconstructs pivots in increasing
order using highest-bit pivots.

For the string recurrence x_(i+2)=x_i xor x_(i+1) xor b_i, each
equation introduces a new pivot after the first two seeds.
There are n-2 independent equations. Hence its entire count is
4 regardless of length. This is a GF(2) finite recurrence and
a precise addition/XOR string specialization, not a claim that
arbitrary Boolean formulas have finite difference termination.
It is implemented and tested with rank 1022 on a 1024-variable
CNF string (4088 clauses).

## 6. Mixed nonlinear projection onto an affine core

Even when an allowed set A is not affine, the affine hull o+W
contains A. Its orthogonal equations are sound implications.
Extract all such local implied rows from same-support width<=3
relations and combine them. The original satisfying set is
contained in the resulting affine core C. If C is inconsistent,
the original is inconsistent. Otherwise rank r leaves d=n-r free
coordinates. The map from choices of the free coordinates to
points of C is a bijection by the pivot recurrence.

**Mixed-core theorem.** Let Phi(z) be this affine parametrization.
Then the original count is

    sum_(z in {0,1}^d) product_j F_j(Phi(z)).

Proof: Every original satisfying point lies in C, and every point
in C corresponds to exactly one z. Evaluating *all* original
clauses at Phi(z) filters any points added by the affine relaxation,
therefore exactly the original satisfying points remain. Variables
absent from the original support multiply the count by their
independent factor of two.

The optional core projection implements the bijection as bit words:
one bit per free-coordinate pattern, one word for each original
variable. Pivot rows are computed by word XOR; each original clause
is word OR of its literal masks, and the conjunction is word AND.
The popcount is exact. A set bit maps back to a checked witness.
It never enumerates assignments over eliminated pivot variables.
This is explicit enumeration of the **2^d remaining patterns**,
not a hidden claim of constant memory. Allocation uses up to
n*2^d logical bits for variable words, plus temporaries; arithmetic
on wide integers costs correspondingly. The cap on d is 16 in
this implementation; if exceeded it falls back to the ordinary
orbit engine. The projection is optional so random benchmark
ablations are unaffected.

Independent reference for mixed-core constructed cases uses direct
seed recurrence (no affine elimination), checking all nonlinear
constraints after each seed assignment:

| n | affine rank | free coordinates | patterns | exact count |
|---:|---:|---:|---:|---:|
| 64 | 62 | 2 | 4 | 2 |
| 256 | 254 | 2 | 4 | 3 |
| 1024 | 1022 | 2 | 4 | 4 |
| 1024 | 1016 | 8 | 256 | 192 |
| 1024 | 1012 | 12 | 4096 | 3072 |

## 7. Reproduce and interpret

Python 3.10+ standard library.

    python3 -B iam.py verify
    python3 -B iam.py solve examples/random80_sat.cnf --kernel orbit --orbit-mode signed
    python3 -B iam.py solve examples/random80_sat.cnf --kernel orbit --orbit-mode raw
    python3 -B iam.py solve examples/mixed_core1024.cnf --kernel orbit --orbit-core-width 16
    make bench-orbit
    make bench-core

Modes raw (native words + batch units + component factoring, no orbit
or affine reductions), linear (+ affine and signed relation quotient),
signed (+ orbit memo keys). The default command kernel remains the v0.2
compressed DAG; select orbit explicitly. The old kernels remain executable.
The benchmark compares all three modes on identical inputs at fixed
30-million counted work units and 500,000 residual memo entries.
The native compilation, sorting, big-integer bit complexity, graph
scans, Python overhead, and actual resident bytes are not fully
captured by work accounting; it is not a wall-time or memory cap.
Core operations are charged by approximate 64-bit word limbs.
Memo slot counts explicitly include two signed masks per clause in
both the normalized key and saved original key (for audit of cross-state hits).
The outer benchmark oracle has a 30-second limit on new extended
random inputs; a missing reference is retained as unverified,
never silently treated as agreement. SAT witnesses are checked.
The three variant counts are not three independent external references.
Budget hits return UNKNOWN_BUDGET with no count or witness.

The new stage uses standard signed group actions, GF(2) row reduction,
decision-diagram and cached-conditioning concepts, with the IAM native
compiler and clock phase transport proved explicitly. They do not
prove general polynomial-time SAT. The supplied RTL remains the older
local ternary gate candidate; no HDL, hardware, or quantum backend was
run or updated here.

## 8. Measured matched ablation

The complete three-mode sweep used 83 inputs per mode: 66 random
3-CNFs, six inherited NAE chains, eight constructed affine/equality
chains and three signed replica tests. All 66 random inputs completed
in every new mode. The 30s original reference timed out on the three
128-variable cases; the raw logs preserve this. The supplemental
literal counter (reference_literal.py) independently checks those
answers without importing the native compiler or quotient machinery.
Its state cap is 400,000; see results/reference128.* for actual outcomes.

| Random size | exact counts across the three fixed trials |
|---:|---|
| 96 | 1501010, 672, 240 |
| 112 | 868, 10800009, 0 |
| 128 | 0, 29302733, 0 |

Each row's raw, linear and signed modes agreed. The 128 SAT witness
was validated; the second independent oracle record is the separate
evidence for its exact count and the UNSAT counts.

| Structured case | raw expanded residuals | linear | signed |
|---|---:|---:|---:|
| 64-var signed replicas | 157 | 157 | 35 |
| 256-var signed replicas | 639 | 639 | 53 |
| 1024-var signed replicas | 2553 | 2553 | 64 |
| 1024-var affine parity chain | depth limit | 1 | 1 |
| 1024-var mixed equality chain | depth limit | 2 | 2 |

At 1024 signed replica variables, 545 cross-state orbit cache hits
were recorded. The exact count had 385 bits and matched the product
of independently counted eight-variable components. The raw key
slot count was 99,661; signed key slots were 13,164, including retained
original keys. This is a roughly 40-fold reduction of expanded states,
not 40-fold speedup: Python times were about 519 ms raw vs 408 ms
signed on this constructed input. For the random set, total states
129,124 (raw), 129,310 (linear), 123,824 (signed); total estimated
work 99,343,369 (raw), 108,022,726 (linear), 113,910,706 (signed).
Signed quotient reduced states by ~4% but increased charged work
by ~15% relative to raw. The benchmark does not establish a general
win from normalization. The relation and affine modes solved the two
1024 chains on which raw reached Python recursion depth.

All full test transcripts, original inputs, counts, witnesses, limits,
work/memory proxies and all benchmark outcomes are in results/.
The 3,300 orbit ablation comparisons, 450 projection comparisons,
508 cycle checks, 256 local truth relations, 48 signed-orbit examples,
and all earlier native/solver verification suites are reproduced by
`python3 -B iam.py verify`. No repository was changed.

**Supplemental oracle outcome:** all three 128-variable reference
counts completed and agreed (0, 29,302,733, 0), with 30,608, 66,093
and 39,586 expanded literal-reference states, respectively. This
brings the independently checked random suite to 66/66 distinct
inputs. These records supplement (do not erase) the initial timeouts
in the ablation CSV/JSON. Run `python3 -B reference_literal.py` to
reproduce the supplemental checks.
