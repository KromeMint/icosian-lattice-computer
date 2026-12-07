# IAM v0.4: exact nonlinear functional projection

## 1. Native gates and finite differences

Use the v0.1 H24 encoding `q_f=(1-2f00,1-2f01,1-2f10,1-2f11)/2`
(the implementation stores doubled coordinates). The exact carrier word is
`alpha^f(x,y)`, validated at all four inputs of each of the 16
operators. Let `a=f00`, `b=f10 XOR a`,
`c=f01 XOR a`, `e=f11 XOR f10 XOR f01 XOR a`.
Then, in GF(2),

    f(x,y) = a + bx + cy + exy.

Evaluation at the four Boolean inputs proves the identity and uniqueness;
the inverse map is the indicated triangular system. Exactly eight operators
have (e=0), and eight (e=1).

For simultaneous input changes (u,v),

    f(x+u,y+v)+f(x,y) = bu+cv+e(xv+yu+uv).

Expand both products and cancel equal terms in characteristic two.
No approximation or missing cross term is permitted. This is a
local identity, not a claim that first-order differentials suffice for
global nonlinear SAT.

## 2. Recovering total functions directly from CNF

Normalize clauses by removing duplicates, ignoring tautologies, and retaining
the unique false local word for each nonempty clause. For scopes of up to
three variables the native clause compiler is checked at all truth rows in
each signed local pattern. Relabeling variables changes only the support,
not the local truth table. Wider clauses use direct normalized literals.

A group of clauses on a scope V (size k<=3) determines a relation R.
For a candidate output y, let U=V\{y}. The relation is a total function graph
if and only if for every u in {0,1}^U exactly one of (u,0),(u,1) belongs to R.
Proof: necessity follows from the definition of a total single-valued
function; sufficiency follows by defining f(u) as the unique allowed value.
The graph relation has 2^(k-1) allowed words and equally many forbidden
words. The decoded binary mask is compiled and checked through H24.
A constant or a function independent of an argument can discard that
argument because every row for its two values agrees.

Compact Tseitin relations often use binary and ternary clauses together.
For an observed scope V, a clause C on a subset W has a false *cylinder*
B_C: the words on V whose restriction to W equals the unique false word of C.
For a proposed function f, put B_f={(u,y): y != f(u)}.
Take only premises satisfying B_C subset B_f. If the union of their cylinders
equals B_f, their conjunction is exactly y=f(u), since its forbidden set
is that union. No other clause may be consumed on the strength of this
identity. This proves the cover test; it includes all three-clause encodings
of AND and OR and supports extra clauses that are not consumed. The implementation
first tries an exact same-scope graph and otherwise the cover test. Its
candidate discovery is deliberately local and incomplete; it is not a
general implication solver. A single clause may support more than one gate.

## 3. Nonlinear elimination theorem

**Statement.** Let F be a finite Boolean CNF. Suppose local selected gate
equivalences have pairwise distinct output variables z_j and an acyclic
definition graph. Each gate is equivalent to the conjunction of its own
consumed original clauses, and the other clauses are retained as R. Let
X be the complement of the output set, d=|X|=n-r. In topological order,
define L(x) by recursively filling each output with its total Boolean gate.
Then

    F(L(x)) = R(L(x)),
    #SAT(F) = sum_{x in {0,1}^d} R(L(x)).

**Proof.** Each selected equivalence is exactly the conjunction of its
certified premises by section 2. The conjunction of all equivalences and
the retained clauses is therefore F, even when the same premise belongs
to multiple equivalences (conjunction is idempotent). Acyclicity gives a
topological order; evaluate the gates in that order to obtain a unique
extension L(x). Each equivalence holds at L(x); hence F(L(x))=R(L(x)).
Conversely every assignment satisfying F must satisfy all selected gate
equivalences, and induction through the topological order forces it to
equal L of its own free-coordinate restriction. Restriction and L are
mutually inverse on satisfying assignments. Counting proves the formula.
QED.

The solver checks distinct outputs and rejects an added definition edge
if it would create a directed cycle. All clauses not certified as consumed
remain. This matters: two constraints x=y and y=x do not remove both free
coordinates; the inconsistent cycle x=y, y=not x must not be ignored.

The measured functional elimination count r is NOT an algebraic rank
invariant, nor is the greedy choice necessarily maximal. A different
labeling or orientation may yield a different r while preserving the
same exact count.

## 4. Signed overlap recovery under the projection

For two seed vectors x,x', let s=(-1)^x, s'=(-1)^x' coordinatewise.
Use the one-hot signed pair (S,D)=((s+s')/2,(s-s')/2). Its inverse is
(s,s')=(S+D,S-D). The phase product of two such pairs gives

    (S,D)*(T,E) = (ST+DE, SE+DT).

Proof: multiply their two unfolded components, then take half sum and half
difference. For an arbitrary two-input truth mask, write its phase function
as the exact degree-two Walsh polynomial in the two input signs. Evaluate
that polynomial using pair addition, scalar multiplication, and the pair
product above. The two unfolded components are consequently the original
pointwise Boolean output phases. In the implementation the denominator is
4 and the resulting pair is one-hot and integral.

Apply this identity to each selected gate in topological order. Induction
shows that the signed pairs at each output equal the pairs formed by
independently lifting x and x'. Hence the original signed normalized overlap
for n>0 is exactly

    O(L(x),L(x')) = (1/n) sum_i (S_i^2-D_i^2).

Indeed S_i^2-D_i^2=s_i s'_i. This does not mean overlap on the smaller seed
space is numerically identical; dependent coordinates still contribute.
The original full overlap is recoverable without losing the signs.
The implementation exposes lift_signed_pair and checks 1,000 lifted pairs.
The residual formula determines which seed assignments are solutions.

## 5. Avoiding full polynomial expansion: bounded decision DAG

Represent each projected bit by a reduced ordered Boolean decision DAG
with terminals 0 and 1. Intern a node (k,l,h) for variable rank k and
low/high children; if l=h, return that child. Shared tuples share identities.
For two nodes A,B and a native mask m, apply m to their represented Boolean
functions. At the smallest input rank, recursively apply m to both pairs
of cofactors, then intern their parent. Terminal cases use the exact truth
mask. The proof is induction on the remaining ordered ranks, by Shannon
restriction: the result has the correct function on each branch and hence
on all assignments. Constant and projection simplifications preserve this.
Every residual clause is the OR of signed projected literals; combine
them by AND. Thus the root represents R(L(x)). No full ANF is expanded.

Track a conservative support for each selected output as the union of
its input supports. Partition retained clauses into connected components
of intersecting seed supports. Disjoint components depend on disjoint seed
sets, so their model counts multiply. Seeds not used by any retained
constraint multiply the count by 2 per unconstrained bit. Over-approximating
support may merge components but cannot cause invalid splitting.

For a resulting component of w seeds, define terminal rank w and
T(0)=0,T(1)=1. For node u=(k,l,h) define

    T(u) = 2^(rank(l)-k-1) T(l) + 2^(rank(h)-k-1) T(h).
    count(root) = 2^rank(root) T(root).

Proof: the two terms count the disjoint branches of the top variable;
ranks skipped before the child are free. The initial power accounts for
ranks skipped before the root. This works also for a terminal root.
A nonzero low child permits choosing 0, otherwise choose 1; fill skipped
seed bits with 0 and lift through the gates. Verify the resulting witness
against the original clauses.

Budgets limit charged structural operations, allocated nodes, per-component
apply memo size, and count bit length. A budget or Python recursion-depth
exhaustion yields UNKNOWN_BUDGET, never a false UNSAT result. These are not
wall-clock, total memory, or bit-operation caps.

## 6. Complexity boundary

If r outputs are eliminated, exhaustive checking of the remaining d seeds
is sufficient, but still potentially exponential. The decision DAG can
avoid such enumeration when sharing is substantial; for a particular
apply call its memoized subproblem count is bounded by the product of the
operand node counts (including terminals). The cumulative intermediate
DAG and the order matter. Greedy cycle checks, support bit sets, and
integer arithmetic also cost resources; the measured work counter is not
a machine-independent time complexity bound. No universal polynomial
bound on the reachable or intermediate DAG is proved here.

A monotone read-once OR or AND accumulator on k seeds has a particularly
simple exact count with its output constrained to 1: 2^k-1 or 1.
With reverse introduction order its final ordered DAG has k nonterminal
nodes, one per seed. Each new gate attaches one decision node to the earlier
root with a terminal branch. Starting with k seed nodes and adding k-1
decision nodes explains the measured 2k-1 allocated nodes for this family.
The same proof applies to an alternating AND/OR right-composed accumulator:
each new input either forces an output or leaves the prior result.

General random CNF need not contain any recoverable local total function
graphs at all, and even if it does, its residual may have exponential
complexity. This build establishes exactness and a structured compression
result; it does not prove P=NP, nor a polynomial algorithm for general SAT.
The v0.3 orbit engine remains available for inputs that do not suit this
kernel. No external quantum hardware benchmark or repo modification was
performed.

## 7. Parsimonious circuitization obstruction

For ANY 3-CNF F with n variables and m>=1 clauses, construct two binary
OR gates per clause (signs built into the truth masks) and m-1 AND gates
to conjoin the clause outputs. Assert the final output. Each gate has
four forbidden truth rows, encoded in four clauses. The new CNF has
n+3m-1 variables and 12m-3 clauses. Every original assignment uniquely
extends to all gate outputs, and the final assertion holds iff F holds.
This is a parsimonious reduction; the original satisfying count is retained.

It follows that a high functional-elimination fraction alone gives no
general SAT speed guarantee: circuitizing arbitrary formulas can introduce
arbitrarily many eliminable total outputs (additional identity chains
can pad it further). A universal polynomial-time algorithm for the
remaining seed constraint would suffice for P=NP, but no such result is
proved. The meaningful next target is a bound on residual decision DAG
growth, not simply increasing the number of recoverable gates.

The circuitization experiment in bench_circuitization.py demonstrates
this boundary on six prior random 3-CNF inputs. It stores both original
and transformed clauses; counts are checked against the prior independent
original oracle. Budget failures are reported explicitly, not replaced
with the reference count.

## 8. Reproducibility

    python3 -B iam.py verify
    python3 -B iam.py solve examples/nonlinear_tseitin.cnf --kernel nonlinear
    python3 -B bench_nonlinear.py
    python3 -B bench_circuitization.py

The benchmark writes all input clauses and reference counts, not only
successful runs, to results/nonlinear_benchmark.json and .csv.
The 19 new constructed instances are independently counted by explicit
seed enumeration, recurrence counting, or products over separate blocks.
The 83 inherited inputs reuse the earlier independent oracle values,
including the separately verified 128-variable inputs. No earlier solver
outputs are substituted for timeouts. The new budget is 500,000 work
charges, 100,000 allocated BDD nodes, 100,000 cache entries, 4,096 count
bits. It is intentionally finite and differs from prior orbit budgets.
See the measured summary below.

### Measured summary (v0.4)

| Input family | Original n | Eliminated | Seeds | BDD allocated | Final live | Count |
|---|---:|---:|---:|---:|---:|---:|
| Nonlinear chain | 1024 | 1022 | 2 | 5 | 0 | 4 |
| Planted circuit | 1024 | 1014 | 10 | 140 | 4 | 64 |
| AND accumulator | 1023 | 511 | 512 | 1023 | 512 | 1 |
| OR accumulator | 1023 | 511 | 512 | 1023 | 512 | 2^512-1 |
| Alternating accumulator | 1023 | 511 | 512 | 1023 | 512 | recurrence oracle |
| Compact Tseitin AND | 1023 | 511 | 512 | 1023 | 512 | 1 |
| Compact Tseitin OR | 1023 | 511 | 512 | 1023 | 512 | 2^512-1 |
| 128 independent nonlinear circuits | 1024 | 768 | 256 | 768 | 256 | 3^128 |

All 19 new controls matched independent references (18 SAT, 1 UNSAT).
Across the 83 inherited cases, 45 completed with matching counts and 38
exhausted the apply cache. Of the 66 random CNFs, 28 completed exactly and
38 reached that budget. None of the 66 yielded any recoverable local
total gate. All 17 inherited structured controls completed. Therefore the
new kernel is valuable for circuit-structured inputs, but is not a
replacement for the prior orbit kernel on arbitrary inputs.

The full verification command includes 1,144 new formula checks in each
of two seed orders, all 256 ternary truth relations, all 16 native binary
operators, signed lift and finite-difference identity tests, and explicit
budget-failure tests. Earlier package verification suites are retained.

Circuitization: see results/circuitization_benchmark.txt. The 8-, 16-,
and 24-variable original formulas completed with identical exact counts;
40-, 64-, and 128-variable originals hit BDD budgets despite eliminating
every newly introduced dependent variable. The residual is the obstacle.
