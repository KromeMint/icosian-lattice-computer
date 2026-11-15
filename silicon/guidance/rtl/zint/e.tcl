set ROOT [file normalize [file join [file dirname [info script]] .. .. .. ..]]
set_param general.maxThreads 1
# the SEEDED tick at the MEASURED width (LW=12), and LW=13 as a sanity neighbour
proc tick {LW} {
  close_design -quiet
  read_verilog -sv {ztick8.sv ztick8_engine.sv}
  synth_design -top ztick8_engine -part xck26-sfvc784-2LV-c -mode out_of_context \
               -no_srlextract -generic LW=$LW -max_dsp 0
  create_clock -name clk -period 2.000 [get_ports clk]
  puts "CHK tick LW=$LW top=[get_property TOP [current_design]]"
  set lut 0; set ff 0; set cy 0
  foreach c [get_cells -hier] {
    set r [get_property REF_NAME $c]
    if {[string match "LUT?" $r]} {incr lut}
    if {[string match "FD*"  $r]} {incr ff}
    if {$r eq "CARRY8"}           {incr cy}
  }
  puts "TICK LW=$LW LUTcell=$lut FF=$ff CARRY8=$cy"
  report_utilization -file e_tick_$LW.rpt
  report_timing_summary -file e_tick_$LW.t -no_header
}
# the Ws=10 AMPLITUDE, with timing this time (M56 recorded area only)
proc amp {} "
  close_design -quiet
  read_verilog -sv {$ROOT/rtl/golden_mul_cp.sv
                    $ROOT/rtl/golden_mul.sv
                    /dev/shm/ampsyn/wrap.sv"
  synth_design -top amp_lit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract \
               -generic W=14 -generic CA=867 -generic CB=97 -max_dsp 0
  create_clock -name clk -period 2.000 [get_ports clk]
  puts "CHK amp Ws=10 top=[get_property TOP [current_design]]"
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
}
tick 3
tick 12
tick 13
amp
puts "E_DONE"
