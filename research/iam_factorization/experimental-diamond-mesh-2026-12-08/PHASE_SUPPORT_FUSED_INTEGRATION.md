# Phase support, quotient-first discriminant, and fused collector

Experimental branches; no production entry point altered. Build: sh build_phase_support_fused.sh. Public derivations: EXACT_BOUNDED_PHASE_SUPPORT_2026-12-08.md and EXACT_FUSED_ROOT_INCIDENT_SELECTION_2026-12-08.md.

Direct:
- discriminant_phase_wheel.hpp extends discriminant_wheel.hpp with 0..8 extra disjoint periods, absolute block phases, early exit for empty masks.
- fibonacci_phase_compatibility.cpp isolates the period change. phase_wheel_120_matched.txt contains the logged matched width-120 runs. Counters include phase-empty bounded charts and empty blocks.
- fibonacci_support_lattice.cpp applies exact conservative rational supports to the reflected domain after basis orientation selection. SUPPORT_STEPS=4,16,64 tested; select 16. Matched elapsed/rows recorded in support_matched_120.jsonl. Raw support_trimmed includes provisional orientation cuts before possible fallback; use actual row counts for comparison.
- fibonacci_centered_discriminant.cpp extends the arithmetic guard to N<2^125, s<=3e9) using determinant projection quotient-first evaluation. Guards for basis direction and affine origins, switching orientation rather than dropping candidate charts. Supports and extra periods retained. No phase data used by production traversal. CHECK_CHART / CHECK_WHEEL use GMP arbitrary precision as reference, AUDIT_OFFSET is accepted in the audit-only compile; all four 124-bit audit windows verified with UBSan.
- benchmark_centered_fresh.py fibonacci_centered 124 is the fresh fixed-seed N-only test. It uses the first Fibonacci scale satisfying qhi<s*s. Exact factors checked afterward. Result: 124 bits, 154.378 s, 235559066 phase-empty charts. No general factoring complexity claim or unbounded bit-width claim. Direct 124 milestone separate from existing 296-bit relation path.
- verify_bounded_phases_support.py independent modular construction, exact support and wide row identity tests; output recorded.

Collector:
- dual_wedge_fused_closure.cpp defers high-prime score writes into the bucket-local selection pass, extracts selected high-prime valuations while bucket is resident, before lower-prime pass. Same scores and exponents as prior engine; independent checked build and Python verifier.
- Fixed samples and full paired 256-bit benchmarks retain both original and fused branches. Split and policy depend on workload; smaller-interval case is faster with the older bucket path. No general timing claim.
- benchmark_fused_samples.py uses 8000-polynomial N-only samples with fixed previous configs; raw count differences can arise from multicore stopping order.
- Multicore samples favored fused split 65536 for larger interval; full matched replay 30.0612 s. Smaller interval retained old collector. benchmark_fused_full.py reproduces either control using its fixed config. All three exact nontrivial square witnesses and primality checks preserved.
