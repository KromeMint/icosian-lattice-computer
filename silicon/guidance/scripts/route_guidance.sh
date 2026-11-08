#!/usr/bin/env bash
# route_guidance.sh -- place-and-route orbit_engine + perturb_unit, OOC, with the gates.
# ⛔ THE GENERICS ARE NOT OPTIONAL. The 080625Z synth used -generic W=21 -generic NC=30
#    -generic FORCE_EN=1. Omitting them builds the RTL DEFAULTS (1,319 LUT) instead of the
#    recorded design (1,379 LUT), and I compared those two by accident before catching it.
# ⛔ Tcl needs {*} to expand a generics STRING into separate arguments. Without it Vivado
#    errors "Unknown option" -- loudly, which is the correct failure mode.
set -u
s=/tools/Xilinx/2026.1/Vivado/settings64.sh
if [ ! -f "$s" ]; then echo "NOT MEASURED: no $s"; exit 1; fi
set +u; source "$s"; set -u
export VIVADO_MAXTHREADS=1
R="$(cd "$(dirname "$0")/.." && pwd)"
G="$R/rtl"; export INCD="$G"
OUT="${1:-/dev/shm/route-guidance}"; mkdir -p "$OUT"; cd "$OUT"
export SRCS="$HOME/icosian-lattice-computer/rtl/golden_mul_cp.sv $HOME/Desktop/icosian-216-machine/rtl/fib_lane_shift.sv $G/orbit_engine.sv"
for fe in 1 0; do
  export GEN="-generic W=21 -generic NC=30 -generic FORCE_EN=$fe"
  RTOP=orbit_engine nice -n 15 vivado -mode batch -nojournal -notrace \
      -log "oe_fe$fe.log" -source "$R/scripts/route_guidance.tcl" | tee "oe_fe$fe.out"
  echo "rc=${PIPESTATUS[0]} orbit_engine FORCE_EN=$fe"
done
export SRCS="$G/perturb_unit.sv"; export GEN=""
RTOP=perturb_unit nice -n 15 vivado -mode batch -nojournal -notrace \
    -log pu.log -source "$R/scripts/route_guidance.tcl" | tee pu.out
echo "rc=${PIPESTATUS[0]} perturb_unit"
