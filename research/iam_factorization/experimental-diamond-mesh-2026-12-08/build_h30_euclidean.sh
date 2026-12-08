#!/bin/sh
set -eu
cd "$(dirname "$0")"
cxx='g++ -std=c++17 -O3 -Wall -Wextra'
src=h30_golden_euclidean_closure.cpp
for mode in euclidean binary audit probe; do
  flags=''; [ "$mode" = binary ] && flags='-DBINARY_ONLY'; [ "$mode" = audit ] && flags='-DCHECK_CHAIN'; [ "$mode" = probe ] && flags='-DPOSTHOC_PROBE'
  $cxx -DCLOCK_PERIOD=2310 $flags "$src" -lgmpxx -lgmp -o "h30_golden_$mode"
done
for period in 2310 30030; do
  for k in 1 2; do $cxx -DCLOCK_PERIOD="$period" -DPOWER_LIFT="$k" "$src" -lgmpxx -lgmp -o "h30_lift_${period}_$k"; done
done
$cxx -DCLOCK_PERIOD=210 -DPOWER_LIFT=1 "$src" -lgmpxx -lgmp -o h30_poly_linear
$cxx -DCLOCK_PERIOD=210 -DPOWER_LIFT=2 "$src" -lgmpxx -lgmp -o h30_poly_square
$cxx -DCLOCK_PERIOD=210 -DPOWER_LIFT=2 -DLIFT_SHIFT=1 "$src" -lgmpxx -lgmp -o h30_poly_shifted
$cxx -DCLOCK_PERIOD=210 -DDEDUP_CURVES "$src" -lgmpxx -lgmp -o h30_curve_quotient
