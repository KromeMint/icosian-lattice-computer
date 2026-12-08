# Exact projected parity block closure with reversible local choices
2026-12-08 — continuation of EXACT_PERIODIC_PHASE_PARITY_FOLDS_2026-12-08.md.

## Local closure theorem

Let R be a finite list of parity rows over GF(2). For a coordinate block J, let pi_J project onto those coordinates. Choose a subset P of rows whose projections are a basis of the image of pi_J on span(R). The projection of each other row r has a unique coefficient vector c(r) over this basis:

    pi_J(r) = XOR_i c_i(r) pi_J(P_i).

Replace r by r' = r XOR_i c_i(r) P_i, and freeze the pivot rows. Each r' has zero projection on J. For any combination of original rows with zero total projection, the pivot selection coefficients are uniquely forced by the remaining selection bits x_r:

    x_(P_i) = XOR_r x_r c_i(r).

Consequently the kernel of the original rows is in exact bijection with the kernel of the remaining rows projected onto the complement of J. Rank decomposes as rank(R) = |P| + rank(R'). This is an exact local elimination, not an approximation or new independent information. Arbitrary overlap is handled by XOR, not by counting paths. Coordinate blocks can be reordered without changing rank or nullspace. The proof does not require a mapping to physical pentlet clocks; such a mapping has not been demonstrated.

Repeat on disjoint coordinate blocks. Any leftover row is zero; its original dependency is recovered by reversing block order and XORing the coefficients recorded for selected remaining rows into the corresponding pivots. The surviving rows give a basis of the entire row dependency space. Identical basis vectors need not be returned by different pivot selections or coordinate orders.

## Implementation

A block contains up to eight coordinates. Enumerate up to 256 pivot subset sums, indexed by their distinct block projections. A surviving row requires one full-vector XOR of the corresponding table entry, regardless of its number of selected pivots. Retain a byte-sized exact local coefficient mask per stable row ID per nonempty block. Reverse the masks only on recovery. No dense selection-vector updates are performed during the forward pass. This implementation's mask log does NOT necessarily consume less capacity than a conventional dense selection matrix; its advantage is the one-time write and local table reuse. In the 288-bit run the log occupied 333,316,809 bytes. The full data matrix and lookup table also require memory. A future compact log could retain only live rows.

Standalone C++ header and verifier: parity_block_closure.hpp and parity_block_closure_verify.cpp. Compile C++17 with assertions enabled. 1,600 exhaustive small random matrix tests checked complete kernel-set equality (3,455 independent dependency vectors). 200 multiword matrices checked independent scalar rank, the parity of every returned dependency, independent emitted vectors and full nullity. All passed. Matched 128-, 160-, 192-bit integration fixtures also recovered exact factors. Sparse contraction and original modular square witness checks are unchanged.

## Controlled frozen-matrix comparison

The complete 256-bit N-only replay used the previously tested fixture and config (1,800000,262144,24,2500000,1,4,8). Previous sparse-guaranteed engine: 57.7835 s, wall 58.109 s, batch 27.7849 s. New engine: 36.551 s, wall 36.8276 s, batch 10.3301 s, successful single matrix solve with one dependency examined. The concurrent collector selected a slightly different prefix; these full-run timings are not an isolated closure comparison. Historical original compiled 136.279 s used a different halfinterval.

Freeze the new core after sparse filtering: 28,203 rows, 28,189 columns, 1,529,041 nonzero incidences. Use the same matrix for three complete nullspace-basis replays; all reported dependencies independently checked by XOR of original core rows:

| Method | Nullity | Total s |
|---|---:|---:|
| Individual-pivot dense selection tracking | 18 | 25.0083 |
| Projected 8-coordinate block closure | 18 | 10.0382 |
| Block closure in ascending incidence-degree processing order | 18 | 7.42474 |

Last mode is a frozen-core experiment, not yet an end-to-end run. The matrix starting rank is 28,185. Reductions fell from 35,652,295 to 23,189,985 with degree order. The block times excluding recovery were 8.48015 and 5.59238 s. No runtime scaling law follows from these finite measurements. Source and checksummed lossless snapshot belong to private compute repo.

## Wider recovery

The N-only 288-bit experiment used this blockwise closure after exact large-prime cycles and sparse contraction. See BLIND_288_BIT_FACTORIZATION_CERTIFICATE_2026-12-08.md. This remains the relation-collection path (not the independent same-chart inverse). Most of its time is now relation collection. Capability and speed are benchmarked separately.
