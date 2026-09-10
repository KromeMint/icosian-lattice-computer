#!/bin/bash
# Pipelined design on silicon: verify C^15=-I still holds AND find the new fmax edge.
# Reference (expected_scan15.txt) is identical — pipelined machine computes the same values.
source /tools/Xilinx/2026.1/Vivado/settings64.sh
XSDB=$(command -v xsdb || echo /tools/Xilinx/2026.1/Vitis/bin/xsdb)
cd /tmp
BIT=/home/user/.cache/scan15_proj_p/scan15.bit
LTX=/home/user/.cache/scan15_proj_p/scan15.ltx

echo "### isolation removed ###"
timeout 150 "$XSDB" /tmp/bringup.tcl 2>&1 | grep -E "BRINGUP-DONE|ISO_ERR"

# ÷20 (~safe correctness point) then push toward the ~÷7 edge. VCO~450MHz.
FREQS="d20:0x01011400 d10:0x01010A00 d8:0x01010800 d7:0x01010700 d6:0x01010600 d5:0x01010500"
for entry in $FREQS; do
  label="${entry%%:*}"; val="${entry##*:}"
  echo "### === $label ($val) === ###"
  CLKVAL="$val" timeout 120 "$XSDB" /tmp/setclk_env.tcl 2>&1 | grep CLKSET
  rm -f /tmp/pipe_${label}.csv
  BITF="$BIT" LTXF="$LTX" CSVOUT="/tmp/pipe_${label}.csv" timeout 300 vivado -mode batch -nojournal \
     -log /tmp/pipe_${label}.log -source /tmp/scan15_capture.tcl > /tmp/pipe_${label}.out 2>&1
  python3 /tmp/compare_silicon.py "/tmp/pipe_${label}.csv" "pipe_$label"
done
echo "### PIPE-SWEEP-DONE ###"
