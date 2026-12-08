# IAM factorization v0.9.3 — public orbit atlas lift

Separate successor; earlier versions stay frozen. Uses the ordered
golden walk, exact Fibonacci subsequence, unit-content gcd, and
bounded row windows. See PROOFS.md for the orbit-count bound,
rank contraction invariant, full-lift alias recovery, and completeness.

```sh
python verify_lift.py
python run.py 4181 --lift clock30 --backend gmp
python run.py N --lift prime200 --max-width W --max-gaps B --backend gmp
python benchmark.py
```

The named scales are fixed before test inputs: clock30 is lcm(1..30);
prime200 the LCM of exact ranks of the first 200 primes.
Default lift is clock30, identity reproduces the original generator.
The gap budget is measured in lifted indices; witness_gap records an
original Fibonacci index whose gcd is the output factor. Do not
confuse these with the old unlifted first-gap prefix.
Full-bound guarantee for even lifts is floor((floor(sqrt(N))+1)/2).
Benchmark source and two fresh random public samples were committed
before execution; no solver factor oracle or rank-based sample filter.
SymPy is used only in the external sample generator and audit.
