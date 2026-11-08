set_param general.maxThreads 1
proc meas {LW} {
  close_design -quiet
  read_verilog -sv {ztick8.sv ztick8_engine.sv}
  synth_design -top ztick8_engine -part xck26-sfvc784-2LV-c -mode out_of_context \
               -no_srlextract -generic LW=$LW -max_dsp 0
  create_clock -name clk -period 2.000 [get_ports clk]
  puts "CHK top=[get_property TOP [current_design]] LW=$LW"
  set lut 0; set ff 0; set dsp 0; set cy 0
  foreach c [get_cells -hier] {
    set r [get_property REF_NAME $c]
    if {[string match "LUT?" $r]} {incr lut}
    if {[string match "FD*"  $r]} {incr ff}
    if {$r eq "DSP48E2"}          {incr dsp}
    if {$r eq "CARRY8"}           {incr cy}
  }
  puts "WIDE LW=$LW LUTcell=$lut FF=$ff DSP48E2=$dsp CARRY8=$cy"
  report_utilization -file w_$LW.rpt
  report_timing_summary -file wt_$LW.rpt -no_header
}
foreach lw {3 13 15 19} { meas $lw }
puts "W_DONE"
