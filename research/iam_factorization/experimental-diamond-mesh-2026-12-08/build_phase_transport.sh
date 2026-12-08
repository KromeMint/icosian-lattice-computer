#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 dual_wedge_phase_transport.cpp -o dual_wedge_phase_transport -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 -DVERIFY_GRAY -DVERIFY_BLOCK dual_wedge_phase_transport.cpp -o dual_wedge_phase_verified -lgmpxx -lgmp -pthread
for f in fibonacci_phase_join fibonacci_phase_diamond fibonacci_phase_single_control; do
  c++ -O3 -march=native -std=c++17 "$f.cpp" -o "$f"
done
