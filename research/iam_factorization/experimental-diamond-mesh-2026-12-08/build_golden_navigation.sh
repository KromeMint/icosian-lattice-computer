#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 golden_shadow_navigation.cpp -o golden_shadow_navigation -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 golden_shadow_inverse.cpp -o golden_shadow_inverse
c++ -O2 -std=c++17 test_golden_navigation.cpp -o test_golden_navigation -lgmpxx -lgmp -pthread
./test_golden_navigation
