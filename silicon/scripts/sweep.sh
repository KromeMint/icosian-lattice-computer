#!/bin/bash
# Silicon functional fmax sweep. For each pl_clk0 frequency: set clock, reprogram
# (re-runs the FSM), capture the ILA, compare to the sim reference. Highest PASS = fmax.
# VCO(IOPLL) = 2000 MHz; pl_clk0 = 2000/(DIV0*DIV1). regval = CLKACT|DIV1<<16|DIV0<<8.
source /tools/Xilinx/2026.1/Vivado/settings64.sh
XSDB=$(command -v xsdb || echo /tools/Xilinx/2026.1/Vitis/bin/xsdb)
cd /tmp

echo "### ensure PS-PL isolation removed (once) ###"
timeout 150 "$XSDB" /tmp/bringup.tcl 2>&1 | grep -E "RUN |ISO_ERR|RST_ERR|BRINGUP-DONE"

# label:regval  (ascending frequency)
FREQS="25MHz:0x01022800 33MHz:0x01021E00 40MHz:0x01013200 50MHz:0x01012800 67MHz:0x01011E00 100MHz:0x01011400"

for entry in $FREQS; do
  label="${entry%%:*}"; val="${entry##*:}"
  echo "### === $label ($val) === ###"
  CLKVAL="$val" timeout 120 "$XSDB" /tmp/setclk_env.tcl 2>&1 | grep -E "CLKSET"
  CSVOUT="/tmp/sweep_${label}.csv" timeout 300 vivado -mode batch -nojournal \
     -log /tmp/sweep_${label}.log -source /tmp/scan15_capture.tcl > /tmp/sweep_${label}.out 2>&1
  # NO-ILA means dbg_hub died at this clock (observability lost) vs a value FAIL
  if grep -q "NO-ILA" /tmp/sweep_${label}.out; then
    echo "FREQ_RESULT $label VERDICT=NO-ILA (dbg_hub not detected at this clock)"
  else
    python3 /tmp/compare_silicon.py "/tmp/sweep_${label}.csv" "$label"
  fi
done
echo "### SWEEP-DONE ###"
