set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
read_verilog -sv [list $here/ring216_fwd.sv $here/ring216_inv.sv $here/ring216_pair.sv]
synth_design -top ring216_pair -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_ring216.rpt]
puts "RING216 SYNTH DONE"
