#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 diamond_mesh.cpp -o diamond_mesh_v5 -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 dual_wedge_mesh_fast.cpp -o dual_wedge_mesh_compiled -lgmpxx -lgmp -pthread
c++ -O2 -std=c++17 -include cassert test_dual_wedge_mesh.cpp -o test_dual_wedge_mesh -lgmpxx -lgmp -pthread
./test_dual_wedge_mesh
