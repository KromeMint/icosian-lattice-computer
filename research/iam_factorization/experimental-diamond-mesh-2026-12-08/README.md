# IAM factor research — diamond mesh experimental branch (2026-12-08)

A side-by-side companion to v0.9.12-sewn, not a change to its proven
phase kernels or an integration into the production prime entry point.
The earlier solver tests individual projective return and pair trace
equality. This experiment follows the exact lifted integer diamond
and assembles modular square witnesses from multiple relations.

The relation algorithm is a from-scratch multiple-polynomial sieve
with one/two residual-prime closure, not a new general factoring
algorithm. No conventional black-box factorization routine is called by
the solver. The choice among the eight divisors of the h30 period is
a native-inspired heuristic; only benchmark evidence can establish a
benefit. The independent golden orientation/minor proof is in the
maths repository, not conflated with this sieve.

## Build and reproduce

GMP, C++17 compiler, pthread support for revisions 4–5. Python 3.10+
for harnesses. SymPy is only used for public small-prime score setup,
fresh manifest generation and post-run proof proposals.

    sh build.sh
    python verify_benchmark.py
    python benchmark_mesh.py ladder
    python benchmark_mesh.py golden
    python benchmark_mesh.py wide
    python tune_mesh.py 192
    python tune_mesh.py 224
    python improve.py ladder
    python improve.py wide
    python parallel_cases.py v5 fresh256_0

Raw benchmark commands are encoded in the scripts and ledgers.
The archived JSONL files retain all inputs, caps, outcome, factor
witness, final statistics, and sparse progress samples; they are not a
complete stream of every progress print. Re-running scripts overwrites
some ledger files. Preserve a copy for comparisons.

Versions:
- v1: square A; exact division and one/two residual prime graph.
- v2: smooth squarefree A and independently signed modular roots.
- v3: faster residue arithmetic, candidate selection and trial-pass
  routing; no change to the witness identity.
- v4: shared parity mesh with independent collection workers.
- v5: high-prime-first elimination to reduce early dense fill.

Example one-worker call:

    ./diamond_mesh_v5 42986065766239218977092649873 1 3000 8192 32 400 1 1 1

Arguments: integer, multiplier, factor-base bound, half interval,
residual-prime bound factor (times factor-base bound), max polynomials,
double-residual enable (0/1), smooth-A method (0/1), worker count.
The worker count must be one in square-A mode. Input is expected to
be an odd composite. The solver can return FACTOR or UNKNOWN;
host wall-clock limits may additionally return TIMEOUT. A proper
divisor is always checked; this is not a primality test.

## Provenance and scope

The source v0.9.12-sewn checkpoint was
677109b5e8b04db55c2e450eddd57abef2b7e287. Its local exact regression
was rerun successfully: 86,400 Hamilton products, 5,663 rational row
identities, 450 rectangle comparisons, 64 alias refinements, and 265
single scans. Archived wide timings are historical, not matched-hardware
new runs.

Three archived inputs plus 16 seeded fresh balanced semiprimes form
this small research set. The fresh seed is 82123517, the constructions
use exact-width halves and accept only exact target product width.
No factors or order truth are fed to the solver. Multiple schedules
were explored after seeing prior results, so this is explicitly an
exploratory tuning set, not a preregistered blind performance claim.
See PROOFS.md and RESULTS.md for identity, counts, limitations and
the independent recursive exact factor-prime certificate.

Optional integration with the unchanged v0.9.12-sewn directory:

    python hybrid_factor.py 262373517786551 --native-width 0
    python hybrid_factor.py 101 --mode prove
    python hybrid_factor.py 42986065766239218977092649873 --workers 1

The adapter delegates screen/prove and optional initial native fold,
then uses v5 for a bounded factoring attempt. It preserves prior
composite witness / unresolved status when the companion does not
factor. The separate relation status records TIMEOUT or UNKNOWN.
The two inherited manifest IDs rough144_0 are distinguished by bits
and N (one 143-bit archived replay, one 144-bit archived fresh).
