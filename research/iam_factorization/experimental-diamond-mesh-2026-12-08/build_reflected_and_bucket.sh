#!/bin/sh
set -eu
cd "$(dirname "$0")"
for w in 1 2 4 6 8; do
 c++ -O3 -march=native -std=c++17 -pthread -DTANGENT_WEIGHT=$w fibonacci_tangent_lattice.cpp -o "fibonacci_tangent_w$w"
done
for w in 1 2 4; do
 c++ -O3 -march=native -std=c++17 -pthread -DTANGENT_WEIGHT=$w -DREFLECTED fibonacci_tangent_lattice.cpp -o "fibonacci_reflected_w$w"
done
c++ -O3 -march=native -std=c++17 -pthread -DTANGENT_WEIGHT=4 -DREFLECTED fibonacci_tangent_lattice.cpp -o fibonacci_reflected_extended_next
c++ -O2 -std=c++17 -pthread -DTANGENT_WEIGHT=4 -DREFLECTED -DCHECK_CHART -DCHECK_WHEEL -DAUDIT_CHARTS=4096 -fsanitize=undefined -fno-sanitize-recover=all fibonacci_tangent_lattice.cpp -o fibonacci_reflected_audit
c++ -O3 -march=native -std=c++17 dual_wedge_bucket_closure.cpp -o dual_wedge_bucket_closure -lgmpxx -lgmp -pthread
c++ -O2 -march=native -std=c++17 -DVERIFY_TILE -DVERIFY_GRAY -DVERIFY_ROOT_DIV -DVERIFY_MASK dual_wedge_bucket_closure.cpp -o dual_wedge_bucket_checked -lgmpxx -lgmp -pthread
