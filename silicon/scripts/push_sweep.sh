#!/usr/bin/env bash
# Push the base design past its functional edge. A FAIL is a measured data point,
# so comparisons do not stop the sweep.
set -u

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "$SCRIPT_DIR/../.." && pwd)
SILICON_DIR="$REPO_ROOT/silicon"
RUN_DIR="${ICOSIAN_RUN_DIR:-$REPO_ROOT/build/silicon/base-push}"
VIVADO_SETTINGS="${VIVADO_SETTINGS:-/tools/Xilinx/2026.1/Vivado/settings64.sh}"
mkdir -p "$RUN_DIR"
source "$VIVADO_SETTINGS"
XSDB="${XSDB:-$(command -v xsdb || true)}"
if [[ -z "$XSDB" ]]; then XSDB=/tools/Xilinx/2026.1/Vitis/bin/xsdb; fi

BIT="${BITF:-$SILICON_DIR/bitstream/scan15.bit}"
LTX="${LTXF:-$SILICON_DIR/bitstream/scan15.ltx}"

echo "### isolation removed (once) ###"
timeout 150 "$XSDB" "$SCRIPT_DIR/bringup.tcl" 2>&1 |
  grep -E "BRINGUP-DONE|ISO_ERR|RST_ERR"

FREQS="d15:0x01010F00 d10:0x01010A00 d7:0x01010700 d5:0x01010500 d3:0x01010300 d2:0x01010200"
for entry in $FREQS; do
  label="${entry%%:*}"
  value="${entry##*:}"
  echo "### === $label (regval $value, pl_clk0=VCO/${label#d}) === ###"
  CLKVAL="$value" timeout 120 "$XSDB" "$SCRIPT_DIR/setclk_env.tcl" 2>&1 | grep CLKSET
  csv="$RUN_DIR/push_${label}.csv"
  rm -f "$csv"
  BITF="$BIT" LTXF="$LTX" CSVOUT="$csv" timeout 300 vivado -mode batch -nojournal \
    -log "$RUN_DIR/push_${label}.log" -source "$SCRIPT_DIR/scan15_capture.tcl" \
    >"$RUN_DIR/push_${label}.out" 2>&1
  python3 "$SILICON_DIR/sim/compare_silicon.py" "$csv" "$label" || true
done
echo "### PUSH-DONE outputs=$RUN_DIR ###"
