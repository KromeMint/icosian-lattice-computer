# Experimental direct golden shadow navigator

Public proof: EXACT_GOLDEN_SHADOW_NAVIGATION_2026-12-08.md in the maths repository. Adds a new experimental front end alongside unchanged golden_shadow_inverse.cpp and dual_wedge_mesh_fast.cpp. No production path or prior output overwritten.

Build with sh build_golden_navigation.sh. The new front end reads N, mode:
- flat: one exact full phase chart and periodic square masks.
- phase: disjoint expanding phase bands beginning at s/1024.
- coarse: same, beginning at s/16.
- thin H FB LP [shells]: exact parabolic defect bands, shared previous graph. Initial signed [-H,H]; then disjoint signed intervals at each doubling. Defaults to one shell, 1..64 permitted. Exact guarded fixed-width arithmetic where safe and GMP fallback.
- thin_gmp: same with the row kernel forced to GMP.

Examples: ./golden_shadow_navigation 598980778785032663 coarse; ./golden_shadow_navigation 195843504504557599251376901 thin 917137637969887232 12000 32 5.

Modes preserve both integer seed coordinates and use one unimodular scale per search strip. Square moduli 64,63,5,13,11,17,19,23 equivalent to old tiles_plus. Exact sum/count oracle and chart verifier in public math repo. Private test_golden_navigation.cpp independently compares explicit sets and mask bits. test_golden_navigation_modes.py checks 120 balanced fixtures and exact fixed-width/GMP counters. All factorizations are independently verified.

Run benchmark_golden_navigation.py --kind square (first experiment), --kind holdout (distinct seed, matched old tiles & tiles_plus, flat, fine, coarse), --kind thin (initial single bound); benchmark_golden_navigation_trial.py (same holdout trial); benchmark_golden_navigation_adaptive.py (recover two wider fixed-band failures and fresh 88). The saved first square and initial thin logs predate caching, checked fixed-width fast path and projected row bound; final holdout square and adaptive thin logs use these optimizations as applicable. Defensive range checks and main guard were finalized after the holdout; these do not change the scanned sets. The previous v5 comparison on the same 88-bit fixture is golden_navigation_wide_control.jsonl.

Coarse matched median 60-bit 0.035057s vs old tiles_plus 0.143618s vs trial 0.204777s. 88-bit thin: 65.53s, zero kernel duplicates, compared with prior engine ~0.0305s total. Thus keep all experimental. No claim of improved 256+ factoring. The direct narrow phase navigation through 1024 bits is address localization, not blind factoring.
