set ROOT [file normalize [file join [file dirname [info script]] .. .. .. ..]]
set_param general.maxThreads 1
read_verilog -sv "ztick8.sv ztick8_inv.sv zpair8.sv
                  $ROOT/rtl/golden_mul_cp.sv zpairform.sv"
synth_design -top zpairform -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
create_clock -name clk -period 2.000 [get_ports clk]
puts "CHK top=[get_property TOP [current_design]] cells=[llength [get_cells -hier]]"
set lut 0; set ff 0; set dsp 0; set cy 0
foreach c [get_cells -hier] {
  set r [get_property REF_NAME $c]
  if {[string match "LUT?" $r]} {incr lut}
  if {[string match "FD*"  $r]} {incr ff}
  if {$r eq "DSP48E2"}          {incr dsp}
  if {$r eq "CARRY8"}           {incr cy}
}
puts "PAIRFORM LUTcell=$lut FF=$ff DSP48E2=$dsp CARRY8=$cy"
report_utilization -file pf_util.rpt
report_timing_summary -file pf_t.rpt -no_header
puts "PF_DONE"
