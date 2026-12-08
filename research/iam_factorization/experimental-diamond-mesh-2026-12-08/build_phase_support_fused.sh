#!/bin/sh
set -eu
cd "$(dirname "$0")"
for n in 0 2 4 6 8; do
 c++ -O3 -march=native -pthread -DREFLECTED -DEXTRA_LANES=$n fibonacci_phase_compatibility.cpp -o phase_wheel_$n
done
for n in 4 16 64; do
 c++ -O3 -march=native -pthread -DREFLECTED -DEXTRA_LANES=6 -DSUPPORT_CLIP -DSUPPORT_STEPS=$n fibonacci_support_lattice.cpp -o support_$n
done
c++ -O3 -march=native -pthread -DREFLECTED -DEXTRA_LANES=6 -DSUPPORT_CLIP -DSUPPORT_STEPS=16 fibonacci_centered_discriminant.cpp -o fibonacci_centered
c++ -O2 -pthread -DREFLECTED -DEXTRA_LANES=6 -DSUPPORT_CLIP -DSUPPORT_STEPS=16 -DCHECK_CHART -DCHECK_WHEEL -DAUDIT_CHARTS=4096 -fsanitize=undefined -fno-sanitize-recover=all fibonacci_centered_discriminant.cpp -o fibonacci_centered_audit -lgmpxx -lgmp
for n in 8192 16384 32768 65536; do
 c++ -O3 -march=native -std=c++17 -DBUCKET_PRIME=$n dual_wedge_fused_closure.cpp -o fused_$n -lgmpxx -lgmp -pthread
done
c++ -O2 -march=native -std=c++17 -DVERIFY_TILE -DVERIFY_GRAY -DVERIFY_ROOT_DIV -DVERIFY_MASK -DVERIFY_BLOCK dual_wedge_fused_closure.cpp -o fused_checked -lgmpxx -lgmp -pthread
