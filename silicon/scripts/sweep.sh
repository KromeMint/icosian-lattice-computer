#!/usr/bin/env bash
# Base-design silicon functional sweep. Outputs are written below build/ unless
# ICOSIAN_RUN_DIR is supplied; all inputs default to files in this repository.
set -u

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd -- "$SCRIPT_DIR/../.." && pwd)
SILICON_DIR="$REPO_ROOT/silicon"
RUN_DIR="${ICOSIAN_RUN_DIR:-$REPO_ROOT/build/silicon/base-sweep}"
VIVADO_SETTINGS="${VIVADO_SETTINGS:-/tools/Xilinx/2026.1/Vivado/settings64.sh}"
mkdir -p "$RUN_DIR"
source "$VIVADO_SETTINGS"
XSDB="${XSDB:-$(command -v xsdb || true)}"
if [[ -z "$XSDB" ]]; then XSDB=/tools/Xilinx/2026.1/Vitis/bin/xsdb; fi

BIT="${BITF:-$SILICON_DIR/bitstream/scan15.bit}"
LTX="${LTXF:-$SILICON_DIR/bitstream/scan15.ltx}"

echo "### ensure PS-PL isolation removed (once) ###"
timeout 150 "$XSDB" "$SCRIPT_DIR/bringup.tcl" 2>&1 |
  grep -E "RUN |ISO_ERR|RST_ERR|BRINGUP-DONE"

# label:regval, ascending frequency for the measured board configuration.
FREQS="25MHz:0x01022800 33MHz:0x01021E00 40MHz:0x01013200 50MHz:0x01012800 67MHz:0x01011E00 100MHz:0x01011400"
for entry in $FREQS; do
  label="${entry%%:*}"
  value="${entry##*:}"
  echo "### === $label ($value) === ###"
  CLKVAL="$value" timeout 120 "$XSDB" "$SCRIPT_DIR/setclk_env.tcl" 2>&1 | grep CLKSET
  csv="$RUN_DIR/sweep_${label}.csv"
  out="$RUN_DIR/sweep_${label}.out"
  rm -f "$csv"
  BITF="$BIT" LTXF="$LTX" CSVOUT="$csv" timeout 300 vivado -mode batch -nojournal \
    -log "$RUN_DIR/sweep_${label}.log" -source "$SCRIPT_DIR/scan15_capture.tcl" >"$out" 2>&1
  if grep -q "NO-ILA" "$out"; then
    echo "FREQ_RESULT $label VERDICT=NO-ILA (dbg_hub not detected at this clock)"
  else
    python3 "$SILICON_DIR/sim/compare_silicon.py" "$csv" "$label" || true
  fi
done
echo "### SWEEP-DONE outputs=$RUN_DIR ###"
