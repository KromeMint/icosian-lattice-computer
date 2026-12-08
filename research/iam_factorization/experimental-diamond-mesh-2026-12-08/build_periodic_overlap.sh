#!/bin/sh
set -eu
cd "$(dirname "$0")"
for f in dual_wedge_periodic dual_wedge_sparse dual_wedge_sparse_guaranteed; do
  c++ -O3 -march=native -std=c++17 "$f.cpp" -o "$f" -lgmpxx -lgmp -pthread
done
c++ -O3 -march=native -std=c++17 -DVERIFY_GRAY -DVERIFY_BLOCK -DVERIFY_TILE -DVERIFY_MASK dual_wedge_periodic.cpp -o dual_wedge_periodic_verified -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 fibonacci_overlap_join.cpp -o fibonacci_overlap_join
