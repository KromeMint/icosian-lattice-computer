#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -std=c++17 diamond_mesh_v1.cpp -o diamond_mesh -lgmpxx -lgmp
c++ -O3 -march=native -std=c++17 diamond_mesh_v2.cpp -o diamond_mesh_v2 -lgmpxx -lgmp
c++ -O3 -march=native -std=c++17 diamond_mesh_v3.cpp -o diamond_mesh_v3 -lgmpxx -lgmp
c++ -O3 -march=native -std=c++17 diamond_mesh_v4.cpp -o diamond_mesh_v4 -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 diamond_mesh.cpp -o diamond_mesh_v5 -lgmpxx -lgmp -pthread
