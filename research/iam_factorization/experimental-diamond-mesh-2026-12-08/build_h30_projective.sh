#!/bin/sh
set -eu
cd "$(dirname "$0")"
for period in 30 210 2310; do
  g++ -std=c++17 -O3 -Wall -Wextra -DCLOCK_PERIOD="$period" h30_projective_closure.cpp -lgmpxx -lgmp -o "h30_projective_closure_$period"
done
cp h30_projective_closure_30 h30_projective_closure
g++ -std=c++17 -O3 -Wall -Wextra h30_dual_fib_closure.cpp -lgmpxx -lgmp -o h30_dual_fib_closure
