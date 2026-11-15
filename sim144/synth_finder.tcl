set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
read_verilog -sv [list $here/finder_bank.sv]
synth_design -top finder_bank -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_finder.rpt]
puts "FINDER SYNTH DONE"
