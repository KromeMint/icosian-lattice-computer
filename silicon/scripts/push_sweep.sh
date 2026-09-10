#!/bin/bash
# Push pl_clk0 HIGHER (smaller divisor) to find the break. regval = CLKACT|DIV1=1<<16|DIV0<<8.
# pl_clk0 = VCO/DIV0 (VCO ~1-2GHz, unpinned). Verdict via direct compare (no grep bug).
source /tools/Xilinx/2026.1/Vivado/settings64.sh
XSDB=$(command -v xsdb || echo /tools/Xilinx/2026.1/Vitis/bin/xsdb)
cd /tmp
echo "### isolation removed (once) ###"
timeout 150 "$XSDB" /tmp/bringup.tcl 2>&1 | grep -E "BRINGUP-DONE|ISO_ERR|RST_ERR"

# label:regval  DIV0 = 15,10,7,5,3,2 (DIV1=1). Descending divisor = ascending freq.
FREQS="d15:0x01010F00 d10:0x01010A00 d7:0x01010700 d5:0x01010500 d3:0x01010300 d2:0x01010200"
for entry in $FREQS; do
  label="${entry%%:*}"; val="${entry##*:}"
  echo "### === $label (regval $val, pl_clk0=VCO/${label#d}) === ###"
  CLKVAL="$val" timeout 120 "$XSDB" /tmp/setclk_env.tcl 2>&1 | grep -E "CLKSET"
  rm -f /tmp/push_${label}.csv
  CSVOUT="/tmp/push_${label}.csv" timeout 300 vivado -mode batch -nojournal \
     -log /tmp/push_${label}.log -source /tmp/scan15_capture.tcl > /tmp/push_${label}.out 2>&1
  python3 /tmp/compare_silicon.py "/tmp/push_${label}.csv" "$label"
done
echo "### PUSH-DONE ###"
