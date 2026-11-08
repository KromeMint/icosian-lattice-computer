set_param general.maxThreads 1
proc meas {top files} {
  close_design -quiet
  read_verilog -sv $files
  synth_design -top $top -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract
  create_clock -name clk -period 2.000 [get_ports clk]
  set all [get_cells -hier]
  set n [llength $all]
  set lut 0; set ff 0; set dsp 0; set cy 0
  foreach c $all {
    set r [get_property REF_NAME $c]
    if {[string match "LUT*" $r]} {incr lut}
    if {[string match "FD*" $r]} {incr ff}
    if {[string match "DSP*" $r]} {incr dsp}
    if {[string match "CARRY*" $r]} {incr cy}
  }
  puts "MEAS $top cells=$n LUTcell=$lut FF=$ff DSP=$dsp CARRY=$cy"
  report_utilization -file u_$top.rpt
  report_timing_summary -file t_$top.rpt -no_header
}
meas ztick8_engine     {ztick8.sv ztick8_engine.sv}
meas ztick8_inv_engine {ztick8_inv.sv ztick8_inv_engine.sv}
meas zpair8            {ztick8.sv ztick8_inv.sv zpair8.sv}
puts "ALL_MEAS_DONE"
