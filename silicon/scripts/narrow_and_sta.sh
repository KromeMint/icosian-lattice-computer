#!/usr/bin/env bash
# Narrow the base-design silicon edge, then cross-check with aggressive STA.
set -u

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "$SCRIPT_DIR/../.." && pwd)
SILICON_DIR="$REPO_ROOT/silicon"
RUN_DIR="${ICOSIAN_RUN_DIR:-$REPO_ROOT/build/silicon/narrow-sta}"
VIVADO_SETTINGS="${VIVADO_SETTINGS:-/tools/Xilinx/2026.1/Vivado/settings64.sh}"
mkdir -p "$RUN_DIR"
source "$VIVADO_SETTINGS"
XSDB="${XSDB:-$(command -v xsdb || true)}"
if [[ -z "$XSDB" ]]; then XSDB=/tools/Xilinx/2026.1/Vitis/bin/xsdb; fi

BIT="${BITF:-$SILICON_DIR/bitstream/scan15.bit}"
LTX="${LTXF:-$SILICON_DIR/bitstream/scan15.ltx}"

echo "### isolation removed (once) ###"
timeout 150 "$XSDB" "$SCRIPT_DIR/bringup.tcl" 2>&1 | grep BRINGUP-DONE

echo "########## NARROW BREAK (DIV0 = 14,13,12,11; DIV1=1) ##########"
for entry in d14:0x01010E00 d13:0x01010D00 d12:0x01010C00 d11:0x01010B00; do
  label="${entry%%:*}"
  value="${entry##*:}"
  echo "### $label ($value) ###"
  CLKVAL="$value" timeout 120 "$XSDB" "$SCRIPT_DIR/setclk_env.tcl" 2>&1 | grep CLKSET
  csv="$RUN_DIR/nrw_${label}.csv"
  rm -f "$csv"
  BITF="$BIT" LTXF="$LTX" CSVOUT="$csv" timeout 300 vivado -mode batch -nojournal \
    -log "$RUN_DIR/nrw_${label}.log" -source "$SCRIPT_DIR/scan15_capture.tcl" \
    >"$RUN_DIR/nrw_${label}.out" 2>&1
  python3 "$SILICON_DIR/sim/compare_silicon.py" "$csv" "$label" || true
done

echo "########## STA CROSS-CHECK: pl_clk0 = 200 MHz (5.0 ns) ##########"
PLFREQ=200 timeout 1200 vivado -mode batch -nojournal -log "$RUN_DIR/sta.log" \
  -source "$SCRIPT_DIR/scan15_build.tcl" >"$RUN_DIR/sta.out" 2>&1
sta_rc=$?
echo "sta vivado exit=$sta_rc"
grep -E "PROG: WNS|Slack|Timing constraints|Clock.*pl_clk0|create_clock" "$RUN_DIR/sta.out" | head
awk '/PROG: WNS/ {print}' "$RUN_DIR/sta.out"
echo "### NARROW-STA-DONE outputs=$RUN_DIR ###"
exit "$sta_rc"
