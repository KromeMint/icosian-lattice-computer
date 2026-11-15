set ROOT [file normalize [file join [file dirname [info script]] .. ..]]
set_param general.maxThreads 1
set rr $ROOT/silicon/reports
set sd $ROOT
proc arm {ni} {
  global rr sd
  puts "\n======== magnitude_tap_const_$ni  (literal CA/CB) ========"
  create_project -in_memory -part xck26-sfvc784-2LV-c
  read_verilog -sv $sd/rtl/golden_mul_cp.sv
  read_verilog -sv $sd/sim144/magnitude_tap_const_$ni.sv
  synth_design -top magnitude_tap_const_$ni -mode out_of_context -flatten_hierarchy none
  set u [report_utilization -return_string]
  set fh [open $rr/util_magconst_$ni.rpt w]; puts $fh $u; close $fh
  foreach line [split $u "\n"] {
    if {[regexp {CLB LUTs|LUT as Memory|CLB Registers|CARRY8|DSPs} $line]} { puts "  $line" }
  }
  close_project
}
arm 0
arm 58
puts "MAGCONST-DONE"
