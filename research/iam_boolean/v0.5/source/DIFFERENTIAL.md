# IAM v0.5 — signed differential classes and residual contraction

This is a continuation of the v0.4 nonlinear projection theorem in
NONLINEAR.md. The original exact H24 truth encoding, H30 carrier transport,
signed S/D gate, nonlinear gate extraction and witness lift are retained.
The new kernel is a classical exact reference implementation of the
signed quotient, not a quantum-hardware result.

## 1. Differential class theorem

Over the Boolean cube, write XOR as +. Let e_i be the ith coordinate
vector, and define D_i f(x)=f(x+e_i)+f(x).

**Theorem.** Two Boolean functions f,g on the same labeled d-dimensional
cube have identical coordinate differences at every point if and only
if g=f+c for a constant bit c.

Proof: put h=f+g. The difference equality is equivalent to
h(x+e_i)=h(x) for every x,i. Every point is reachable from 0 by a path of
coordinate flips, so h(x)=h(0) identically. Conversely a constant has
zero difference. QED.

The regular representative is fhat=f+f(0). The pair (fhat,f(0))
determines f uniquely, including its phase (-1)^f. There are exactly
2^(2^d-1) such classes for d>=0: the value at the origin is fixed, and
all other values may be assigned independently. This factor-of-two
quotient is exact; it does not imply a polynomial bound on the number
of functions, or that equal scalar count/overlap implies equivalence.

## 2. Signed reduced ordered decision DAG

Represent a function by (u,s), encoded 2u+s. The terminal u=0 represents
constant 0 and sign s=1 its complement. Every regular nonterminal
function vanishes on the all-zero suffix. A node at rank k holds two
signed child refs (l,h). Equal children are removed. Otherwise take
s=sign(l), normalize both children by XOR s, and intern the tuple
(k,l XOR s,h XOR s). Return its ref with sign s.

Proof of normalization: the original function at the origin has the
value of its low branch at the origin, namely s. Simultaneously
complementing both branches changes the function by the same constant.
Induct on decreasing ranks; every interned node is regular. By Shannon
restriction the ordered representation is canonical: the first
essential variable is forced, and its children are canonical by
induction; normalization identifies precisely complements. Therefore
the ref's sign is the recovered phase, not an arbitrary hash.
The two refs u and u XOR 1 have the very same differential class.

For any native two-input mask m, signed inputs a+s,b+t are transported
through m'(a,b)=m(a+s,b+t). Remove the output anchor m'(0,0) and compute
the remaining regular mask by Shannon restriction at the earliest
active input rank. The original output anchor is XORed back.
Correctness follows by the truth-table identity at every input and
induction on the remaining ranks. All 16 masks and their four input
sign translations are checked through the existing native gate compiler.
A memo key (regular mask, regular a, regular b) is exact; input and output
phase transport never discards the nonlinear cross term. Cofactoring a
signed ref likewise commutes with its stored sign.

For n common seed coordinates, a normalized function with C
satisfying assignments has complement count 2^n-C. At a node use the
usual rank-skipping count recurrence from NONLINEAR.md, applying the
complement count to every signed child. In local single-factor counting,
ranks are renumbered over its exact support. Thus only actual omitted
variables contribute powers of two.

For two residual functions, signed overlap is exactly

    O(f,g) = 1 - 2 #SAT(f XOR g)/2^d.

This follows by summing +1 for equal outputs and -1 for different
outputs. The implementation uses the native XOR mask and exact signed
count. Identical regular refs with equal/different phase yield +1/-1
without enumerating the cube. Equal counts do not imply equal functions
(e.g., independent projections x and y).

## 3. Fused residual factor theorem

For a projected conjunction of functions F=(f_1,...,f_m), retain the
set of exact signed refs rather than materializing the conjunction as
a large intermediate BDD. Canonicalize by removing 1, duplicates, sorting,
and rejecting 0 or a complementary pair. These transformations preserve
the conjunction by idempotence, identity, annihilation and f AND NOT f=0.

Let V(F) be the union of exact essential-variable supports; define C(F)
to count satisfying assignments on precisely this set (the empty
conjunction has C=1 on the empty set). Select a variable i in V(F),
restrict all factors by i=b, and normalize to F_b. If that branch
contains a contradiction its count is 0. Otherwise

    C(F) = sum_{b=0,1} 2^|V(F) \ (V(F_b) union {i})| C(F_b).

Proof: the satisfying assignments on V(F) partition by coordinate i.
Under either assignment the residual constraints depend only on their
remaining support. Every omitted free coordinate admits two independent
values, giving the multiplicative factor. Induction on |V(F)| proves
termination and count correctness. A forced literal is the same
identity with the contradictory branch omitted. Multiple forced
literals can be applied together, replacing {i} by their fixed set.
If the factor-support graph splits into disjoint supports, the
solution sets are Cartesian products; multiply counts. Unconstrained
original seed variables are counted exactly once outside this recurrence.

The normalized factor tuple is a valid cache key in the fixed seed
labeling: exact refs determine functions including sign and support,
so count and a witness depend only on that tuple. It is not a general
signed permutation quotient of the variable labels. When the residual
is a single factor, count directly from the shared signed DAG.
For large banded inputs (each factor spans at most 4 ordered ranks),
the implementation optionally materializes the conjunction deepest
frontier first; this avoids a deep recursive factor chain. That
scheduling heuristic is counted separately (band_folds).
Otherwise branch by weighted factor incidence, with shorter factors
receiving higher priority. No general polynomial bound is assumed.

Witnesses combine disjoint supports and selected branch literals; lost
free variables default to zero. The v0.4 gate lift recovers all dependent
coordinates and checks every original CNF clause. UNKNOWN_BUDGET always
has null count and witness.

## 4. Native demanded-phase backprojection

Circuitized CNF is an important adversarial control: eagerly compiling
the entire output function can be expensive even after removing every
gate variable. A retained literal z=b on a selected gate z=f(x,y) is
exactly the predicate f(x,y)=b. Its native truth rows give the following
safe rewrites:

* All rows allowed: the clause is true. No rows allowed: delete the literal.
* One forbidden row (a,c): replace the literal anywhere in its clause
  by (x!=a OR y!=c), flattening that disjunction.
* A single allowed row (a,c): if the original clause is a unit
  demand, replace it by two unit demands (x=a), (y=c).
* Constants and unary masks obey the corresponding rules; other
  relations are left as signed DAG expressions.

Proof: each rewrite describes precisely the same allowed rows.
Disjunction substitution preserves truth, and splitting a unit
conjoined demand preserves truth. Definitions remain available for
lifting. A rewrite only introduces predecessors in the acyclic gate
graph, so repeated eligible substitution cannot create a dependency
cycle. The work budget still bounds long expansions. General
distributing AND over OR is *not* performed.

For an ordinary circuitization of m three-literal clauses using two
OR gates per clause, m-1 AND gates and a final unit true demand,
backprojection of the output recovers the original CNF clause
predicates. No intermediate global AND function has to be constructed.
This is exact demand-directed factor compression, not solving all
instances by circuitization.

## 5. Resource boundaries and comparison

Same-input comparisons use 500,000 charged structural operations,
100,000 allocated nonterminal DAG nodes, 100,000 cache entries per
component, and a 4,096-bit final-count budget. The signed kernel
aggregates apply, restrict and residual cache entries. The work counters
have differing per-operation costs; this is a nominal budget comparison,
not a proof of equal wall-clock time or equal memory. Timings are logged.
Python recursion depth can independently trigger UNKNOWN_BUDGET.
The banded and single-factor shortcuts are included in the final fused
mode. The recovery sweep explicitly raises budgets to 3M and 30M.
The implementation is classical stdlib Python; no external bench
execution is claimed. The SHA-verified v0.4 checkpoint was committed
separately in the compute repository.

A signed class still can encode an arbitrarily complex regular Boolean
function. Factor tuple states and intermediate factors may grow
exponentially, as may the number of calls in the recurrence. Neither
normalization nor local gate rewriting proves a polynomial bound for
general SAT. P=NP is unresolved by this build.

## 6. Reproduction

    python3 -B iam.py verify
    python3 -B iam.py solve examples/nonlinear_tseitin.cnf --kernel differential
    python3 -B iam.py solve examples/nonlinear_tseitin.cnf --kernel differential --differential-mode signed
    python3 -B iam.py solve examples/nonlinear_tseitin.cnf --kernel differential --differential-mode fused
    python3 -B bench_differential.py
    python3 -B bench_differential_recovery.py
    python3 -B bench_goals.py
    python3 -B bench_goal_recovery.py

The default differential CLI mode is goals (backprojection + fused).
The signed mode materializes the signed conjunction, whereas fused
mode operates on residual factors plus the stated local shortcuts.
All 102 prior input formulas and independent oracle counts are in
results/nonlinear_benchmark.json. Matched ablations store the exact input
index, baseline and new count, work, cache, state and timing records.
Recovery and circuitization results are separate. Verify without -O.

Tests: all 256 three-variable Boolean functions, 128 complement
classes, all 1,536 coordinate cofactors, 4,096 native mask applications,
1,000 fused conjunction and overlap tests, and every one of 1,144
formula regressions at both variable orders in each of the three new
modes. Earlier regression and hardware reference files are retained.

### Matched results

| Kernel, same nominal limits | All 102 inputs | Random 66 | Structured 36 |
|---|---:|---:|---:|
| v0.4 ordinary BDD | 64 | 28 | 36 |
| v0.5 signed BDD | 64 | 28 | 36 |
| v0.5 fused signed factors | 90 | 54 | 36 |

All completed counts agree with the corresponding independent reference.
Among the 64 inputs completed by v0.4 and the new kernels, the aggregate
allocated nonterminal node counts were 265,787 (ordinary), 262,051
(signed), and 36,066 (fused), a reduction of 86.43% for fused. These are
allocated-node totals, not peak process memory measurements. The sign
quotient by itself did not recover additional random cases at this budget.

The goal backprojection mode passed all 19 newly constructed v0.4
structured instances. For circuitized versions of 3-CNF on 8, 16, 24,
40, 64, and 128 original variables, the former eager fused path
completed three under the matched 500k work budget; backprojection
completed five. At 30M work the sixth (1,759 circuit variables) also
completed, matching its independent UNSAT reference. It eliminated 1,631
outputs, rewrote 1,631 native demand predicates, recovered 544 CNF clauses
and allocated 2,192 signed DAG nodes; work 10,481,059. No claim is made
that all possible circuits can be reduced in the same way.

For the 512-variable NAE chain the banded deepest-first fold used
38,235 work charges and 5,605 allocated nodes, completing at the matched
budget. This special-case scheduling avoids the deep recursive factor
state path. The fused count preserves exact single-factor cases as well.

### Recovery sweep (final implementation)

All 12 remaining random-input failures were retried at 3M charged work
and the remaining failures again at 30M, with a 500k aggregate per-component
cache and 100k node limit. Every one completed with a matching reference
count. All 66 random and 36 structured inherited/new cases therefore
complete in the tiered budget experiment (102/102). This is not a
same-budget claim: the 500k matched results remain 90/102.
The independent 128-variable random references include two UNSAT and one
SAT formula. All three are solved and the SAT witness is independently
checked against the original formula. The largest observed recovery
work is below 16M charges. Full results and individual time measurements
are in results/differential_recovery.json and .txt.
