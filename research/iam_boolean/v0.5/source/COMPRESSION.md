# v0.2 — exact compressed signed-fold execution

## What changed

v0.1 stored support-labelled Walsh coefficients and contracted the two
signed channels. This was exact, but a dense frontier produced many
coefficients even when the represented function had substantial structure.

v0.2 retains the H24 native clause compiler and both v0.1 spectral kernels.
It adds two complementary execution representations:

1. **Compressed fold DAG**: a canonical, integer-content-weighted
   ordered decision diagram. It shares identical branch continuations,
   removes zero differences, and supports complete bucket contraction.
   Pairwise and fused joins are separately selectable; optional
   reclamation retains all active and witness roots.
2. **Scalar residual contraction**: conditioned native clause
   subgraphs are retained as a set of indicators. Identical residual
   states are memoized, independent supports factor, and only scalar
   partial counts are accumulated; no intermediate global product
   graph is needed.

These are standard decision-diagram and cached recursive-conditioning
ideas adapted to the IAM signed-fold compiler. They do not establish a new
complexity class or a polynomial-time general SAT algorithm. In particular,
scalar residual contraction is algorithmically related to cached #DPLL;
it is not a quantum computation. The H30/icosian gate algebra remains
the tested local carrier, not a proof of global bounded complexity.

## 1. Lossless basis change

For a factor F on remaining variables u and variable x:

    F(0,u)=A(u), F(1,u)=B(u)
    S=(A+B)/2, D=(A-B)/2
    A=S+D, B=S-D

(The phase character is s_x=(-1)^x.) For arbitrary integer-valued
partial factors the branch values are integers, while the half-sum
and half-difference may be rational. The implementation stores the
ordered pair (A,B) rather than expanding S and D. The inverse above
proves no sign or overlap has been discarded. The first forward
difference is B-A=-2D. Equal branches imply exactly D=0, not an
approximation. Two unequal branches must remain distinct.

For F=(S,D) and G=(T,E), branchwise multiplication yields

    F(0)G(0)=(S+D)(T+E)
    F(1)G(1)=(S-D)(T-E)
    F(0)G(0)+F(1)G(1)=2(ST+DE).

Thus integer summation, rather than uniform averaging, preserves the
same signed contraction invariant and directly produces counts.
No independent marginal is multiplied after eliminating x.

## 2. Canonical content and suffix theorem

Fix a variable order. An edge E=(w,j) represents w times normalized
node j; weights are nonnegative integers. Terminal j=0 denotes 1,
and (0,0) denotes 0. A nonterminal node j=(r,L,H) has ordered children
for x_r=0 and x_r=1. Each nonzero child is itself in canonical form.

**Theorem.** For a nonnegative integer-valued function, this reduced
representation is canonical for a fixed order, with the root edge's
weight equal to the gcd of all nonzero values (zero uses (0,0)).

**Proof.** The constant case uses the unique terminal with its constant
weight. Induct on the number of remaining ordered variables. At the first
variable, canonically represent both cofactors by the induction hypothesis.
If the cofactors agree, their canonical edges agree and the node is
eliminated. Otherwise let g=gcd(w_L,w_H), using gcd(0,w)=w. Each nonzero
normalized child has primitive integer content by induction, so g is
the gcd of the values over both branches. Divide both child weights by
g and intern the ordered tuple (variable, normalized low, normalized high).
These are uniquely determined by the function, so an identical tuple
represents exactly the same primitive function. Its parent edge weight g
recovers the original function. The process terminates since child ranks
strictly increase. This proves both uniqueness and pointwise equality. QED.

The code's memo keys use normalized node IDs and edge content; no
unlabelled merge of differing variable dependencies occurs. The gcd
reduction is useful for partial count functions, not just unit indicators.

**Exact compression example.** For a k-literal positive disjunction,
with sign variables s_i,

    OR_k = 1 - 2^-k product_i(1+s_i).

Every nonempty parity coefficient is -2^-k and the constant is
1-2^-k, so there are exactly 2^k nonzero Walsh coefficients for k>=1.
In ordered branch form, the high child of each OR node is constant 1,
and the low child is the OR of the remaining variables. This uses k
nonterminal nodes. The build tests k=5,20,64,256, verifies the count
2^k-1, and measures k initial reachable nodes. This is an instance
family, not a bound on arbitrary conjunctions.

## 3. Bucket contraction theorem

Let F_i be nonnegative integer partial factors with common variables.
For eliminating x, all factors containing x enter one bucket B.
For every assignment u of remaining variables, define

    G(u) = product_{i in B} F_i(0,u)
         + product_{i in B} F_i(1,u).

Then sum over x of the full product of all factors equals G times the
product of factors independent of x. This follows by distributivity
and factors independent of x taking the same value in both branches.
Repeated elimination therefore yields the integer satisfying count.

The pairwise kernel multiplies low cofactors together and high cofactors
together before adding. The fused kernel recursively evaluates the
two products as a sum of terms with canonical multiset node IDs and
common integer content. At the first variable in that residual expression
it restricts every operand on the same branch and recurses; a zero
operand removes its whole product. Identical residual products have
their integer weights added. At terminals the expression is a scalar.
Induction on remaining variables proves pointwise equality to G.
The fused kernel avoids many materialized intermediates but can require
larger operand-list memo keys and more Python processing per operation.

Witness reconstruction follows the bucket history backward, choosing
a branch with positive incident product. A positive marginal implies
such a branch exists, and the original CNF is checked at the end.

Garbage collection only at completed bucket boundaries marks nodes
reachable from every active factor and every saved witness factor.
It rebuilds the unique table, remaps *all* retained root/child IDs, and
clears caches referencing old IDs. A marked root's child values are
unchanged by this bijection on reachable indices. Thus all represented
functions and the final answer remain unchanged. Memo entries can also
be flushed at capacity when eviction is explicitly selected; they are
not mathematical state. Capacity still bounds the cache entries, but
recomputation can increase total work.

## 4. Scalar residual contraction theorem

For the original Boolean clause factors, restrictions remain Boolean
indicators. Hence identical residual indicators can be deduplicated by
f*f=f. This is not applied to general weighted partial-count factors.

Write R for a canonical set of residual indicators, U(R) for the union
of their supports, and C(R) for the satisfying count over U(R).
Let R_b be all indicators restricted to x=b in a single consistent
branch. A zero indicator makes its whole branch zero; constant-one
indicators are removed. Otherwise define V_b=U(R_b). The exact recurrence is

    C(R) = sum_{b=0,1} 2^(|U(R)\{x}| - |V_b|) C(R_b).

Proof: partition assignments by x. Restriction commutes with pointwise
multiplication because all factors are restricted to the same branch.
Each assignment to V_b has exactly 2^free extensions over omitted
variables. Removed constant-one and repeated indicators do not change
the product. The two branches are disjoint and exhaustive. C(empty)=1
counts the empty assignment; an encountered zero indicator has count 0.
Each recursive branch removes at least x, so the recurrence terminates.

For independently supported components R_1,...,R_k,

    C(R) = product_j C(R_j).

Their variable sets are disjoint and their satisfying assignments form
a Cartesian product, proving exact multiplication. Free variables of
the original DIMACS instance outside U(R) contribute the additional
factor 2^(n-|U(R)|). A cached residual indicator set determines its support
and count; no assignment prefix is needed in its key. A dynamic heuristic
prioritizes unary indicators, then variables occurring in shorter
constraints. Both branches remain exact; a forced unary opposite branch
is zero. A witness follows positive residual counts in each component
and the final assignment is directly checked.

This is the stream kernel. It can avoid constructing large weighted
bucket functions at the cost of exploring residual states. Its
memo tables and work can still grow exponentially. Caching is not an
argument that all residual states will repeat. Neither the common
content theorem nor the four clocks bounds arbitrary global states.

## 5. Reproduce

Python 3.10+; no third-party dependencies.

    python3 -B iam.py verify
    python3 -B iam.py solve examples/three_clauses.cnf --kernel dag
    python3 -B iam.py solve examples/three_clauses.cnf --kernel dag --dag-join fused
    python3 -B iam.py solve examples/three_clauses.cnf --kernel stream
    python3 -B iam.py solve examples/three_clauses.cnf --kernel hybrid

DAG is the default CLI kernel, with pairwise joins (faster on the measured
suite). Stream is recommended for the larger dense random examples.
For the DAG and stream use --dag-max-nodes, --dag-max-work,
--dag-max-cache and --max-bits. For the DAG also use
--dag-gc-threshold 0 to disable collection, and --dag-cache-policy evict
to allow bounded cache flushing rather than stopping. The stream uses
dynamic conditioning and does not honor the fixed --order option or
the DAG join, GC or eviction options. The original sparse/hybrid kernels
retain their v0.1 options. Resource budgets are not total memory or
wall-clock limits. UNKNOWN_BUDGET is an incomplete result, never UNSAT.

    make bench-dag
    make bench-recovery
    make bench-stream

The compressed regression compares all 1,980 count results across both
orders and both DAG joins to brute force; exercises non-Boolean integer
factor contraction in 1,920 pointwise cases; verifies 80 eviction
counts (433 actual cache flushes); and checks the scalar route against
825 independent brute counts. The original 594 comparisons and native
geometric tests are rerun by the same verify command.

## 6. Measured evidence

The archived v0.1 hybrid run used 27 random formulas (three per size
8..24) and six structured NAE chains. The v0.2 suite reuses the exact
same inputs and reference counts, then adds three random cases for each
of 26,28,30,32,36,40,48,56,64 and three further cases at 80. All random
clauses are reproducible and unfiltered, ratio about 4.25. Independent
references use brute force and literal-based DPLL counting; for the
chains use the closed form 2 F_(n+1). Every completed count is checked,
and every SAT result has a validated witness.

| Suite | v0.1 hybrid | v0.2 materialized DAG | v0.2 scalar stream |
|---|---:|---:|---:|
| Original 27 random cases | 20/27 | 27/27 | 27/27 |
| Additional 18 cases, n=26..40 | not run | 18/18 | 18/18 |
| 9 cases, n=48,56,64 | not run | 0/9 | 9/9 |
| 3 cases, n=80 | not run | not run | 3/3 |
| All tested random cases | 20/27 | 45/54 | 57/57 |
| NAE chain n=512 | exact | exact | budget hit |

Both compressed variants used 300,000 arena nodes, 3,000,000 counted
work calls, 500,000 cache entries and a 4096-bit coefficient/count
limit. These are representation-specific constraints, not equal
time, byte or arithmetic work budgets across kernels. No speedup
factor or hardware claim follows from these tests.

At n=40 the three GC/pairwise runs created 149,890, 173,377,
181,681 total nodes; fused created 110,584, 124,098, 115,052.
GC reclaimed 287,074 nodes in aggregate across the sweep.
Fused was slower in measured Python elapsed time. Neither completed
the nine 48..64 cases; eviction shifted cache failures to the node
ceiling, without completing more of those cases.

The scalar stream returned counts [4,132,10] at n=48; [0,0,0] at n=56;
[912,0,2772] at n=64; and [463,0,0] at n=80. At 80 its largest
compiled/residual clause arena was 1,428 nodes, but the largest memo
had 12,000 entries with 915,024 scalar key slots, and the largest
counted work was 1,224,742. Reporting only the clause nodes would hide
residual-state cost. The stream hit the work limit at n=512 on the
structured NAE chain; the pairwise DAG completed this chain using 5,608
arena nodes, a bucket frontier of 2 and 8,671 apply calls. The two
representations have genuinely different favorable instance classes.

### Metrics

DAG nodes include unique intermediate nodes, not just active roots.
Peak arena nodes exclude the temporary copy during compaction. Total
nodes created may exceed peak arena occupancy after collection. Active
reachable nodes do not include witness history. Memo key slots count
scalar components, not actual Python bytes; keys, dictionary overhead,
integer size and temporary work are additional costs. Work counts
recursive apply calls (and for stream, state/restriction calls), not all
primitive arithmetic, scans, sorting, graph ordering, memory or runtime.
Stream memo includes scalar residual counts and restriction cache.
The independent reference runtime is not part of reported solver time.

### Included artifacts

- `results/baseline_hybrid.json`: preserved v0.1 input/reference/result set.
- `results/dag_benchmark.*`: original pairwise pre-GC experiment, no GC.
- `results/dag_gc_benchmark.*`: pairwise with GC threshold 75,000.
- `results/dag_fused_benchmark.*`: fused with same GC threshold and limits.
- `results/cache_recovery.*`: targeted bounded-cache eviction reruns.
- `results/stream_benchmark.*`: scalar residual sweep with all references.
- `results/verification.txt`: full v0.1/v0.2 verification transcript.
- `results/bench_vectors.json`: unchanged local H24/H30 test vectors.

The RTL in this archive is the v0.1 candidate local signed datapath.
No HDL simulator, synthesis, physical bench, or quantum backend was
used in the v0.2 verification. The exact software math is executable
and verified; the compressed DAG/state store is not implemented in RTL.
