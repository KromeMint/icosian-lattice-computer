set ROOT [file normalize [file join [file dirname [info script]] .. .. .. ..]]
set_param general.maxThreads 1
# ⛔ SEPARATE SESSION. ztick8.sv's `default_nettype none` leaks across read_verilog and breaks
#   golden_mul_cp.sv (bare `input logic`). The pre-existing module is not at fault and is NOT
#   edited; my directive is the one that leaks. Recorded as an INTEGRATION BLOCKER.
read_verilog -sv "$ROOT/rtl/golden_mul_cp.sv
                  $ROOT/rtl/golden_mul.sv
                  /dev/shm/ampsyn/wrap.sv"
synth_design -top amp_lit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract \
             -generic W=14 -generic CA=867 -generic CB=97 -max_dsp 0
create_clock -name clk -period 2.000 [get_ports clk]
puts "CHK amp top=[get_property TOP [current_design]] CA=867 CB=97 W=14"
set lut 0; set ff 0; set cy 0
foreach c [get_cells -hier] {
  set r [get_property REF_NAME $c]
  if {[string match "LUT?" $r]} {incr lut}
  if {[string match "FD*"  $r]} {incr ff}
  if {$r eq "CARRY8"}           {incr cy}
}
puts "AMP Ws=10 LUTcell=$lut FF=$ff CARRY8=$cy"
report_utilization -file e_amp.rpt
report_timing_summary -file e_amp.t -no_header
puts "F_DONE"
