#!/usr/bin/env bash
# Qmul-boundary pipelined design: verify C^15=-I and locate the functional edge.
set -u

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "$SCRIPT_DIR/../.." && pwd)
SILICON_DIR="$REPO_ROOT/silicon"
RUN_DIR="${ICOSIAN_RUN_DIR:-$REPO_ROOT/build/silicon/pipe-sweep}"
VIVADO_SETTINGS="${VIVADO_SETTINGS:-/tools/Xilinx/2026.1/Vivado/settings64.sh}"
mkdir -p "$RUN_DIR"
source "$VIVADO_SETTINGS"
XSDB="${XSDB:-$(command -v xsdb || true)}"
if [[ -z "$XSDB" ]]; then XSDB=/tools/Xilinx/2026.1/Vitis/bin/xsdb; fi

BIT="${BITF:-$SILICON_DIR/bitstream/scan15_pipelined.bit}"
LTX="${LTXF:-$SILICON_DIR/bitstream/scan15_pipelined.ltx}"

echo "### isolation removed ###"
timeout 150 "$XSDB" "$SCRIPT_DIR/bringup.tcl" 2>&1 | grep -E "BRINGUP-DONE|ISO_ERR"

FREQS="d20:0x01011400 d10:0x01010A00 d8:0x01010800 d7:0x01010700 d6:0x01010600 d5:0x01010500"
for entry in $FREQS; do
  label="${entry%%:*}"
  value="${entry##*:}"
  echo "### === $label ($value) === ###"
  CLKVAL="$value" timeout 120 "$XSDB" "$SCRIPT_DIR/setclk_env.tcl" 2>&1 | grep CLKSET
  csv="$RUN_DIR/pipe_${label}.csv"
  rm -f "$csv"
  BITF="$BIT" LTXF="$LTX" CSVOUT="$csv" timeout 300 vivado -mode batch -nojournal \
    -log "$RUN_DIR/pipe_${label}.log" -source "$SCRIPT_DIR/scan15_capture.tcl" \
    >"$RUN_DIR/pipe_${label}.out" 2>&1
  python3 "$SILICON_DIR/sim/compare_silicon.py" "$csv" "pipe_$label" || true
done
echo "### PIPE-SWEEP-DONE outputs=$RUN_DIR ###"
