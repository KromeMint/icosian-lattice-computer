#!/bin/bash
# Pipelined design on silicon: verify C^15=-I still holds AND find the new fmax edge.
# Reference (expected_scan15.txt) is identical — pipelined machine computes the same values.
source /tools/Xilinx/2026.1/Vivado/settings64.sh
XSDB=$(command -v xsdb || echo /tools/Xilinx/2026.1/Vitis/bin/xsdb)
cd /tmp
BIT=/home/user/.cache/scan15_proj_p3/scan15.bit
LTX=/home/user/.cache/scan15_proj_p3/scan15.ltx

echo "### isolation removed ###"
timeout 150 "$XSDB" /tmp/bringup.tcl 2>&1 | grep -E "BRINGUP-DONE|ISO_ERR"

# ÷20 (~safe correctness point) then push toward the ~÷7 edge. VCO~450MHz.
FREQS="d10:0x01010A00 d8:0x01010800 d5:0x01010500 d4:0x01010400 d3:0x01010300"
for entry in $FREQS; do
  label="${entry%%:*}"; val="${entry##*:}"
  echo "### === $label ($val) === ###"
  CLKVAL="$val" timeout 120 "$XSDB" /tmp/setclk_env.tcl 2>&1 | grep CLKSET
  rm -f /tmp/p3_${label}.csv
  BITF="$BIT" LTXF="$LTX" CSVOUT="/tmp/p3_${label}.csv" timeout 300 vivado -mode batch -nojournal \
     -log /tmp/p3_${label}.log -source /tmp/scan15_capture.tcl > /tmp/p3_${label}.out 2>&1
  python3 /tmp/compare_silicon.py "/tmp/p3_${label}.csv" "p3_$label"
done
echo "### P3-SWEEP-DONE ###"
