#!/bin/sh
set -eu
cd "$(dirname "$0")"
c++ -O3 -march=native -std=c++17 dual_wedge_block_closure.cpp -o dual_wedge_block_closure -lgmpxx -lgmp -pthread
c++ -O3 -march=native -std=c++17 parity_block_closure_verify.cpp -o parity_block_closure_verify
c++ -O3 -march=native -std=c++17 parity_core_replay.cpp -o parity_core_replay
c++ -O3 -march=native -std=c++17 fibonacci_square_lift.cpp -o fibonacci_square_lift
c++ -O3 -march=native -std=c++17 -DCHECK_STRING fibonacci_square_lift.cpp -o fibonacci_square_lift_checked
c++ -O3 -march=native -std=c++17 fibonacci_square_lift_scaled.cpp -o fibonacci_square_lift_scaled
