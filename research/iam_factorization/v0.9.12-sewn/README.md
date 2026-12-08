# IAM v0.9.12 — conjugate-sewn prime and factor carrier

Standalone research checkpoint; earlier builds remain unchanged.
This version sews node/conjugate-node rails before constructing
chords. Exact rational phase and 35 same-source motifs feed the
recursive envelope lift and ordered rectangular fold.

## Prime-testing entry point

From this directory (Python 3.10+; the folded fast path uses GMP via
the inherited packed backend; SymPy is used only by test/manifest/audit scripts):

    python prime_kernel.py 101 --profile
    python prime_kernel.py 5777 --mode screen
    python prime_kernel.py 1009 --proof-trial-bound 2 --golden-width 64
    python prime_kernel.py 262373517786551 --mode factor --lift-width 256 --max-width 64
    python verify_prime_kernel.py

Programmatic integration:

    from prime_kernel import run, verify_certificate
    r = run(N, mode="prove", proof_trial_bound=10000, golden_width=0)
    if r.get("certificate"):
        assert verify_certificate(r["certificate"])

* screen: golden rank congruence, then 28 sewn strong phase tests.
* prove: screen + actual order certificate search; optional inherited
  golden proof fallback (--golden-width, default disabled).
* factor: prove + sewn lifted closure if not already proven or factored.
  FACTOR certifies a proper divisor, not necessarily prime factors.
* profile: exact golden rank, fixed directions, cycle count and full
  scalar period, only for proven primes; rank search is separately budgeted.
* PRIME means proven; COMPOSITE_WITNESS means disproven with residue
  evidence; FACTOR includes a checked proper divisor; UNRESOLVED is
  neither. Screen passing is never a prime certificate.

Order-certificate search is bounded by the explicit neighbor trial
factor bound (default 10,000). Increase it or use the golden width
fallback, not an implicit pass-to-prime conversion. Full fold caps are
independent. No implicit wall-clock timeout is used in the benchmark.

## Reproduction

    python reassemble.py
    sha256sum -c preregistration.sha256
    python verify_sewn.py
    python benchmark_sewn.py small
    python benchmark_sewn.py wide 0  # 0, 1, or 2; overwrites local logs
    python audit_sewn.py
    python subgroup_audit.py
    python orbit_audit.py
    python verify_prime_kernel.py

The full audit and seed regeneration additionally read the earlier
v0.9.9-twin and v0.9.10-lift sibling checkpoint inputs/witnesses.
Inputs and witnesses are archived with the ledgers. The frozen blind
factor benchmark was committed first (574f8aaa78842bb23d95dcd842a5ffccc2e06410);
the wide extension was committed before it ran
(6b2fc4b33b3c1e624d17b623330d2df5c3c097f5). The prime adapter and
its finite tests are a separate post-benchmark addition.
See PROOFS.md, RESULTS.md, prime_test_log.txt and prime_tests.json
(reassembled from shards) for precise claims and limits.
