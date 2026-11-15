set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
set TOP [expr {[info exists ::env(GTOP)] ? $::env(GTOP) : "golden_dot"}]
set W   [expr {[info exists ::env(GW)]   ? $::env(GW)   : 8}]
read_verilog -sv [list $here/golden_wmul.sv]
synth_design -top $TOP -part xck26-sfvc784-2LV-c -mode out_of_context -generic W=$W
report_utilization -file [file join $reports_root util_${TOP}_W$W.rpt]
puts "WMUL $TOP W=$W DONE"
