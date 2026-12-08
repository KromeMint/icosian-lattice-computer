# Exact scaled integer block bound for the dual wedge collector

Source: dual_wedge_block_bound.cpp, separately derived from dual_wedge_mesh_fast.cpp. Existing collector and benchmark binary unchanged. Build with build_block_bound.sh.

This is a geometric work-selection optimization, not a new factoring method. The accepted relation and dependency certificates are unchanged.

For a quadratic Q(x)=A*x^2+B*x+C, A>0 and |x|<=M, choose D=2^shift so each absolute coefficient contribution is bounded by 2^56 D (using coefficient and radius bit lengths). Let a=floor(A/D), b=floor(B/D), c=floor(C/D). The integer quadratic q(x)=a*x^2+b*x+c has

    |Q(x)/D - q(x)| <= M^2+M+1.

For a block of contiguous integer x, its minimum is at an endpoint or one of the two lattice points neighboring -b/(2a) (when a>0); its maximum is at an endpoint. A valid lower bound on |Q|/D is max(0,min(q)-err,-max(q)-err). When the q-range crosses zero or the uncertainty straddles zero, use zero, never reject from that block. This is exact integer interval geometry, and is a conservative lower bound rather than a numerical root guess.

The prefilter extends err by 4096 scaled units to conservatively cover the old finite binary64 polynomial evaluation at this scale (all measured widths within the normal finite range). It uses only floor(log2(lower)) + shift, not a fractional logarithm. If the candidate sieve score is below the resulting integer cutoff, the original score/log test would reject it too. Otherwise run the original test. All accepted rows still undergo independent exact division and congruence certification. This prefilter does not improve the smoothness probability or remove the old heuristic work selection.

VERIFY_BLOCK mode evaluates the old test even at every prefilter-rejected site and aborts if it would have passed. In matched single-thread blind tests on three fresh balanced semiprimes, all three modes (old, verified block, release block) had identical polynomial, candidate, raw relation, closure, duplicate, dependency counts and identical factor witnesses. See block_bound_bench.jsonl.

| Width | Old wall s | New wall s | Old selection cpu s | New selection cpu s |
|---|---:|---:|---:|---:|
|128|0.474|0.343|0.0944|0.0498|
|160|3.751|3.160|0.8720|0.4658|
|192|14.832|13.425|2.7133|1.6793|

Single-run elapsed times, not independent performance distributions. A separate larger-width test was running concurrently; therefore elapsed and CPU stage figures are indicative rather than a clean hardware-isolated benchmark. New source is experimental, not merged into old benchmark binary. No larger blind factoring ceiling is claimed from this filter experiment alone.
