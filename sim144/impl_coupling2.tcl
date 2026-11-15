set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv $ROOT/sim144/coupling_layer.sv
synth_design -top coupling_layer -part xck26-sfvc784-2LV-c -mode out_of_context
report_utilization -file [file join $reports_root util_coupling2_synth.rpt]
create_clock -period 40.000 -name clk [get_ports clk]
opt_design
place_design
route_design
report_utilization -file [file join $reports_root util_coupling2_routed.rpt]
report_timing_summary -file [file join $reports_root sta_coupling2_routed.rpt]
puts "COUPLING ROUTED"
