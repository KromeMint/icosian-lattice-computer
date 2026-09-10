#!/bin/bash
# 1) Narrow the silicon break between DIV0=15 (pass) and DIV0=10 (fail): try 14,13,12,11.
# 2) STA cross-check: re-implement at pl_clk0=200MHz (tight) -> real fmax = 1/(5ns - WNS).
source /tools/Xilinx/2026.1/Vivado/settings64.sh
XSDB=$(command -v xsdb || echo /tools/Xilinx/2026.1/Vitis/bin/xsdb)
cd "/home/user/PrimeFramework/Compute Model/Architecture/Emulation"

echo "### isolation removed (once) ###"
timeout 150 "$XSDB" /tmp/bringup.tcl 2>&1 | grep -E "BRINGUP-DONE"

echo "########## NARROW BREAK (DIV0 = 14,13,12,11; DIV1=1) ##########"
for entry in d14:0x01010E00 d13:0x01010D00 d12:0x01010C00 d11:0x01010B00; do
  label="${entry%%:*}"; val="${entry##*:}"
  echo "### $label ($val) ###"
  CLKVAL="$val" timeout 120 "$XSDB" /tmp/setclk_env.tcl 2>&1 | grep CLKSET
  rm -f /tmp/nrw_${label}.csv
  CSVOUT="/tmp/nrw_${label}.csv" timeout 300 vivado -mode batch -nojournal \
     -log /tmp/nrw_${label}.log -source /tmp/scan15_capture.tcl > /tmp/nrw_${label}.out 2>&1
  python3 /tmp/compare_silicon.py "/tmp/nrw_${label}.csv" "$label"
done

echo "########## STA CROSS-CHECK: re-implement at pl_clk0 = 200 MHz (5.0 ns) ##########"
PLFREQ=200 timeout 1200 vivado -mode batch -nojournal -log /tmp/sta.log \
   -source /tmp/scan15_build.tcl > /tmp/sta.out 2>&1
echo "sta vivado exit=$?"
grep -E "PROG: WNS|Slack|Timing constraints|Clock.*pl_clk0|create_clock" /tmp/sta.out | head
# achieved fmax from the aggressive build: 5ns period, fmax = 1/(5ns - WNS)
awk '/PROG: WNS/ {print}' /tmp/sta.out
echo "### NARROW-STA-DONE ###"
