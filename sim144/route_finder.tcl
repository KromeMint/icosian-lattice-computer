set here [file normalize [file dirname [info script]]]
source [file join $here .. silicon scripts common.tcl]
read_verilog -sv [list $here/finder_bank.sv]
synth_design -top finder_bank -part xck26-sfvc784-2LV-c
create_clock -period 10.0 -name clk [get_ports clk]
opt_design; place_design; route_design
report_utilization -file [file join $reports_root util_finder_impl.rpt]
report_timing_summary -file [file join $reports_root sta_finder.rpt] -max_paths 5
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "FINDER WNS = $wns ns at 100 MHz"
puts "FINDER FMAX = [expr {1000.0/(10.0 - $wns)}] MHz"
