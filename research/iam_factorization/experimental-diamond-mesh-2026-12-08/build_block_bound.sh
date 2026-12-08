#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 dual_wedge_block_bound.cpp -o dual_wedge_block_bound -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 -DVERIFY_BLOCK dual_wedge_block_bound.cpp -o dual_wedge_block_verified -lgmpxx -lgmp -pthread
