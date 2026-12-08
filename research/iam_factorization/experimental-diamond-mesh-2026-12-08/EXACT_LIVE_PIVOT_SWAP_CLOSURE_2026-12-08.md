# Reversible live-position parity closure and exact incidence division
2026-12-08 — continuation of EXACT_LOCAL_PARITY_BLOCK_CLOSURE_2026-12-08.md.

## 1. Carry only live selections

The previous block theorem eliminates a coordinate projection by selecting independent pivot projections, reducing all nonpivot rows by their unique pivot-subset masks, then freezing pivots. Instead of recording one choice byte for every original row in every block, maintain a permutation of the original row IDs. Its live prefix initially contains every ID.

When pivot j is selected at position i, exchange position i with the final live position and shorten the prefix. Retain the swap position i. After r pivots in this block, with live length L, pivot j occupies position L+r-1-j. All remaining rows are in positions [0,L). Record exactly L choice bytes, indexed by these positions, not the original row IDs.

To recover a dependency, start with a selected surviving zero row at its final prefix position. At each block in reverse order, XOR the choice bytes for all currently selected positions < L. Toggle the selected pivot positions L+r-1-j indicated by that mask. Then undo the r swaps in reverse order, swapping the corresponding selection bits themselves. The swap inverse restores the position-to-row correspondence before this block. Induction over the reversed blocks restores the original row-ID order exactly. The original selected rows XOR to zero; every output basis spans the full kernel as before. No lost or duplicated provenance; later frozen rows enter the earlier prefix correctly when their swaps are undone.

Choice bytes are now sum of actual live lengths rather than original row count multiplied by number of nonempty blocks. When rank grows roughly linearly this halves storage; it need not halve the total matrix memory. In particular, full parity rows and small block tables remain allocated. Byte masks and row swaps are a host implementation of the algebra, not an asserted physical-clock mapping.

## 2. Parallel independent folding and incidence order

Map columns in ascending incidence-degree processing order (stable ties) before block construction. Any permutation preserves rank and dependencies; measured work depends on fill. In a block, freeze the pivot subset table before reducing remaining rows. Give each worker a disjoint live-position interval. It writes only its own dense rows and choice bytes. Pivot table, projection lookup, and current permutation are immutable during this simultaneous operation. A barrier is required before selecting the next block. This parallelizes exactly independent reductions instead of changing the mathematical kernel.

A small persistent worker pool is used for large enough row-word workloads; small workloads execute serially. Existing sparse contraction and reverse provenance remain unchanged. The 296-bit main run used eight workers. The frozen core indicates four workers can be better for a smaller core; optimal count is empirical, not a mathematical guarantee.

## 3. First division is an incidence, not a new divisibility test

The two root offsets of Q mod p are exact. Each candidate reached at one of those offsets satisfies p|Q; the all-roots sentinel satisfies the same statement for every candidate. Distinct smaller-prime divisions leave p-divisibility intact. Thus divide exactly once at each p incidence and only test for further powers. The checked implementation explicitly asserts the first divisibility at every visited incidence. Every accepted relation still reconstructs its full signed integer valuation and verifies the square modulo N. The matched checked 128,160,192-bit runs recovered valid factors; this optimization is not separately timed from the other collector changes.

## 4. Verification and frozen comparison

Standalone parity_live_closure_verify.cpp (same independent tests as preceding block verifier): 1,600 exhaustive small matrices, 3,455 independent emitted dependencies, 200 multiword cases; rank and every dependency verified. In addition the actual frozen parity core from the preceding 256-bit run was replayed by the exact prior method and the new serial / multiworker methods. All 18 dependencies per replay were independently checked against original incidence rows. Same matrix and rank 28,185, 28,203 rows and 28,189 columns. Choice bytes exclude dense row storage.

| Method | Full s | Choice bytes | Nullity |
|---|---:|---:|---:|
| Old block-degree |7.63044|99,387,372|18|
| Live-1 |11.5231|49,716,572|18|
| Live-4 |3.95247|49,716,572|18|
| Live-8 |4.18757|49,716,572|18|

All incidence-ordered modes made exactly 23,189,985 full-vector reductions; representation and worker schedule explain the difference, not a changed kernel or matrix. Single-worker live mode regressed in this run; four workers best. Full replay includes independent parity checking. No statistical timing claim from a single run per mode.

## 5. Blind record

See BLIND_296_BIT_FACTORIZATION_CERTIFICATE_2026-12-08.md. New core 64,066 x 64,033, rank 64,030, nullity 36. 256,559,659 choice bytes, 102,897,966 reductions, block stage 22.1688 s, complete batch 26.9419 s. Exact independent factor and square-congruence checks. Main run used only N and N-derived configuration; other direct geometry experiments ran in limited concurrent single-worker probes, so this is a capability milestone rather than an isolated speed benchmark.

## 6. Complete 256-bit replay

The previous 256-bit input/config replayed after direct benchmarks: valid factor and original modular square witness. Engine 37.0962 s, wall 37.4014 s, 80,307 polynomials, 260,184 raw accepted, 31,747 closed, one dependency, zero duplicates. Core 28,255 x 28,244; rank 28,241, nullity 14. 49,897,678 live choice bytes. Sparse stage 1.12323 s, parallel block stage 2.68137 s, complete batch 3.88827 s. Previous block closure run on same N/config 36.551 s total, 10.3301 s batch. Concurrent family order changes core, and collection was ~7 s slower on the new run, so no end-to-end speed record. The closure stage improvement is corroborated separately by the exact frozen matrix comparison. Few-second total target remains unresolved.
