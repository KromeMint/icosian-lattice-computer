# v0.9.8-wall — frozen v0.9.7 resource ladder, 135–192-bit products

This is a benchmark checkpoint, **not a new factorization solver**.
The exact v0.9.7 on-demand solver is invoked from its sibling directory.
Preregistration commit 2265346e790317045afd945eefc4b6187b9a707f
contains the public input manifest, generation/runner code, source hashes,
sealed witness commitment and deterministic replay rule.
Each random accepted candidate is a product of equal-width distinct
probable primes (SymPy isprime); no rank-based selection.
Repeated GCD with the primorial through 2^22 exactly removes every
prime factor <=2^22; requiring nonunit residual for all five quantities
p-1,p+1,q-1,q+1,q-p excludes smooth quantities.

Tier A uses 2^19 lift width, 2^17 fold width, cap 2^34 per arm.
Five inputs run in up to three independent processes; CPU and wall times
and peak RSS recorded. Tier B replays earliest completed UNKNOWN
with 2^20 lift width, 2^18 fold width, cap 2^36 per arm.
Each run has an address-space and wall clock guard. UNKNOWN is a
completed cap stop, not a primality claim; process/time limits separate.

```sh
(cd ../v0.9.7; sha256sum -c ../v0.9.8-wall/baseline.sha256)
sha256sum -c preregistration.sha256
python benchmark_wall.py    # use a fresh copy with no existing result files
python audit_wall.py         # requires released witnesses and SymPy
```

The solver never reads the witness file. Audit reconstructs the samples
from the committed seed and independently checks returned factors and
rank bounds; optional counterfactual widths are post-run diagnosis,
not timed solver runs.

Tier C is an explicitly post-audit conditional recovery:
```sh
python conditional_replay.py
python audit_wall.py
python prime_certificates.py
```
C raises the 159-bit miss's cap to 2^37 based on its audited minimum
closure. It must not be reported as a fresh blind factorization.
See RESULTS.md for all outcomes, exact bounds and certificates.
