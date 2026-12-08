#!/bin/sh
set -eu
cd "$(dirname "$0")"
CXX=${CXX:-c++}
$CXX -std=c++17 -O3 -march=native -pthread -DEXTRA_LANES=6 fibonacci_direction_wider.cpp -o fibonacci_direction_wider -lgmpxx -lgmp
$CXX -std=c++17 -O3 -march=native -pthread -DEXTRA_LANES=6 -DREVERSE_Y fibonacci_direction_wider.cpp -o fibonacci_direction_wider_reverse -lgmpxx -lgmp
$CXX -std=c++17 -O2 -pthread -DEXTRA_LANES=6 -DCHECK_DIRECTION -DAUDIT_DIRECTIONS=128 -fsanitize=undefined -fno-sanitize-recover=all fibonacci_direction_wider.cpp -o fibonacci_direction_wider_offset_audit -lgmpxx -lgmp
$CXX -std=c++17 -O2 -pthread -DEXTRA_LANES=6 -DCHECK_DIRECTION -DAUDIT_DIRECTIONS=1 -fsanitize=undefined -fno-sanitize-recover=all fibonacci_direction_wider.cpp -o fibonacci_direction_wider_postcheck -lgmpxx -lgmp
$CXX -std=c++17 -O3 -march=native prime_curve_fixed_walk.cpp -o prime_curve_fixed_walk -lgmpxx -lgmp
$CXX -std=c++17 -O3 -march=native -DBOUNDED_WALK prime_curve_fixed_walk.cpp -o prime_curve_bounded_walk -lgmpxx -lgmp
$CXX -std=c++17 -O2 -DCHECK_WALK -fsanitize=undefined -fno-sanitize-recover=all prime_curve_fixed_walk.cpp -o prime_curve_fixed_walk_audit -lgmpxx -lgmp
