# IAM v0.9.10-lift: independently lifted twin-carrier axes

Separate continuation of v0.9.9. The paired quaternion operator now
supports independent lifted coordinates i,j, rather than only i=j.
The ordered column-product and chirp convolution form an exact
division-free rectangular fold; width doubling queries only newly
exposed blocks. See [proofs](PROOFS.md) and [results](RESULTS.md).

Run the frozen solver with Python 3 and system libgmp:
`python rectangle.py N --lift-width 256 --max-width 64`.
`python verify_rectangle.py` verifies folds against direct evaluation.
`python benchmark.py small` replays the committed manifests; `wide`
runs the 120s wide protocol. `generate_lift.py` was executed in the
local research layout beside iam-factorization-v0_9_9-twin; adapt
that sibling path if regenerating from this repository. Tests with
truth use SymPy; solver does not use it. Provenance source hashes
are in preregistration.sha256. The cached solver is a distinct
post-run optimization, not silently substituted into frozen results.

No prior builds modified. Full algebraic witness audit and raw
benchmarks are included. UNKNOWN/TIME_LIMIT are not prime proofs.

The two combined small JSON files are stored as eight ordered shards
each in GitHub to keep individual raw payloads manageable. Run
`python reassemble.py` to recreate the byte-identical fresh.json and
replay.json before audit.py, audit_nonreturns.py or audit_cached.py.
The expected combined hashes are in raw_hashes.json.
