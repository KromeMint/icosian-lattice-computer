# Local root phase transport and dual-scale geometric inverse

This update has two independently tested parts. Keep them distinct.

## Wide relation engine

The existing block-bound collector forms a modulus A with k local square-root sign terms. Fix term zero's sign to avoid reflected root families. Visit the 2^(k-1) remaining sign masks exactly once using g(i)=i xor (i>>1). Consecutive masks differ in exactly one coordinate. If the centered sewn root advances b'=b+Delta-h*A (h accounts for centering), then each prime l not dividing A has local root indices

    j_+ = M +(r_l-b)*A^(-1) mod l
    j_- = M +(-r_l-b)*A^(-1) mod l.

Thus both advance by -Delta*A^(-1)+h modulo l; their separation 2*r_l*A^(-1) is invariant. Cache the initial phase, the separation and the signed term increments multiplied by A^(-1). Advance by additions and modular wraps instead of recomputing both roots. Prime factors of A are singular and keep direct root computation. The quadratic coefficients, exact lifted root tests, accepted congruence checks and factor certificate remain as before. This is an engineering reuse of sign-family structure, not a new independent relation or factoring complexity.

VERIFY_GRAY checks every center b against a directly summed sign mask and every carried nonsingular root against direct recomputation. VERIFY_BLOCK checks the interval prefilter. Matched one-worker tests:

| Width | Direct block engine s | Transport s | Direct root+sieve stage s | Transport stage s |
|---:|---:|---:|---:|---:|
|128|.1458|.1302|.0184|.0114|
|160|1.1304|1.0871|.3208|.1842|
|192|4.9444|4.2525|1.9117|1.1242|

All three modes passed all three inputs; all witnesses independently verified. Gray changes order, so early-stop witnesses and counts need not match. Precomputation cost is outside the timed collection stage but within engine elapsed time; total runtime is the meaningful overall comparison. Single-run measurements, not statistical benchmarking.

Fresh 272-bit main run: 197.581 s engine, 198.197 s process wall, 8 threads, first dependency successful, zero duplicate relations. Selected public configuration via five fixed 8,000-family samples from N, not from p,q. Samples and N-only multiplier scoring are additional work; see phase_transport_272_tune.json. Prior 264-bit 289.661 s was a different input and configuration; do not attribute the whole difference to Gray recurrence. This remains conventional smooth-square relation collection with native compiled coefficients.

## Separate exact geometric solver

fibonacci_phase_join.cpp uses adjacent or other coprime Fibonacci moduli, paired unit-residue tables, disjoint CRT rectangle queries and positive product interval clipping in a kd tree. fibonacci_phase_diamond.cpp adds optional sum/difference clipping and tree splits. fibonacci_phase_single_control.cpp exhaustively tests the same smaller-factor quotient interval in the first-chart residue order. All arithmetic is exact (64-bit coordinates/128-bit products within the declared C++ bounds); charts subject to s<ceil(sqrt(N/2)), st>Q_h, coprime moduli and supported integer-size limits. The baseline geometry is the faster default; the diagonal variant reduces visited sites but adds overhead on the tested wider cases. This is not the 272-bit engine.

See public EXACT_FIBONACCI_PHASE_SEAM_INTERSECTION_2026-12-08.md, verifier, and rank audit. Private reproducer: build_phase_transport.sh then benchmark_fibonacci_phase_join.py (additional functions for wide, diamond, control tables). The phase ranking audit distinguishes uniformly spaced product-phase addresses from unique unit residues; no independent advantage from near-zero address ordering was demonstrated.

Existing benchmark binary and source files remain unchanged; all additions are experimental.
