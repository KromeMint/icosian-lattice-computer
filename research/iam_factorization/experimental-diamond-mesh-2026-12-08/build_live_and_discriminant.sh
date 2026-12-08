#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 dual_wedge_live_closure.cpp -o dual_wedge_live_closure -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 -DVERIFY_ROOT_DIV dual_wedge_live_closure.cpp -o dual_wedge_live_closure_checked -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 parity_live_closure_verify.cpp -o parity_live_closure_verify -pthread
c++ -O3 -march=native -std=c++17 parity_live_core_replay.cpp -o parity_live_core_replay -pthread
for f in fibonacci_discriminant_wheel fibonacci_discriminant_wheel_batched fibonacci_discriminant_shift; do
 c++ -O3 -march=native -std=c++17 "$f.cpp" -o "$f"
 c++ -O3 -march=native -std=c++17 -DCHECK_CHART -DCHECK_WHEEL "$f.cpp" -o "${f}_checked"
done
c++ -O3 -march=native -std=c++17 fibonacci_discriminant_curve.cpp -o fibonacci_discriminant_diamond
c++ -O3 -march=native -std=c++17 -DCURVE_EXACT fibonacci_discriminant_curve.cpp -o fibonacci_discriminant_curve
c++ -O3 -march=native -std=c++17 -DCURVE_EXACT -DCHECK_CHART -DCHECK_WHEEL fibonacci_discriminant_curve.cpp -o fibonacci_discriminant_curve_checked
