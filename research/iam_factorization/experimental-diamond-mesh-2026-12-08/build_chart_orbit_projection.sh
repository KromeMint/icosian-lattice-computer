#!/bin/sh
set -eu
cd "$(dirname "$0")"
CXX=${CXX:-c++}
FLAGS="-std=c++17 -O3 -march=native -pthread -DREFLECTED -DEXTRA_LANES=6 -DSUPPORT_CLIP"
AUDIT="-std=c++17 -O2 -pthread -DREFLECTED -DEXTRA_LANES=6 -DSUPPORT_CLIP -DCHECK_CHART -DCHECK_WHEEL -fsanitize=undefined -fno-sanitize-recover=all"
$CXX $FLAGS fibonacci_centered_discriminant.cpp -o fibonacci_centered
$CXX $FLAGS fibonacci_orbit_transport.cpp -o fibonacci_orbit_control
$CXX $FLAGS -DORBIT_TRANSPORT fibonacci_orbit_transport.cpp -o fibonacci_orbit_transport
$CXX $FLAGS -DORBIT_TRANSPORT -DPROJECT_ORBITS fibonacci_orbit_projection.cpp -o fibonacci_orbit_projection
$CXX $FLAGS -DUSE_CACHE fibonacci_cached_transport.cpp -o fibonacci_cached_transport
$CXX $FLAGS fibonacci_lazy_projection.cpp -o fibonacci_lazy_projection
$CXX $FLAGS -DUSE_CACHE fibonacci_lazy_projection.cpp -o fibonacci_lazy_project_cache
$CXX $FLAGS -DFAST_ORIENTATION -DFAST_RESIDUE fibonacci_lazy_projection.cpp -o fibonacci_lazy_fast
$CXX $FLAGS fibonacci_direction_projection.cpp -o fibonacci_direction_projection
$CXX $FLAGS -DDIRECTION_RINGS=16 -DSHORTEST_ONLY fibonacci_direction_projection.cpp -o fibonacci_direction_shells
$CXX $AUDIT -DORBIT_TRANSPORT -DAUDIT_CHARTS=4096 fibonacci_orbit_transport.cpp -o fibonacci_orbit_audit -lgmpxx -lgmp
$CXX $AUDIT -DORBIT_TRANSPORT -DPROJECT_ORBITS -DAUDIT_CHARTS=512 fibonacci_orbit_projection.cpp -o fibonacci_orbit_projection_audit -lgmpxx -lgmp
$CXX $AUDIT -DUSE_CACHE -DCACHE_LOG=16 -DAUDIT_CHARTS=4096 fibonacci_cached_transport.cpp -o fibonacci_cached_audit -lgmpxx -lgmp
$CXX $AUDIT -DUSE_CACHE -DCACHE_LOG=16 -DAUDIT_CHARTS=4096 fibonacci_lazy_projection.cpp -o fibonacci_lazy_project_audit -lgmpxx -lgmp
$CXX $AUDIT -DFAST_ORIENTATION -DFAST_RESIDUE -DAUDIT_CHARTS=4096 fibonacci_lazy_projection.cpp -o fibonacci_lazy_fast_audit -lgmpxx -lgmp
$CXX $AUDIT -DCHECK_DIRECTION -DAUDIT_DIRECTIONS=4096 fibonacci_direction_projection.cpp -o fibonacci_direction_audit
$CXX $AUDIT -DCHECK_DIRECTION -DAUDIT_DIRECTIONS=4096 -DDIRECTION_RINGS=16 -DSHORTEST_ONLY fibonacci_direction_projection.cpp -o fibonacci_direction_shell_audit
$CXX $FLAGS -DAUDIT_CHARTS=1000000 fibonacci_orbit_transport.cpp -o orbit_control_fixed
$CXX $FLAGS -DAUDIT_CHARTS=1000000 fibonacci_lazy_projection.cpp -o lazy_projection_fixed
$CXX $FLAGS -DAUDIT_CHARTS=1000000 -DFAST_ORIENTATION -DFAST_RESIDUE fibonacci_lazy_projection.cpp -o lazy_fast_fixed
