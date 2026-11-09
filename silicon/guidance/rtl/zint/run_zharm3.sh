#!/usr/bin/env bash
# run_zharm3.sh -- THE REPRODUCIBLE for zharm3: generate -> simulate -> synthesise.
# 091100Z NOV 26.
#
#   ./run_zharm3.sh              Mercury (e=0.2056, the worst planetary case)
#   ./run_zharm3.sh 0.0934       Mars
#   ./run_zharm3.sh 0.0167 0.0934 0.2056     sweep
#
# rc = 0 iff EVERY stage of EVERY eccentricity passes.
#
# ⛔ NO `2>/dev/null` ANYWHERE. CO order 071430Z: a suppressed error is not a zero.
# ⛔ EVERY TOOL STAGE BRANCHES ON ITS RETURN CODE. xsim will happily run a STALE SNAPSHOT
#    after a failed xvlog and print byte-identical results -- that cost me a full false
#    "220/220 mismatches" reading on zrad3 before the rc check caught it.
# ⛔ THE TB VECTORS ARE GENERATED FROM THE DUT'S OWN LITERALS by gen_zharm3.py, so the TB
#    cannot drift from the module (M83: a stale literal produced 42,092 bogus mismatches).

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

VIV=/tools/Xilinx/2026.1/Vivado/settings64.sh
if [ ! -f "$VIV" ]; then
  echo "NOT MEASURED: Vivado settings not found at $VIV"
  exit 2
fi
# ⛔ Vivado's own settings64.sh references unbound vars (PYTHONPATH); `set -u` kills it.
#    Relax nounset ONLY across the source, then restore it.
set +u
# shellcheck disable=SC1090
source "$VIV"
set -u
export VIVADO_MAXTHREADS=1
export LIBRARY_PATH=/usr/lib/x86_64-linux-gnu

ECCS=("$@")
[ ${#ECCS[@]} -eq 0 ] && ECCS=(0.2056)
RC=0

echo "=============================================================================="
echo " zharm3 REPRODUCIBLE -- |z|^-3 as harmonics of the carrier"
echo "=============================================================================="

for E in "${ECCS[@]}"; do
  echo
  echo "---- e = $E ----"

  # 1. host self-test (no Vivado)
  nice -n 15 python3 gen_zharm3.py --selftest > /tmp/zh_self.txt 2>&1
  if [ $? -ne 0 ]; then echo "  SELFTEST: FAIL"; grep -a FAIL /tmp/zh_self.txt | head -3; RC=1; continue; fi
  echo "  SELFTEST            : PASS"

  # 2. generate RTL + vectors from the SAME literals
  nice -n 15 python3 gen_zharm3.py "$E" > /tmp/zh_gen.txt 2>&1   # emits RTL + vectors + TB
  if [ $? -ne 0 ]; then echo "  GENERATE: FAIL"; tail -5 /tmp/zh_gen.txt; RC=1; continue; fi
  echo "  GENERATE            : $(tail -1 /tmp/zh_gen.txt)"

  # 3. plant a fault -- the control. A test that cannot fail is not a test.
  nice -n 15 python3 - "$E" <<'PY' > /tmp/zh_plant.txt 2>&1
import re, sys
s = open('zharm3.sv').read()
m = re.search(r"localparam logic signed \[\d+:0\] B1 = (\d+)'sd(-?\d+);", s)
if not m:
    print("PLANT FAILED: B1 not found"); sys.exit(2)
bad = s.replace('module zharm3 ', 'module zharm3_bad ')
bad = bad.replace(f"B1 = {m.group(1)}'sd{m.group(2)};",
                  f"B1 = {m.group(1)}'sd{int(m.group(2))+1000};")
if f"sd{int(m.group(2))+1000};" not in bad:
    print("PLANT FAILED: replacement did not take"); sys.exit(2)
open('zharm3_bad.sv','w').write(bad)
print("PLANT OK: B1 += 1000")
PY
  if [ $? -ne 0 ]; then echo "  PLANT: FAIL"; cat /tmp/zh_plant.txt; RC=1; continue; fi
  echo "  PLANT CONTROL       : $(cat /tmp/zh_plant.txt)"

  # 4. analyse -- BRANCH ON RC, do not let a stale snapshot run
  nice -n 15 xvlog -sv zharm3.sv zharm3_bad.sv tb_zharm3.sv -nolog > /tmp/zh_xv.txt 2>&1
  if [ $? -ne 0 ]; then
    echo "  XVLOG               : FAIL -- NOT RUNNING SIM (a stale snapshot would lie)"
    grep -a ERROR /tmp/zh_xv.txt | head -3; RC=1; continue
  fi
  echo "  XVLOG               : rc=0"

  nice -n 15 xelab -debug off tb_zharm3 -s zh_run -nolog > /tmp/zh_xe.txt 2>&1
  if [ $? -ne 0 ]; then echo "  XELAB: FAIL"; grep -a ERROR /tmp/zh_xe.txt | head -3; RC=1; continue; fi
  echo "  XELAB               : rc=0"

  nice -n 15 xsim zh_run -R -nolog > /tmp/zh_sim.txt 2>&1
  if [ $? -ne 0 ]; then echo "  XSIM: FAIL"; tail -5 /tmp/zh_sim.txt; RC=1; continue; fi
  MIS=$(grep -a "ZHARM3_VS_HOST" /tmp/zh_sim.txt | sed 's/.*mismatches=//')
  CTL=$(grep -a "ZHARM3_CONTROL" /tmp/zh_sim.txt | sed 's/.*planted_differs_on=//;s/ of.*//')
  echo "  SIM vs HOST         : mismatches=$MIS"
  echo "  SIM CONTROL         : planted build differs on $CTL vectors"
  [ "$MIS" != "0" ] && { echo "  ⛔ MISMATCHES"; RC=1; }
  [ "${CTL:-0}" -lt 50 ] && { echo "  ⛔ CONTROL TOO WEAK -- the TB may not be able to fail"; RC=1; }

  # 5. synthesise, with a query positive control
  cat > /tmp/zh_syn.tcl <<'TCL'
read_verilog -sv {zharm3.sv}
synth_design -top zharm3 -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
if {[llength [get_cells -hier]] == 0} { puts "ZH_QUERY_BROKEN"; exit 2 }
puts "ZHARM3_SYNTH CLBLUT=$lut CARRY8=$c8 DSP48E2=$dsp"
TCL
  nice -n 15 vivado -mode batch -source /tmp/zh_syn.tcl -nojournal -nolog > /tmp/zh_vv.txt 2>&1
  if [ $? -ne 0 ]; then echo "  SYNTH: FAIL"; grep -a "^ERROR" /tmp/zh_vv.txt | head -3; RC=1; continue; fi
  if grep -aq "^ZH_QUERY_BROKEN" /tmp/zh_vv.txt; then echo "  ⛔ SYNTH QUERY BROKEN"; RC=1; continue; fi
  echo "  SYNTH               : $(grep -a "^ZHARM3_SYNTH" /tmp/zh_vv.txt)"
done

echo
if [ $RC -eq 0 ]; then echo "=== PASS -- every stage, every eccentricity"; else echo "=== FAIL"; fi
exit $RC
