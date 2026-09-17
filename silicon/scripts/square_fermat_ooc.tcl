source [file join [file dirname [file normalize [info script]]] common.tcl]
set part xck26-sfvc784-2LV-c
puts "PROG: OOC synth square_fermat_core"
read_verilog -sv [file join $silicon_root rtl square_fermat_core.sv]
synth_design -top square_fermat_core -part $part -mode out_of_context -flatten_hierarchy rebuilt
create_clock -name clk -period 4.0 [get_ports clk]
report_utilization -file [file join $reports_root square_fermat_util.rpt]
report_utilization
report_timing_summary -file [file join $reports_root square_fermat_timing.rpt] -max_paths 5
set wns [get_property SLACK [lindex [get_timing_paths -max_paths 1 -nworst 1 -setup] 0]]
puts "PROG: SQF WNS(setup @250MHz) = $wns"
puts "PROG: DONE-SQF-OOC"
