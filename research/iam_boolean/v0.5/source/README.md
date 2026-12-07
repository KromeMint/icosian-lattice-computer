# IAM Boolean / signed ternary reference build — v0.5

**New in v0.5:** phase-normalized signed decision DAGs, exact differential
equivalence modulo complement and fused residual factor counting.
See [DIFFERENTIAL.md](DIFFERENTIAL.md) for proofs and ablations.
Use `--kernel differential` (demand backprojection + fused) or add
`--differential-mode signed` (materialize the signed conjunction).
Use `--differential-mode fused` for the matched factor-fold ablation without backprojection.
The v0.4 nonlinear projection and earlier kernels are retained.

**New in v0.4:** exact nonlinear functional elimination, including compact
Tseitin clauses, native 16-gate compilation, acyclic dependency projection,
signed-pair lifting and bounded reduced Boolean decision DAGs. See
[NONLINEAR.md](NONLINEAR.md) for proofs and benchmark limitations.
Use `--kernel nonlinear`. The prior kernels remain unchanged.

**New in v0.3:** see [HOLONOMY.md](HOLONOMY.md) for exact signed input
transports, H30 relation balance, affine rank, signed residual orbit
keys, mixed affine-core projection, and matched ablations. Use
`--kernel orbit` and optionally `--orbit-core-width 16`.
The v0.2 specification and kernels are retained.

**New in v0.2:** exact compressed folded DAG (weighted shared branch states,
projective integer content reduction, fused contraction, and optional
cache eviction) and scalar residual contraction. See [COMPRESSION.md](COMPRESSION.md) first. The v0.1
mathematical specification and spectral solver remain included below.
The default CLI kernel is now DAG / pairwise; use `--kernel hybrid`
for the v0.1 Walsh-hybrid route, or `--kernel stream` for scalar residual contraction.

**Executable exact-arithmetic prototype.** This builds the native 120-vertex golden
quaternion carrier, its H24 subcarrier, the four order-30 phase orbits, a complete
binary-Boolean gate compiler, a signed two-channel local gate, and an exact CNF
#SAT solver. The package also contains candidate RTL and portable bench vectors.
No external service, dependency install, or floating-point approximation is needed
for the Python build.

## Quick start

Python 3.10+ (standard library only). Extract the ZIP, enter this directory, and run:

```sh
python3 -B iam.py verify
python3 -B iam.py gate 0001
python3 -B iam.py solve examples/three_clauses.cnf
python3 -B iam.py solve examples/shared_contradiction.cnf
python3 -B iam.py bench --kernel hybrid --output results/hybrid
python3 -B iam.py bench --kernel sparse --output results/sparse
python3 -B vectors.py > results/bench_vectors.json
```

On Windows, use `py -3` instead of `python3` if needed. The gate truth word
is ordered 00,01,10,11; 0001 is AND, 0111 is OR, 0110 is XOR. The gate CLI
prints doubled coordinates, integer gate-word exponents and phase offsets.

The solver accepts DIMACS CNF. SAT returns an exact count and, by default, one
checked assignment in variable order. UNSAT returns count 0. UNKNOWN_BUDGET returns
a null count and witness, an explanatory reason, and exit code 2; it never means
UNSAT. `--count-only` discards witness history. `--kernel sparse` disables the
dense transform; `--order natural` replaces dynamic min-frontier ordering.
The resource controls are `--max-products`, `--max-butterflies`, `--max-terms`,
`--max-frontier` and `--max-bits`. These are local/arithmetic controls, not a
complete process memory or time sandbox.

## Source layout

- `carrier.py`: exact Z[phi] doubled-coordinate arithmetic, quaternion product,
  120 vertices, H24 and Q8, native gate words, spectral and H30 maps.
- `ternary.py`: lossless pair encoding, every Boolean gate, signed overlap.
- `solver.py`: native H24 clause compilation for up to 3 distinct variables,
  exact support-labelled dyadic factors, sparse and transform joins, elimination
  and witness reconstruction; wider clauses use direct algebra.
- `iam.py`: command line; `verify.py`: independent regressions;
  `bench.py`: deterministic scaling tests, including a separate DPLL oracle.
- `vectors.py` and `results/bench_vectors.json`: exact interchange format for
  all 16 operators, 120 clock vertices, and 256 local folded port test vectors.
  These are usable for a separate bench adapter without assuming its SDK or ABI.
- `rtl/`: proposed SystemVerilog ternary gate, four-lane wrapper and H30
  antipodal phase selector, with testbench.

Provenance: the native construction follows the IAM carrier conventions
worked through in the existing math project (golden-pair Hamilton arithmetic,
H24 truth faces, order-ten alpha, and H30 clock action); the folded factor
execution and benchmark are this package's reference implementation. This
is a standalone snapshot, not a change to the existing maths repository.
No ownership or originality claim is made for the standard Walsh transform,
parity-polynomial multiplication, or variable elimination.

## Mathematical specification

### 1. All 16 binary operators

Let phi satisfy phi²=phi+1. Each coordinate is (a+b phi)/2 with a,b integral.
Multiplication of golden integer pairs before denominator adjustment is

    (a,b)(c,d) = (ac+bd, ad+bc+bd).

The carrier is the 120 unit vertices of the 600-cell, in the standard
quaternion orientation in carrier.py: 8 coordinate units, 16 half-integral
sign vertices, and 96 even permutations of (0, ±1/2, ±phi/2, ±(phi-1)/2).
Closure, norm, and signed overlap are exhaustively tested on all 14,400
ordered vertex pairs. H24 is the 24-element rational-coordinate subgroup.

For a truth table f=(f00,f01,f10,f11), define the truth vertex

    Q_f = ((-1)^f00 + (-1)^f01 i + (-1)^f10 j + (-1)^f11 k)/2.

It is one of the 16 half-integral H24 vertices, bijectively. Let
alpha=(phi-i+(phi-1)j)/2, h=(1+i+j+k)/2, r=(1-i+j+k)/2.
With [a,b]=aba^-1 b^-1 and conj_g(a)=gag^-1, define
G(a,b)=conj_r([a,conj_h(b)]). The four input cases give
G(alpha^x,alpha^y)=alpha^(xy). The three cases with a unit operand are
immediate from the commutator; the fourth is checked by exact golden arithmetic.
Then every Boolean f has the native word

    alpha^c0 (alpha^x)^cx (alpha^y)^cy G(alpha^x,alpha^y)^cxy

where c0=f00, cx=f10-f00, cy=f01-f00,
cxy=f11-f10-f01+f00. Its value is alpha^f(x,y) by the Boolean
multilinear interpolation identity. All 64 input cases are tested.

For the spectral vertex, the map q=(w,x,y,z) -> h(w-zi-yj-xk) is the
normalized 4-by-4 Walsh matrix in the declared order. It maps H24 to
itself and is involutive. Multiplying coordinates by 2 gives integral
spectral values, not necessarily single trits.

### 2. Four clocks and the signed overlap

With g=(-phi+j+(phi-1)k)/2, C(q)=g q h. Exact orbit traversal partitions
the 120 carrier vertices into four disjoint 30-cycles. C^15(q)=-q on each
orbit. The gate mask shifts clock j by 15 f_j modulo 30. Under composition
the mask action corresponds to bitwise XOR, rather than arbitrary
composition of Boolean functions; local logic composition is handled by
the gate algebra below. All 256 mask combinations are checked on the
full 120-vertex carrier.

For native unit vectors p,q, put A=p+q and B=p-q. Then A·B=0,
||A||²+||B||²=4 and ||A||²-||B||²=4 p·q by bilinearity and unit norm.
Keeping both channels preserves the signed overlap instead of losing it
by retaining only the norm sum.

For phase a,b in {+1,-1}, let

    S=(a+b)/2, D=(a-b)/2.
    a=S+D, b=S-D.

The legal states are exactly (+1,0),(-1,0),(0,+1),(0,-1).
The inverse proves this local encoding is lossless. In particular
ab=S²-D²: agreement and disagreement carry opposite signs.

For two functions in paired form U=(S,D), V=(T,E), independent
branchwise multiplication gives exactly

    U*V = (ST+DE, SE+DT).

The first component is the average of (S+D)(T+E) and (S-D)(T-E);
the second is their half-difference. The same reasoning holds for
arbitrary rational-valued factors, not just local unit phases.
For any binary Boolean gate, let (c0,cy,cx,cxy) be the unnormalized
Walsh coefficients of its output phase (-1)^f. Then the folded output is

    S_out = (c0+cy*T+cx*S+cxy*(ST+DE))/4
    D_out = (cy*E+cx*D+cxy*(SE+DT))/4.

The four Walsh characters interpolate any function on two input bits,
so the formula is exact on both branches. All 256 local gate contexts
and 4,096 compositions of three truth operators are checked.

### 3. From native gates to exact SAT

Write s_i=(-1)^x_i and s_A=product_{i in A} s_i. Then s_A s_B=s_(A XOR B).
A factor is an exact polynomial sum_A (integer_A / 2^e) s_A.
Its support records the real variable labels, so equal channels with
different dependencies are not merged. For a clause with literals l,
its satisfaction indicator is

    F_clause = 1 - product_l(1+sign(l) s_|l|)/2^k

after removing duplicate literals; tautologies use 1.
For up to three distinct variables the implementation instead constructs
two native H24 truth faces, transports the second by its relative
quaternion, applies the spectral map and folds across the third input.
It converts the resulting phase to the indicator (1-phase)/2.
The native and direct algebraic compilers agree for every signed clause
pattern of width 0 through 3. Wider clauses use direct expansion.

For variable x, split each incident factor as S+s_x D. Multiply all
incident factors with the two-channel law above, then average over x
(retain the final S). Factors that do not involve x commute with the
average and are retained unchanged. Induction over eliminated variables
therefore preserves the exact uniform mean of the product of all clause
indicators. After n eliminations the result is precisely

    count = 2^n E_x[product_clause F_clause(x)].

The product is 1 exactly when every clause is satisfied. Thus count is an
integer equal to the number of satisfying assignments. Reversing the
elimination order, choose a branch with positive incident factor
product, which exists whenever the marginalized factor is positive.
This reconstructs a full witness, and the implementation checks it
against the original clauses.

The differential product DE is essential. For x AND NOT x, separate
averages are both 1/2, but the differential coefficients have opposite
signs, so ST+DE=1/4-1/4=0. Dropping D incorrectly reports a nonzero result.

### 4. Dense signed transform kernel

Sparse multiplication sums over mask pairs A,B with result mask A XOR B.
On a frontier of k distinct variables, pack masks into N=2^k slots.
Define H_N(a)(u)=sum_A (-1)^(u·A) a(A). By the character-product law,
H_N(a *_xor b)=H_N(a) H_N(b); character orthogonality gives H_N²=N I.
Consequently inverse transformation after pointwise multiplication,
with exact division by N, gives exactly the sparse result. The recursive
butterflies are (u,v)->(u+v,u-v), the same signed sum/difference operation
without a normalization until the inverse. The hybrid kernel uses this
route only when its estimated work is below direct product work and the
dense vectors fit the coefficient-slot budget. All arithmetic is exact.

Sparse cost is O(|a| |b|) coefficient operations. A dense join uses
3 k N/2 butterflies, N pointwise multiplications, and N normalizing
divisions, plus packing/extraction. Each butterfly is two additions or
subtractions. This is O(k 2^k) arithmetic operations, not O(k) or
polynomial in arbitrary frontier width. Integer bit lengths matter too.

## Scope / hardware

Local state is genuinely ternary, but general multi-input sums are not
always trits; they require exact integers, dyadic scales, and dependency
labels. Clamping signs or treating four clocks as a proof of bounded
global state would be unsound. A bounded-width formula can be easy even
when it has many variables. Arbitrary CNFs may generate exponentially
large local supports. This is not a P=NP proof, a quantum speedup result,
or a demonstrated polynomial-time general SAT algorithm.

To run candidate RTL with a compatible Icarus Verilog installation:

```sh
make rtl
# or:
iverilog -g2012 -s tb_iam_ternary_gate -o iam_rtl_tb rtl/iam_ternary_gate.sv rtl/tb_iam_ternary_gate.sv
vvp iam_rtl_tb
```

The local port uses two signed 2-bit fields, S,D, each in {-1,0,+1},
a four-bit gate mask, and valid. The phase port uses 0..29 indices.
Four lanes evaluate local gates in parallel; this is not a global
coefficient store. The testbench exercises the single-lane gate and
phase mask. RTL is a candidate source, **not simulated, synthesized,
timed, or run on hardware in the build environment**; no HDL simulator
or quantum bench connection was available here. The Python reference
and portable vectors are tested. A bench integration must map its own
ports/SDK, preserve scales and supports, and compare outputs with vectors.

## Validation and benchmark data (v0.1 spectral baseline)

See `results/verification.txt` for the executable regression transcript.
The benchmark uses 6 structured NAE chains with n=16..512 variables;
each consecutive triple cannot be all zero or all one. Such words have
runs of length at most two. Choosing the first bit and a composition of
n into 1s and 2s counts exactly 2 F_(n+1), with F_0=0, F_1=1.
It also uses 27 reproducible random 3-CNFs (3 instances each at n=8,
10,12,14,16,18,20,22,24), clause-to-variable ratio about 4.25.
The independent DPLL reference does literal simplification, forced
assignment and branching, not Walsh arithmetic; checked against full
enumeration for the small cases. No reference solver is used during IAM
execution. All SAT witnesses are checked against the original formula.

The two kernel runs have the same fixed resource caps: 2,000,000 scalar
multiplications, 15,000,000 butterflies, 131,072 local coefficients,
frontier 24, numerator width 4096. Both runs retain the original inputs,
exact references, timings, outcomes, statistics and budget failures in
JSON and CSV. Timings are indicative only, from a shared host; both kernels
were run with other work active. Count and operation metrics are the
primary comparison. Measurements do not include all Python overhead.

Metric definitions:
- `frontier`: maximum number of remaining variables in one eliminated
  bucket, before the join (excludes that bucket's eliminated variable).
- `peak_local_terms`: maximum observed number of nonzero terms in an
  intermediate coefficient map / folded pair.
- `peak_resident_factor_terms`: active + saved witness factor entries;
  not measured memory in bytes and does not include transient workspace.
- `pair_products`: sparse scalar multiplications; `transform_products`:
  dense pointwise products; `transform_butterflies`: sum/difference pairs.
- `peak_transform_slots`: max dense mask-array and two coefficient-vector
  slot count, separate from sparse entries; not total memory.
- `numerator_bits` and `denominator_exponent`: peak tracked coefficient
  magnitude bit length and dyadic scale; output count has its own bit length.
- `differential_joins`: merges in which both differential maps are nonempty.
- `native_clauses`: inputs compiled through the H24 path (tautologies short
  circuit); `generic_clauses`: wider-clause direct fallback.

Re-run the v0.1 spectral comparison with `make bench`, and v0.2 with
`make bench-dag`; `make verify` and `make vectors` cover both builds. The measured
scaling boundary is a resource-limited observation, not a hardness proof.

### Measured results (included runs)

| Random variables | Sparse complete / 3 | Hybrid complete / 3 |
|---:|---:|---:|
| 8 | 3 | 3 |
| 10 | 3 | 3 |
| 12 | 3 | 3 |
| 14 | 3 | 3 |
| 16 | 2 | 3 |
| 18 | 0 | 3 |
| 20 | 0 | 2 |
| 22 | 0 | 0 |
| 24 | 0 | 0 |
| **Total** | **14/27** | **20/27** |

All completed random counts agreed with the independent reference.
Both kernels completed all six structured NAE chains; the n=512
case contained 1020 clauses, used 24,450 sparse scalar products,
a maximum frontier of 2, and 8 local terms. Including saved factors
there were up to 9180 resident factor entries; numerator and denominator
sizes also grew (359 tracked numerator bits and denominator exponent
514). Do not read the 8 local terms as constant total memory.
