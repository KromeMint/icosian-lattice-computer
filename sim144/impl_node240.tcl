set ROOT [file normalize [file join [file dirname [info script]] ..]]
source $ROOT/silicon/scripts/common.tcl
read_verilog -sv "$ROOT/sim144/node240_pair.sv
                  $ROOT/sim144/node240_fwd.sv
                  $ROOT/sim144/node240_inv.sv"
synth_design -top node240_pair -part xck26-sfvc784-2LV-c -mode out_of_context
create_clock -period 40.000 -name clk [get_ports clk]
opt_design
place_design
phys_opt_design
route_design
report_utilization -file [file join $reports_root util_node240_routed.rpt]
report_timing_summary -file [file join $reports_root sta_node240_routed.rpt]
puts "NODE240 ROUTED"
