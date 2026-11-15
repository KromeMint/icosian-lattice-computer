#!/usr/bin/env bash
# Drives tb_golden_interferometer: the positive control FIRST, then the
# planted perturbation, then the footprint-vs-ticks sweep.
#
# PREDICTION, recorded before the run (prose, not inside a print statement):
#   golden_machine_const is IN-PLACE and its own comment says "C(q_i) depends
#   only on q_i". So the packet view has NO inter-node coupling, and a
#   single-node injection must give EXACTLY 1 differing node at every tick
#   count -- the residual footprint must not grow. If it grows, my reading of
#   in-place is wrong. If it is 0, the injection never landed.
#
# ⛔ Saved as a file, not run inline. Fourth time of asking.
# HAILO 040104Z NOV 26
set -u
cd "$(dirname "$0")" || exit 1
B=od_ifm/sim_ifm
[ -x "$B" ] || { echo "NOT MEASURED: $B absent"; exit 1; }

echo "=== POSITIVE CONTROL: clean vs clean (en=0). diff_any MUST be 0, or"
echo "    every later zero is a ritual. 10 ticks."
./$B +en=0 +node=37 +tick=0 +nscans=10

echo
echo "=== PLANTED PERTURBATION: en=1, node 37, tick 0, 10 ticks."
echo "    diff_any MUST be 1, or the comparator cannot report dirty."
./$B +en=1 +node=37 +tick=0 +nscans=10

echo
echo "=== FOOTPRINT vs TICKS: inject at node 37 on tick 0, vary nscans ==="
printf '%8s %8s %10s %10s %10s %10s %8s\n' \
  nscans fired cycles diff_any diff_nodes diff_words first_node
for n in 1 2 3 5 10 15 20 30; do
  o=$(./$B +en=1 +node=37 +tick=0 +nscans=$n)
  g() { echo "$o" | awk -v k="$1" '$1==k{print $2}'; }
  printf '%8s %8s %10s %10s %10s %10s %8s\n' \
    "$n" "$(g inj_fired)" "$(g cycles_to_done)" "$(g diff_any)" \
    "$(g diff_nodes)" "$(g diff_words)" "$(g first_node)"
done

echo
echo "=== NEGATIVE CONTROL ON THE NODE FIELD: perturb node 3 instead."
echo "    first_node must follow the injection, not stay at 37."
./$B +en=1 +node=3 +tick=0 +nscans=10 | command grep -E "first_node|diff_nodes"
