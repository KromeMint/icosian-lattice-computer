# Experimental nonredundant dual Fibonacci integration

This is a side-by-side experiment. The prior `diamond_mesh.cpp` and production entry points remain unchanged. Build `dual_wedge_mesh_fast.cpp` with C++17, GMP and pthread; see `build_dual_wedge.sh`. It shares the prior high-prime-first parity and residual-prime graph.

CLI arguments retain the original N, multiplier, factor-base bound, half-interval, residual-scale, max-polynomials, two-residual enable, method, worker count. Methods:

- 0: existing square-A method, guarded by exact deduplication;
- 1: existing smooth-A method, guarded by exact deduplication (ablation);
- 2: dual consecutive-Fibonacci wedge family generator, unified all-prime base;
- 3: mixed mode, approximately one wedge family per eight ordinary families, shared all-prime base and closure graph;
- 4: ordinary smooth-A parameter/CRT selection, exact dual rectangle coefficient compiler, original restricted base, shared exact dedup guard. No duplicated generator.

The guard compares complete signed squarefree kernels (including residual endpoints) and compares cross-multiplied modular square roots on exact kernel matches. The 64-bit XOR hash is only an accelerator: exact kernel equality is required. Unit-equal/up-to-sign roots are dropped, distinct orientations can factor immediately, and exceptional nonunit cases first test gcd and otherwise retain the row. Family keys collapse identical finite-polynomial windows up to reflection; no unsupported rejection of partial overlaps. Exact tests in `test_dual_wedge_mesh.cpp` cover this behavior and the transported coefficient formula.

The baseline executable remains unchanged (`diamond_mesh_v5` from `diamond_mesh.cpp`). `benchmark_dual_wedge.py` reproduces synthetic balanced random inputs from a fixed seed, supplies only N and public schedules to solvers, and validates the factor/witness against independent fixtures. Use `--widths 96 128 160 192 224 256 --modes old compiled --limit 420` to reproduce the compiled comparison. `--modes old dedup dual hybrid` tests the separate-generator ablations. The logs are historical observed timings, not guarantees. Modes 2/3 had useful redundancy reduction but lower relation yield per family at high width; keep them experimental, not default. Mode 4 is a representation/compiler integration, not a claim that a new generator has beaten the baseline.

The public mathematical proof is `EXACT_DUAL_FIBONACCI_NONREDUNDANT_RELATIONS_2026-12-08.md` in the maths repository. This internal source copy retains the existing optimized collector and does not change any production route or make private source public.

## Matched benchmark summary

All fresh balanced 96,128,160,192,224,256-bit cases factored with both the unchanged engine and compiled route. The 256-bit pair was 282018420312053348060662391622770767721 and 323176767294807918780492388808444042567. Wall 132.878s unchanged vs 136.667s compiled; 258653 and 258562 raw relations respectively; zero compiled duplicates. The pure wedge route exhausted its 30000-family allocation at 192 bits; the mixed route recovered 224 bits but took 18.167s vs 8.143s baseline. The earlier pure native ablation logs used the initial implementation, reconstructible via `dual_wedge_initial.diff` applied to the final file; fast ablation and compiled logs precede the last defensive nonunit check and repeated-constant caching cleanup. This does not affect the fixture outcomes, because accepted relations on these balanced fixtures have all prime factors smaller than either prime of N. Do not claim matched speedups from small wall-time variations. The raw logs contain N, factor, exact modular witness, configuration and counters. Build remains experimental, no production default modified.
